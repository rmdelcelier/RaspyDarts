#!/usr/bin/env python

import ipaddress
import json
import socket
import ssl
import threading
import time

# Seconds without the dart of a remote player before the game stops
SLOW_PLAYER = 300
# Seconds given to a server to answer by TLS
TLS_DELAY = 6
# Seconds between two questions about the players gone, while a player of this borne throws
WATCH_PERIOD = 1.5
# Servers without TLS (former versions, a server at home) : host -> when it was seen. Asked again
# after PLAIN_LASTS seconds
PLAIN_HOSTS = {}
PLAIN_LASTS = 600


class NetLost(Exception):
    """
    The server of the games does not answer any more, or has closed the connection
    """


class YouDraw(Exception):
    """
    The borne which drew the random values has left : this one draws them from now on
    """


def local_host(host):
    """
    An address or a name without certificate : a server at home
    """
    try:
        ipaddress.ip_address(host)
        return True
    except ValueError:
        return '.' not in host or host.endswith(('.local', '.lan', '.home'))


def open_connection(host, port, timeout, logs):
    """
    Connection to a server of the games, by TLS if it knows it : (socket, secure). The same port
    for both
    """
    if not local_host(host) and time.monotonic() - PLAIN_HOSTS.get(host, -PLAIN_LASTS) >= PLAIN_LASTS:
        sock = socket.create_connection((host, port), timeout=timeout)
        try:
            sock.settimeout(TLS_DELAY)
            secure = ssl.create_default_context().wrap_socket(sock, server_hostname=host)
            secure.settimeout(timeout)
            return secure, True
        except (OSError, ValueError) as error:
            sock.close()
            PLAIN_HOSTS[host] = time.monotonic()
            logs.warning(f"Server of the games {host}:{port} : no TLS ({error}), plain connection, the account is not proved")
    return socket.create_connection((host, port), timeout=timeout), False


def debug(func):
    def wrapper(*args, **kargs):
        print(f"=DEBUG= Calling {func.__name__} with args:{args}, kargs={kargs}")
        start = time.perf_counter()
        result = func(*args, **kargs)
        duration = time.perf_counter() - start
        print(f"=DEBUG= Result of {func.__name__} is {result}")
        print(f"=DEBUG= {func.__name__} took {int(duration * 1000)} ms")
        return result
    return wrapper

class Client():
    # The version of RaspyDarts of this borne ('4.6.15'), said when joining (raspydarts.py)
    version = None

    def __init__(self, logs):
        self.buffer_size = 256 # unit is char in our case
        self.logs = logs
        self.wait4gametimeout = 60
        self.timeout = 60 # Time for an open connexion timeout (1 hour)
        self.connexion_timeout = 10 # Timeout for a connexion (in seconds)
        self.ack_timeout = 10 # Timeout for a ack to come back
        # Socket properties
        self.delimiter='|'
        self.connexion = None
        self.secure = False     # The connection is by TLS
        self.account = None     # Ticket of the account of the borne, given to the server when joining
        self.hub_server = None  # (host, port) : the tickets of RaspyHub of its linked players asked for it once
        self.remote_uids = {}   # The accounts of RaspyHub of the players of the other bornes : {name : uid}
        self.hides = None       # Those of its players who stay anonymous for the spectators : a function of their names
        self.remote_hidden = set()  # Those of the other bornes (HIDDEN)
        self.names = None       # The names its accounts show in the game : a function of their names online
        self.shown_names = {}   # Those of all the room : {name online : name shown} (NAMES)
        self.remote_robots = set()  # The players of the room played by the program of the robots (ACCOUNTS)
        self.replays = False    # The server knows how to start another game in the same room
        self.received = bytearray() # Received, not read yet
        self.leaves = False     # The server lets the game go on without the players of a borne gone
        self.left = []          # The players gone during this game
        self.over = False       # They are all gone : the game cannot go on
        self.taken_back = False  # Retour just pressed : new random values wanted (get_random)
        self.asking = threading.RLock()
        self.watching = None

    def new_game(self):
        """
        A game starts : nobody is gone
        """
        self.left, self.over = [], False

    def note_left(self, data):
        """
        What an answer of the server says of the players gone
        """
        left = data.get('LEFT')
        if isinstance(left, list):
            self.left = [name for name in left if isinstance(name, str)]
        if data.get('OVER') is True:
            self.over = True

    def watch(self):
        """
        While a player of this borne throws, nothing is waited from the server : it is asked, in the
        background, whether others have left (left, over), until unwatch()
        """
        if not self.leaves or self.watching is not None:
            return
        stop = self.watching = threading.Event()
        def run():
            while not stop.wait(WATCH_PERIOD):
                with self.asking:
                    if stop.is_set():
                        return
                    try:
                        self.note_left(self.ask({'GAMENAME': self.gamename, 'REQUEST': 'WHOLEFT'}, 'LEFT', 5))
                    except NetLost as error:
                        # (said when the dart is sent)
                        self.logs.warning(f"Players gone : {error}")
                        return
        threading.Thread(target=run, daemon=True).start()

    def unwatch(self):
        """
        The end of watch() : once back, the connection is free
        """
        if self.watching is not None:
            self.watching.set()
            with self.asking:
                self.watching = None

    #@debug
    def connect_host(self,TCP_IP,TCP_PORT):
        """
        Join selected server
        """
        self.received.clear()
        self.account = None
        self.hub_server, self.remote_uids, self.remote_robots = (TCP_IP, TCP_PORT), {}, set()
        self.connexion, self.secure = open_connection(TCP_IP, TCP_PORT, self.connexion_timeout, self.logs)
        # A server gone without a word is noticed
        self.connexion.setsockopt(socket.SOL_SOCKET, socket.SO_KEEPALIVE, 1)

    #@debug
    def test_host(self,server):
        """
        test host
        """
        try:
            host=server.split(':')[0]
            port=int(server.split(':')[1])
            self.connect_host(host,port)
        except:
            return False

        self.connexion.close()
        return True

    #@debug
    def play(self,actual_round,actual_player,playerlaunch,Message):
        """
        Player plays
        """
        ret = self.send({'GAMENAME': self.gamename, 'REQUEST': 'PLAY', \
                'ACTUALPLAYER': actual_player, \
                'ACTUALROUND': actual_round, \
                'PLAYERLAUNCH': playerlaunch, \
                'PLAY': Message})
        if ret is not None:
            return ret

    #@debug
    def wait_someone_play(self, actual_round, actual_player, playerlaunch, waitfor=False, idle=None, name=None):
        """
        Wait for the dart of a remote player (name), SLOW_PLAYER seconds at most ('TIMEOUT'). 'PLAYERGONE' :
        his borne has left, the game goes on without him.
        idle(seconds) : called while waiting, with the seconds already waited ; True : the player of
        this borne leaves ('GAMEBUTTON')
        """
        request = {'GAMENAME': self.gamename, 'REQUEST': 'WAIT4PLAYER', 'ACTUALPLAYER': actual_player, \
                'ACTUALROUND': actual_round, 'PLAYERLAUNCH': playerlaunch}
        if waitfor is not False:
            request['WAITFOR'] = waitfor
        if name is not None and self.leaves:
            request.update(NAME=name, KNOWN=len(self.left))

        start = time.monotonic()
        error = self.send(request)
        if error is not None:
            return 'TIMEOUT'
        while True:
            waited = time.monotonic() - start
            if waited > SLOW_PLAYER:
                self.logs.warning(f"No dart from player {actual_player} in {SLOW_PLAYER} s")
                return 'TIMEOUT'
            try:
                data = self.message(0.1 if idle is not None else min(5, SLOW_PLAYER - waited + 0.1))
            except NetLost as lost:
                self.logs.error(f"Waiting for player {actual_player} : {lost}")
                return 'TIMEOUT'
            if data is None:
                if idle is not None and idle(waited):
                    return 'GAMEBUTTON'
                continue
            self.note_left(data)
            if data.get('REQUEST') != 'SOMEONEPLAYED' or data.get('ACTUALPLAYER') != actual_player \
                    or data.get('ACTUALROUND') != actual_round or data.get('PLAYERLAUNCH') != playerlaunch:
                continue
            play = data.get('PLAY')
            # (GAMEBUTTON : an opponent has left)
            if waitfor is not False and play not in (waitfor, 'GAMEBUTTON'):
                continue
            if play == 'FINALPLAYERBUTTON':
                # The end of the turn of a borne before 4.6.15, nobody waits for it : after a Retour, it
                # was read as the dart thrown again
                if self.send(request) is not None:
                    return 'TIMEOUT'
                continue
            if play == 'GAMEBUTTON':
                self.over = True
            self.logs.debug(f"Received acceptable hit : {play} from remote server.")
            return play.upper() if isinstance(play, str) else play

    #@debug
    def send_players(self, names):
        """
        Send Player Names (in one line, comma separated)
        """
        self.send({'GAMENAME': self.gamename, 'REQUEST': 'HEREAREPLAYERNAMES', 'PLAYERNAMES': names})

    #@debug
    def next_set(self, players):
        """
        Send new player's order ('TIMEOUT' : the server does not answer)
        """
        try:
            return self.ask({'GAMENAME': self.gamename, 'REQUEST': 'NEXTSET', 'PLAYERSNAMES': players}, 'PLAYERSNAMES')
        except NetLost as error:
            self.logs.error(f"Next set : {error}")
            return 'TIMEOUT'

    #@debug
    def wait_next_set(self, set_number):
        """
        Wait from server new player's order for next set ('TIMEOUT' : the server does not answer)
        """
        try:
            data = self.ask({'GAMENAME': self.gamename, 'REQUEST': 'WAITNEXTSET', 'SETNUMBER': set_number}, 'PLAYERSNAMES',
                            SLOW_PLAYER)
        except NetLost as error:
            self.logs.error(f"Next set : {error}")
            return 'TIMEOUT'
        self.logs.debug(f"Received next set players' list : {data}")
        return data['PLAYERSNAMES'][:]

    #@debug
    def get_players(self): # JSON
        """
        Get player names (in one line, comma separated). The Ack is the player names return
        """
        return self.ask({'GAMENAME': self.gamename, 'REQUEST': 'PLAYERNAMES'}, 'PLAYERNAMES')['PLAYERNAMES']

    #@debug
    def send_options(self, options, nb_darts, nb_sets): # JSON
        """
        Send game Options
        """
        data = {'GAMENAME': self.gamename, 'REQUEST': 'HEREAREGAMEOPTS', 'GAMEOPTS': options, 'NBDARTS': nb_darts, 'NBSETS': nb_sets}
        self.send(data)

    #@debug
    def get_options(self): # JSON
        """
        Get game Options
        """
        data = self.ask({'GAMENAME': self.gamename, 'REQUEST': 'GAMEOPTS'}, 'GAMEOPTS')
        return data['GAMEOPTS'], data['NBSETS']

    #@debug
    def send_game(self, game):
        """
        Send Choosed Game to server. Wait for an ACK
        """
        self.send({'GAMENAME': self.gamename, 'REQUEST': 'HEREISCHOOSEDGAME', 'CHOOSEDGAME': game})

    #@debug
    def get_game(self):
        """
        Get the game from master server - JSON
        """
        return self.ask({'GAMENAME': self.gamename, 'REQUEST': 'GETCHOOSEDGAME'}, 'CHOOSEDGAME')['CHOOSEDGAME']

    #@debug
    def get_random(self, actual_round, actual_player, playerlaunch):
        """
        Get Random values
        """
        request={'GAMENAME':self.gamename,'REQUEST':'RANDOMVALUES','ACTUALROUND':actual_round,'ACTUALPLAYER':actual_player,'PLAYERLAUNCH':playerlaunch}
        if self.taken_back:
            # After Retour, the same dart may be asked for again : the new values, not those of before
            # it when the borne which draws them has not sent the new ones yet
            request['NEW'] = True
            self.taken_back = False
        end = time.monotonic() + SLOW_PLAYER
        data = self.ask(request, 'REQUEST', SLOW_PLAYER)
        while data['REQUEST']!="RANDOMVALUES" or data['ACTUALPLAYER']!=actual_player or data['ACTUALROUND']!=actual_round or data['PLAYERLAUNCH']!=playerlaunch:
            if data['REQUEST'] == 'DESERTED':
                raise NetLost('an opponent has left')
            if data['REQUEST'] == 'YOUDRAW':
                raise YouDraw()
            data = self.answer('REQUEST', end - time.monotonic())
        self.logs.debug("Received acceptables random values {} for player {}".format(data['RANDOMVALUES'],data['ACTUALPLAYER']))
        return data['RANDOMVALUES']

    #@debug
    def send_random(self,rand,actual_round,actual_player,playerlaunch):
        """
        Send Random values
        """
        self.send({'GAMENAME': self.gamename, 'REQUEST': 'HEREARERANDOMVALUES', 'RANDOMVALUES': rand, \
                'ACTUALPLAYER': actual_player, 'ACTUALROUND': actual_round, 'PLAYERLAUNCH': playerlaunch})

    #@debug
    def get_server_version(self,gamename):
        """
        Request server version
        """
        self.logs.debug('Getting server version...')
        return self.ask({'REQUEST':'GETVERSION','GAMENAME':gamename}, 'VERSION')['VERSION']

    #@debug
    def send_local_players(self, players, capacity=None, robots=None):
        """
        Send list of players. robots : the creator of the room accepts the robots (True) or not (False) ;
        None : nothing said (a server of before ignores it)
        """
        request = {'GAMENAME': self.gamename, 'REQUEST': 'READY', 'PLAYERSNAMES': players}
        if capacity is not None:
            request['MAXPLAYERS'] = capacity
        if isinstance(robots, bool):
            request['ROBOTS'] = robots
        # Its players who stay anonymous for the spectators : the other bornes do not give their name either
        # (a server of before ignores it)
        if self.hides is not None:
            try:
                request['HIDDEN'] = list(self.hides(players))
            except Exception as error:    # pylint: disable=broad-except
                self.logs.error(f"Spectators : anonymous players not known ({error})")
                request['HIDDEN'] = list(players)
        # The names shown instead of the pseudos of its accounts (a server of before ignores them)
        own_names = {}
        if self.names is not None:
            try:
                own_names = self.names(players)
            except Exception as error:    # pylint: disable=broad-except
                self.logs.error(f"RaspyHub : names shown not known ({error})")
            request['NAMES'] = own_names
        # The players linked to an account of RaspyHub proved to the server : once, never out of TLS
        if self.secure and self.hub_server is not None:
            (host, port), self.hub_server = self.hub_server, None
            try:
                from include import craspyhub    # pylint: disable=import-outside-toplevel
                tickets = craspyhub.tickets(host, port, players)
            except Exception as error:    # pylint: disable=broad-except
                self.logs.error(f"RaspyHub : tickets not asked ({error})")
                tickets = {}
            if tickets:
                request['RASPYHUB'] = tickets
        self.send(request)
        data = {}
        while 'REQUEST' not in data:
            data = self.receive()
            if not isinstance(data, dict):
                return {'REQUEST': 'ROOMREFUSED', 'CODE': 'NOANSWER', 'MESSAGE': 'Le serveur ne répond pas.'}
        # Their account told by the server : the journal notes who met whom (include/cjournal.py)
        if isinstance(data.get('UIDS'), dict):
            self.remote_uids = {name: uid for name, uid in data['UIDS'].items()
                                if name not in players and isinstance(uid, str) and uid}
        # The players of the other bornes who stay anonymous for the spectators
        if isinstance(data.get('HIDDEN'), list):
            self.remote_hidden = {name for name in data['HIDDEN'] if isinstance(name, str) and name not in players}
        if isinstance(data.get('PLAYERSNAMES'), list):
            from include import conlinenames    # pylint: disable=import-outside-toplevel
            given = data.get('NAMES') if isinstance(data.get('NAMES'), dict) else {}
            own_names = {name: shown for name, shown in own_names.items() if name in players}
            self.shown_names = conlinenames.in_room(data['PLAYERSNAMES'], {**given, **own_names})
        # The robots of the room (the program of the robots, proved to the server) : their games not counted
        if isinstance(data.get('ACCOUNTS'), dict):
            self.remote_robots = {name for name, known in data['ACCOUNTS'].items()
                                  if name not in players and known == 'robot'}
        return data

    def send_result(self, result):
        """
        The result of the game, at its end (include/cresult.py) : never waited for longer than 3
        seconds, a server of before ignores it
        """
        delays = self.ack_timeout, self.connexion_timeout
        self.ack_timeout = self.connexion_timeout = 3
        try:
            self.send({'GAMENAME': self.gamename, 'REQUEST': 'RESULT', 'RESULT': result})
        finally:
            self.ack_timeout, self.connexion_timeout = delays

    def replay(self, request, **values):
        """
        Another game in the same room (include/creplay.py) : the state of the room. NetLost : no answer
        """
        return self.ask({'GAMENAME': self.gamename, 'REQUEST': request, **values}, 'STATE', 8)

    def close_connection(self):
        """
        Close without a word (the server does not answer any more)
        """
        if self.connexion is not None:
            self.connexion.close()

    #@debug
    def close_host(self):
        """
        Explicitely tell the server we are leaving
        """
        time.sleep(1)
        data = {'GAMENAME': getattr(self, 'gamename', ''), 'REQUEST':'EXIT'}
        self.send(data)
        self.connexion.close()

    #@debug
    def send(self, message, delimiter='|'):
        """
        Send a message
        """
        self.logs.debug(f"Sending to game server : {message.get('REQUEST')}... ")
        request = message.get('REQUEST')
        message = json.dumps(message) # Converting to JSON
        message = f"{message}{delimiter}" # Append delimiter
        message = message.encode('UTF-8')# Encoding in byte format - utf-8
        # What came before this request answers another one (a wait given up)
        self.received.clear()
        try:
            self.connexion.settimeout(self.connexion_timeout)
            self.connexion.sendall(message) # UTF-8 encoding and send
            self.logs.debug(f"Sent {len(message)} bytes")
            return self.ack() # Wait for ACK for each message
        except (OSError, NetLost) as error:
            self.logs.error(f"Message {request} not sent : {error}")
            return 'ERROR'

    def message(self, delay):
        """
        The next message of the server, None if there is none in this delay. NetLost : the connection
        is closed
        """
        end = time.monotonic() + delay
        delimiter = self.delimiter.encode()
        while True:
            found = self.received.find(delimiter)
            if found != -1:
                text = bytes(self.received[:found])
                del self.received[:found + 1]
                try:
                    data = json.loads(text.decode('utf-8'))
                except ValueError as error:
                    self.logs.error(f"Wrong data from the server ({error}) : {text[:80]}")
                    continue
                if isinstance(data, dict):
                    self.logs.debug(f"Received : {data}")
                    return data
                continue
            left = end - time.monotonic()
            if left <= 0:
                return None
            try:
                self.connexion.settimeout(max(0.01, left))
                data = self.connexion.recv(4096)
            except (socket.timeout, ssl.SSLWantReadError):
                return None
            except (OSError, ValueError) as error:
                raise NetLost(str(error)) from error
            if not data:
                raise NetLost('connection closed by the server')
            self.received += data

    #@debug
    def receive(self):
        """
        Wait for a message ('TIMEOUT' : none came, or the connection is closed)
        """
        try:
            data = self.message(self.timeout)
        except NetLost as error:
            self.logs.error(f"Server of the games : {error}")
            return 'TIMEOUT'
        if data is None:
            self.logs.error(f"Timeout ({self.timeout}) because of no response from server.")
            return 'TIMEOUT'
        return data

    def answer(self, key, delay=None):
        """
        The first message which has this key. NetLost if none comes
        """
        end = time.monotonic() + (self.timeout if delay is None else delay)
        while True:
            data = self.message(end - time.monotonic())
            if data is None:
                raise NetLost(f'no answer with {key}')
            if key in data:
                return data

    def ask(self, request, key, delay=None):
        """
        A request, and its answer : the first message which has this key. NetLost if none comes
        """
        if self.send(request) is not None:
            raise NetLost(f"{request.get('REQUEST')} not sent")
        return self.answer(key, delay)

    #@debug
    def ack(self):
        end = time.monotonic() + self.ack_timeout
        while True:
            data = self.message(end - time.monotonic())
            if data is None:
                self.logs.error(f"Cannot get ACK in delay ({self.ack_timeout} sec) from remote server.")
                return 'TIMEOUT'
            if data.get('REQUEST') == 'ACK':
                return None

    #@debug
    def join2(self, game, pin=None, mode=None):
        """
        Join a game (json version)
        """
        self.gamename =  game
        self.remote_uids, self.remote_robots, self.remote_hidden, self.shown_names = {}, set(), set(), {}
        request = {'REQUEST': 'JOIN', 'GAMENAME': game, 'REPLAY': True, 'LEAVES': True}
        # The version of this borne : the rules its game follows (the robots online play by them)
        if self.version:
            request['BORNE'] = str(self.version)[:20]
        if pin is not None:
            request['ROOMPIN'] = pin
        if mode is not None:
            request['ROOMMODE'] = mode
        # The account of the borne, proved once, and never out of TLS
        if self.account is not None and self.secure:
            request['ACCOUNT'], self.account = self.account, None
        self.send(request)
        # The server should return one of the following
        data = {}
        while "NETSTATUS" not in data and data != 'TIMEOUT':
            data = self.receive()
        # Return
        if data == 'TIMEOUT':
            return 'TIMEOUT'
        self.replays = data.get('REPLAY') is True
        self.leaves = data.get('LEAVES') is True
        self.new_game()
        if mode == 'create' and pin is not None and data.get('PRIVATE') is not True:
            return 'PRIVACYUNSUPPORTED'
        return str(data['NETSTATUS'])


    #@debug
    def leave_game(self, game, players, status):
        self.send({'REQUEST': 'LEAVE', 'GAMENAME': game, "NETSTATUS": status, \
                "PLAYERSNAMES": players})

###################
# Notice Master Server (if it is up). Master Server role is to centralize games so people can play together worldwide.
###################

class MasterClient():
    def __init__(self, logs):
        self.buffer_size = 4096 # unit is char in our case - bigger
        self.logs = logs
        self.connexion_timeout = 10

    #@debug
    def connect_master(self, ip, port):
        self.logs.debug(f"Connect to master server: {ip}:{port}")

        # (the delay is kept : a server which does not answer froze the borne for ever)
        self.connexion, _secure = open_connection(ip, port, self.connexion_timeout, self.logs)

    #@debug
    def wait_list(self,NuPl):
        """
        Wait for Listing
        """
        got_it = False
        while not got_it:
            self.send({'REQUEST': 'LIST'})
            data = self.receive()
            if data and data != "":
                try:
                    data = json.loads(data)
                except:
                    self.logs.error(f"Error loading json data for : {data}")
                if 'RESPONSE' in data and data['RESPONSE'] == 'EMPTY':
                    return 0
                serverlist = data
                got_it = True
            else:
                return False

        # Clean list from all games where there is not enough room for us
        index = 0
        filtered_serverlist = []
        self.logs.debug("Received :".format(serverlist))
        for server in serverlist:
            if int(server['PLAYERS']) + int(NuPl) <= 12: # If it goes up to the max number of players
                filtered_serverlist.append(serverlist[index])
            index += 1

        if len(filtered_serverlist) == 0:
            return False

        return filtered_serverlist

    #@debug
    def send(self, message): # JSON
        """
        Send a message to the server
        """
        self.logs.debug("Sending to master server : {}... ".format(message))
        self.connexion.sendall(json.dumps(message).encode('UTF-8'))

    #@debug
    def send_game_info(self, host, alias, port, game_name, gametype, creator, number_of_players, nb_sets, capacity=None, private=False):
        """
        Send game infos
        """
        if not alias:
            ip = host
        else:
            ip = alias

        self.send({'REQUEST': 'CREATION', 'SERVERIP': ip, 'SERVERPORT': port, \
                'GAMENAME': game_name, 'GAMETYPE': gametype, 'GAMECREATOR': creator, \
                'PLAYERS': number_of_players, 'NBSETS': nb_sets, 'MAXPLAYERS': capacity, 'PRIVATE': private})

    #@debug
    def join_game(self, game, number_of_players):
        """
        Join a game
        """
        self.send({'REQUEST': 'JOIN', 'GAMENAME': game, 'PLAYERS': number_of_players})

    #@debug
    def leave_game(self, game, number_of_players):
        """
        Send leave game
        """
        self.send({'REQUEST': 'LEAVE', 'GAMENAME': game, 'PLAYERS': number_of_players})

    #@debug
    def launch_game(self, game):
        """
        Send a removal query to server
        """
        self.send({'REQUEST': 'LAUNCH', 'GAMENAME': game})

    #@debug
    def cancel_game(self, game):
        """
        Send a delete query to server
        """
        self.send({'REQUEST': 'CANCEL', 'GAMENAME': game})

    #@debug
    def close_connection(self):
        """
        Explicitely tell the server we are leaving
        """
        self.connexion.close()

    #@debug
    def receive(self, delimiter='|'):
        """
        Receive Data and be sure that the end has been reached, looking for the delimiter
        """
        buf = b''
        while delimiter.encode() not in buf:
            try:
                data = self.connexion.recv(self.buffer_size) # Receive data
            except OSError as error:
                self.logs.error(f"Master Server : {error}")
                return False # CX problem signal. Stop trying
            if not data:
                self.logs.error("Master Server : connection closed before its answer")
                return False
            buf += data
        return buf.split(delimiter.encode(), 1)[0].decode('utf-8', 'replace') # Return message
