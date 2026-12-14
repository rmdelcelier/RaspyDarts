'''
The connection to the server of the games while a room is prepared (include/cparcourssalon.py) : made in
the background, shown by the activity indicator (« Connexion au serveur… »), tried again by itself. The
players keep choosing meanwhile ; the room itself is created once the game and its options are chosen.
'''
import threading
import time

# Seconds between two tries
RETRY = 5
# Seconds given to the server to answer
ANSWER = 8
ACTIVITY = 'netconnect'


class Connection:
    '''
    state : 'connecting', 'connected', 'failed' (tried again after RETRY seconds). take() gives the client
    connected, close() gives it all up
    '''
    def __init__(self, screen, host, port):
        self.screen = screen
        self.logs = screen.logs
        self.host, self.port = host, port
        self.state = 'connecting'
        self.client = None
        self.stopped = threading.Event()
        screen.activities.add(ACTIVITY, self.shown)
        self.thread = threading.Thread(target=self.run, daemon=True)
        self.thread.start()

    def connect(self):
        ''' A new client connected, its account proved (by TLS only). An error if the server does not answer '''
        from include import caccount, cclient    # pylint: disable=import-outside-toplevel
        client = cclient.Client(self.logs)
        try:
            client.connect_host(self.host, self.port)
            if client.secure:
                client.account = caccount.game_ticket(getattr(self.screen, '_lobby_account_session', None))
            version = self.alive(client)
        except Exception:
            client.close_connection()
            raise
        self.logs.debug(f"Server of the games {self.host}:{self.port} : connected, version {version}")
        return client

    @staticmethod
    def alive(client):
        ''' The server answers soon : its version. NetLost if not '''
        client.timeout, before = ANSWER, client.timeout
        try:
            return client.get_server_version('')
        finally:
            client.timeout = before

    def run(self):
        while not self.stopped.is_set():
            try:
                client = self.connect()
            except Exception as error:    # pylint: disable=broad-except
                self.logs.error(f"Unable to reach the server of the games {self.host}:{self.port} : {error}")
                self.state = 'failed'
                if self.stopped.wait(RETRY):
                    return
                continue
            if self.stopped.is_set():
                client.close_connection()
                return
            self.client, self.state = client, 'connected'
            return

    def shown(self):
        ''' Its line in the activity indicator '''
        translate = self.screen.lang.translate
        if self.stopped.is_set():
            return None
        if self.state == 'connected':
            return {'text': translate('online-server-ready'), 'fraction': 1, 'final': True, 'final_time': 3}
        if self.state == 'failed':
            return {'text': translate('online-server-failed'), 'fraction': None, 'failed': True}
        return {'text': translate('online-server-connecting'), 'fraction': None}

    def take(self, delay=15):
        '''
        The client, for the creation of the room (waited for a little if it is not there yet). None : the
        server does not answer
        '''
        end = time.monotonic() + delay
        while self.client is None and time.monotonic() < end:
            time.sleep(0.1)
        client, self.client = self.client, None
        if client is None:
            self.close()
            return None
        # Chosen slowly : the connection may have been lost since
        try:
            self.alive(client)
        except Exception as error:    # pylint: disable=broad-except
            self.logs.warning(f"Server of the games : connection lost meanwhile ({error}), made again")
            client.close_connection()
            try:
                client = self.connect()
            except Exception as again:    # pylint: disable=broad-except
                self.logs.error(f"Unable to reach the server of the games : {again}")
                client = None
        self.close()
        return client

    def close(self):
        self.stopped.set()
        self.screen.activities.remove(ACTIVITY)
        client, self.client = self.client, None
        if client is not None:
            client.close_connection()
