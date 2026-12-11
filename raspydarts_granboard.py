#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""GranBoard Bluetooth support for RaspyDarts 4.6."""
import argparse
import ast
import collections
import inspect
import json
import os
from pathlib import Path
import queue
import runpy
import shutil
import signal
import subprocess
import sys
import threading
import time

def load_address():
    try:
        from include.cgranboardconfig import CONFIG
        path = CONFIG
        settings = json.loads(path.read_text())
        return str(settings.get("address", "")).strip().upper()
    except (OSError, ValueError, TypeError):
        return ""

ADDRESS = load_address()
NOTIFY_UUID = '442f1571-8a00-9a28-cbe1-e1d4212d53eb'
WRITE_UUID = '442f1572-8a00-9a28-cbe1-e1d4212d53eb'
# GranBoard protocol references:
# https://github.com/bastiennoel93/granboard-app
# https://github.com/keenanlk/granboard-ble-codes
# MIT license notices:
# licence/bastiennoel93-granboard-app-MIT.txt
# licence/keenanlk-granboard-ble-codes-MIT.txt
CODES = {b'2.3@': 'S1', b'2.4@': 'T1', b'2.5@': 'S1', b'2.6@': 'D1', b'9.1@': 'S2', b'9.0@': 'T2', b'9.2@': 'S2', b'8.2@': 'D2', b'7.1@': 'S3', b'7.0@': 'T3', b'7.2@': 'S3', b'8.4@': 'D3', b'0.1@': 'S4', b'0.3@': 'T4', b'0.5@': 'S4', b'0.6@': 'D4', b'5.1@': 'S5', b'5.2@': 'T5', b'5.4@': 'S5', b'4.6@': 'D5', b'1.0@': 'S6', b'1.1@': 'T6', b'1.3@': 'S6', b'4.4@': 'D6', b'11.1@': 'S7', b'11.2@': 'T7', b'11.4@': 'S7', b'8.6@': 'D7', b'6.2@': 'S8', b'6.4@': 'T8', b'6.5@': 'S8', b'6.6@': 'D8', b'9.3@': 'S9', b'9.4@': 'T9', b'9.5@': 'S9', b'9.6@': 'D9', b'2.0@': 'S10', b'2.1@': 'T10', b'2.2@': 'S10', b'4.3@': 'D10', b'7.3@': 'S11', b'7.4@': 'T11', b'7.5@': 'S11', b'7.6@': 'D11', b'5.0@': 'S12', b'5.3@': 'T12', b'5.5@': 'S12', b'5.6@': 'D12', b'0.0@': 'S13', b'0.2@': 'T13', b'0.4@': 'S13', b'4.5@': 'D13', b'10.3@': 'S14', b'10.4@': 'T14', b'10.5@': 'S14', b'10.6@': 'D14', b'3.0@': 'S15', b'3.1@': 'T15', b'3.2@': 'S15', b'4.2@': 'D15', b'11.0@': 'S16', b'11.3@': 'T16', b'11.5@': 'S16', b'11.6@': 'D16', b'10.1@': 'S17', b'10.0@': 'T17', b'10.2@': 'S17', b'8.3@': 'D17', b'1.2@': 'S18', b'1.4@': 'T18', b'1.5@': 'S18', b'1.6@': 'D18', b'6.1@': 'S19', b'6.0@': 'T19', b'6.3@': 'S19', b'8.5@': 'D19', b'3.3@': 'S20', b'3.4@': 'T20', b'3.5@': 'S20', b'3.6@': 'D20', b'8.0@': 'SB', b'4.0@': 'DB', b'BTN@': 'BTN_NEXTPLAYER'}


def decode(data):
    return CODES.get(data)


def log(message):
    print(time.strftime('%H:%M:%S ')+'GranBoard : '+str(message), file=sys.stderr, flush=True)


def receive(human=False):
    import dbus
    from dbus.mainloop.glib import DBusGMainLoop
    from gi.repository import GLib
    DBusGMainLoop(set_as_default=True)
    bus = dbus.SystemBus()
    loop = GLib.MainLoop()
    bluez, props = 'org.bluez', 'org.freedesktop.DBus.Properties'
    manager = dbus.Interface(bus.get_object(bluez, '/'), 'org.freedesktop.DBus.ObjectManager')
    state = {'device': None, 'char': None, 'busy': False, 'stopped': False,
             'scan': False, 'adapter': None, 'buffer': b'', 'last_error': None,
             'ready': False, 'generation': 0}

    parent_pid = os.getppid()

    def watch_parent():
        if not human and (
            os.getppid() != parent_pid or parent_pid == 1
        ):
            state['stopped'] = True
            loop.quit()
            return False
        return True

    def emit(kind, value):
        if human:
            print(time.strftime('%H:%M:%S ')+kind+' : '+str(value), flush=True)
        else:
            try:
                print(json.dumps({'kind': kind, 'value': value}), flush=True)
            except BrokenPipeError:
                state['stopped'] = True
                loop.quit()

    def failed(error):
        state['busy'] = False
        message = str(error)
        if state['last_error'] != message:
            emit('status', message)
            state['last_error'] = message

    def done(*args):
        state['busy'] = False
        state['last_error'] = None

    def connected(*args):
        done()
        emit('status', 'Connectee ; recherche des notifications...')

    def subscribed(generation):
        done()
        if state['generation'] == generation and state['char']:
            state['ready'] = True
            emit('status', 'PRETE : impacts et bouton rouge actifs')

    def changed(interface, changes, invalidated, path=None):
        if interface == bluez+'.Device1' and path == state['device']:
            if 'Connected' in changes and not changes['Connected']:
                state.update(char=None, buffer=b'', busy=False, ready=False)
                state['generation'] += 1
                emit('status', 'Deconnectee ; reconnexion automatique...')
        if interface != bluez+'.GattCharacteristic1' or path != state['char']:
            return
        if 'Notifying' in changes and not changes['Notifying']:
            state.update(char=None, buffer=b'', ready=False)
            return
        if 'Value' not in changes or not state['ready']:
            return
        state['buffer'] += bytes(changes['Value'])
        if len(state['buffer']) > 256:
            state['buffer'] = b''
            emit('status', 'Trame trop longue ignoree')
            return
        while b'@' in state['buffer']:
            packet, state['buffer'] = state['buffer'].split(b'@', 1)
            wire = packet+b'@'
            key = decode(wire)
            if key:
                now = time.monotonic()
                previous = state.get('last_wire')
                last_time = state.get('last_wire_time', 0)

                state['last_wire'] = wire
                state['last_wire_time'] = now

                # Ignore duplicate Bluetooth notifications.
                if wire == previous and now - last_time < 0.030:
                    continue

                emit('input', key)
            else:
                emit('status', 'Code inconnu ignore : '+repr(wire))

    bus.add_signal_receiver(changed, dbus_interface=props,
        signal_name='PropertiesChanged', path_keyword='path')

    def tick():
        if state['stopped']:
            return False
        if state['busy']:
            return True
        try:
            objects = manager.GetManagedObjects(timeout=5)
            if state['adapter'] is None:
                state['adapter'] = next((str(p) for p,v in objects.items()
                    if bluez+'.Adapter1' in v), None)
                if state['adapter'] is None:
                    raise RuntimeError('Aucun controleur Bluetooth disponible')
                adapter_props = dbus.Interface(bus.get_object(bluez, state['adapter']), props)
                adapter_props.Set(bluez+'.Adapter1', 'Powered', dbus.Boolean(True))
            state['device'] = next((str(p) for p,v in objects.items()
                if str(v.get(bluez+'.Device1', {}).get('Address', '')).upper() == ADDRESS), None)
            if state['device'] is None:
                if not state['scan']:
                    adapter = dbus.Interface(bus.get_object(bluez, state['adapter']), bluez+'.Adapter1')
                    adapter.SetDiscoveryFilter(dbus.Dictionary({'Transport':'le'}, signature='sv'))
                    adapter.StartDiscovery()
                    state['scan'] = True
                    emit('status', 'Recherche de '+ADDRESS+' : allumer la cible')
                return True
            if state['scan']:
                dbus.Interface(bus.get_object(bluez,state['adapter']),bluez+'.Adapter1').StopDiscovery()
                state['scan'] = False
            device = objects[state['device']][bluez+'.Device1']
            if not device.get('Connected', False):
                state['busy'] = True
                dbus.Interface(bus.get_object(bluez,state['device']),bluez+'.Device1').Connect(
                    reply_handler=connected, error_handler=failed, timeout=15)
                return True
            if not device.get('ServicesResolved', False):
                return True
            if state['char'] is None:
                target = next((str(p) for p,v in objects.items()
                    if str(p).startswith(state['device']+'/') and
                    str(v.get(bluez+'.GattCharacteristic1',{}).get('UUID','')).lower() == NOTIFY_UUID), None)
                if target:
                    state['char'] = target
                    state['buffer'] = b''
                    state['busy'] = True
                    generation = state['generation']
                    dbus.Interface(bus.get_object(bluez,target),bluez+'.GattCharacteristic1').StartNotify(
                        reply_handler=lambda: subscribed(generation), error_handler=subscription_failed, timeout=10)
            return True
        except Exception as error:
            failed(error)
            return True

    def subscription_failed(error):
        state.update(char=None, ready=False)
        failed(error)

    def stop(signum, frame):
        state['stopped'] = True
        loop.quit()

    signal.signal(signal.SIGTERM, stop)
    signal.signal(signal.SIGINT, stop)
    emit('status', 'Reception Bluetooth : '+ADDRESS)
    GLib.timeout_add(500, watch_parent)
    GLib.timeout_add(1000, tick)
    tick()
    try:
        loop.run()
    finally:
        if state['char']:
            try:
                dbus.Interface(bus.get_object(bluez,state['char']),bluez+'.GattCharacteristic1').StopNotify(timeout=3)
            except Exception:
                pass
        if state['scan']:
            try:
                dbus.Interface(bus.get_object(bluez,state['adapter']),bluez+'.Adapter1').StopDiscovery(timeout=3)
            except Exception:
                pass
        if state['device']:
            try:
                dbus.Interface(bus.get_object(bluez,state['device']),bluez+'.Device1').Disconnect(timeout=3)
            except Exception:
                pass


class Inputs:
    def __init__(self):
        self.items = collections.deque(maxlen=64)
        self.test_history = collections.deque(maxlen=10)
        self.test_count = 0
        self.test_button_count = 0
        self.lock = threading.Lock()
        self.active = False
        self._gb_connection = 'connecting'
        self._gb_ever_ready = False
        self._gb_ui = None
        self.process = subprocess.Popen([sys.executable, '-u', str(Path(__file__).resolve()), '--receive'],
            stdout=subprocess.PIPE, universal_newlines=True, bufsize=1)
        self.reader = threading.Thread(target=self.read, daemon=True)
        self.reader.start()

    def read(self):
        for line in self.process.stdout:
            try:
                message = json.loads(line)
                if message['kind'] == 'input':
                    with self.lock:
                        value = message['value']
                        self.test_history.append(value)

                        if value == 'BTN_NEXTPLAYER':
                            self.test_button_count += 1
                        else:
                            self.test_count += 1

                        if self.active:
                            self.items.append((time.monotonic(), message['value']))
                    log('Recu : '+message['value'])
                else:
                    with self.lock:
                        self.items.clear()
                    self._gb_status(message['value'])
                    log(message['value'])
            except (ValueError, KeyError, TypeError):
                log('Message invalide du recepteur')
        self._gb_connection = 'disconnected'
        log('Recepteur Bluetooth arrete')

    def _gb_status(self, message):
        text = str(message).upper()
        if 'PRETE : IMPACTS' in text:
            self._gb_ever_ready = True
            self._gb_connection = 'connected'
        elif 'DECONNECT' in text or 'ARRETE' in text:
            self._gb_connection = 'disconnected'
        elif any(word in text for word in ('RECHERCHE', 'RECEPTION BLUETOOTH', 'CONNECTEE ;')):
            self._gb_connection = 'disconnected' if self._gb_ever_ready else 'connecting'
        elif any(word in text for word in ('ORG.BLUEZ.ERROR', 'AUCUN CONTROLEUR', 'ACCESSDENIED', 'NOTAUTHORIZED')):
            self._gb_connection = 'disconnected'

    def send_hit_led(self, value):
        positions = {
            1:28, 2:49, 3:55, 4:34, 5:22,
            6:40, 7:1, 8:7, 9:16, 10:43,
            11:10, 12:19, 13:37, 14:13, 15:46,
            16:4, 17:52, 18:31, 19:58, 20:25
        }

        effects = {
            'S': (1, 255, 0, 0),
            'D': (2, 0, 255, 0),
            'T': (3, 255, 200, 0)
        }

        if value in ('SB', 'DB'):
            self.send_bull_led()
            return

        if not value or value[0] not in effects:
            return

        if not value[1:].isdigit():
            return

        number = int(value[1:])
        if number not in positions:
            return

        cmd, r, g, b = effects[value[0]]
        payload = bytearray(16)
        payload[0] = cmd
        payload[1:4] = bytes([r, g, b])
        payload[10] = positions[number]
        payload[12] = 0x14

        self.send_round_led(
            payload.hex(),
            'Animation LED ' + value + ' envoyee'
        )

    def send_bull_led(self):
        self.send_round_led(
            '17ffffff00000000000000003c000001',
            'Animation LED SB/DB envoyee'
        )

    def send_round_led(self,
                       led_hex='117d00007d0000000000100005000001',
                       led_log='Animation LED du round envoyee'):
        try:
            import dbus
            bluez = 'org.bluez'
            bus = dbus.SystemBus()
            manager = dbus.Interface(
                bus.get_object(bluez, '/'),
                'org.freedesktop.DBus.ObjectManager'
            )
            objects = manager.GetManagedObjects()
            device = next((str(path) for path, interfaces in objects.items()
                if interfaces.get(bluez + '.Device1', {}).get('Address', '').upper() == ADDRESS
                and interfaces.get(bluez + '.Device1', {}).get('Connected', False)), None)
            if device is None:
                log('LED round : GranBoard non connectee')
                return
            char_path = next((str(path) for path, interfaces in objects.items()
                if str(path).startswith(device + '/')
                and interfaces.get(bluez + '.GattCharacteristic1', {}).get('UUID', '').lower() == WRITE_UUID), None)
            if char_path is None:
                log('LED round : caracteristique d’ecriture introuvable')
                return
            payload = bytes.fromhex(led_hex)
            char = dbus.Interface(
                bus.get_object(bluez, char_path),
                bluez + '.GattCharacteristic1'
            )
            char.WriteValue(
                dbus.Array([dbus.Byte(x) for x in payload], signature='y'),
                dbus.Dictionary({}, signature='sv')
            )
            log(led_log)
        except Exception as error:
            log('LED round : ' + str(error))

    def begin(self):
        with self.lock:
            self.items.clear()
            self.active = True

    def end(self):
        with self.lock:
            self.active = False
            self.items.clear()

    def poll(self):
        if self._gb_ui is not None:
            self._gb_ui()
        with self.lock:
            while self.items:
                when, value = self.items.popleft()
                if time.monotonic()-when <= 2:
                    if value in ('SB', 'DB') or (
                        value[0:1] in ('S', 'D', 'T')
                        and value[1:].isdigit()
                    ):
                        threading.Thread(
                            target=self.send_hit_led,
                            args=(value,),
                            daemon=True
                        ).start()
                    return value
        time.sleep(0.002)
        return None

    def close(self):
        if self.process.poll() is None:
            self.process.terminate()
            try:
                self.process.wait(timeout=8)
            except subprocess.TimeoutExpired:
                self.process.kill()
                self.process.wait()
        self.process.stdout.close()
        self.reader.join(timeout=1)


def preflight():
    import fcntl
    folder = Path.home()/'.local/share/raspydarts-granboard'
    folder.mkdir(parents=True, exist_ok=True)
    lock = open(str(folder/'session.lock'), 'a')
    try:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except OSError:
        lock.close()
        raise RuntimeError('Le mode GranBoard est deja lance.')
    processes = subprocess.check_output(['ps','-eo','pid=,args='],universal_newlines=True)
    for line in processes.splitlines():
        fields = line.split()
        if len(fields)>1 and int(fields[0]) != os.getpid() and any(
                Path(x).name in ('raspydarts.py','ChtiGranBoard.py','ChtiDartMate.py','test_granboard_bt.py')
                for x in fields[1:]) and any('python' in x for x in fields[1:]):
            lock.close()
            raise RuntimeError('Ferme Raspydarts ou le pont ChtiGranBoard avant ce mode.')
    return lock


def attach(module, inputs):
    cls = module.Craspberry
    original = cls.listen_inputs

    def start_reader(self):
        self.inputs = []
        self.outputs = []
        self.target_reader = None

    def listen(self, *args, **kwargs):
        inputs.begin()
        try:
            return original(self, *args, **kwargs)
        finally:
            inputs.end()

    def target(self, raw=False):
        if not self.target_enabled:
            return None

        value = inputs.poll()

        if value is not None:
            if value.startswith("BTN_"):
                self.dart_time = None
            else:
                self.dart_time = time.monotonic()

        return value

    def diagnostic(self):
        value = inputs.poll()
        return [0, value] if value else []

    def granboard_led_round(self):
        inputs.send_round_led()

    cls.start_target_reader = start_reader
    cls.listen_inputs = listen
    cls.read_target = target
    cls.test_target = diagnostic
    cls.granboard_led_round = granboard_led_round


# CHTI_GRANBOARD_BADGE_V1

def install_granboard_badge(inputs):
    import pygame
    from include import cscreen
    classes = [item for item in vars(cscreen).values()
               if inspect.isclass(item) and item.__module__ == cscreen.__name__
               and 'update_screen' in item.__dict__]
    if len(classes) != 1:
        raise RuntimeError('Classe ecran non reconnue pour indicateur GranBoard')
    screen_class = classes[0]
    original = screen_class.update_screen
    ui = {'screen': None, 'shown': None, 'next': 0.0,
          'cache': None, 'image': None}

    def draw(screen):
        surface = screen.screen
        width, height = surface.get_size()
        if width < 240 or height < 160 or not pygame.font.get_init():
            return None
        state = inputs._gb_connection
        labels = {'connected': ('CONNECTEE', (55, 220, 150)),
                  'connecting': ('CONNEXION...', (255, 192, 55)),
                  'disconnected': ('DECONNECTEE', (255, 95, 95))}
        label, color = labels.get(state, labels['disconnected'])
        size = max(16, min(24, int(height * 0.023)))
        key = (state, size)
        if ui['cache'] != key:
            font = pygame.font.SysFont('DejaVu Sans', size, bold=True)
            ui['image'] = font.render('GRANBOARD  |  '+label, True, color)
            ui['cache'] = key
        text = ui['image']
        margin = max(8, int(height * 0.012))
        panel_width = min(width-2*margin, max(int(size*22), text.get_width()+44))
        panel_height = text.get_height()+18
        area = pygame.Rect(margin, margin, panel_width, panel_height)
        old_clip = surface.get_clip()
        try:
            surface.set_clip(area)
            pygame.draw.rect(surface, (13, 22, 29), area)
            pygame.draw.rect(surface, color, area, 2)
            pygame.draw.circle(surface, color, (area.x+14, area.centery), 5)
            surface.blit(text, (area.x+27, area.y+(panel_height-text.get_height())//2))
        finally:
            surface.set_clip(old_clip)
        ui['shown'] = state
        return area

    def update(screen, *args, **kwargs):
        result = original(screen, *args, **kwargs)
        ui['screen'] = screen
        area = draw(screen)
        if area is not None:
            screen.display.update(area)
        return result

    def pump():
        # Called by the main thread while Raspydarts waits for input.
        now = time.monotonic()
        if now < ui['next']:
            return
        ui['next'] = now+0.2
        screen = ui['screen']
        if screen is not None and inputs._gb_connection != ui['shown']:
            area = draw(screen)
            if area is not None:
                screen.display.update(area)

    screen_class.update_screen = update
    inputs._gb_ui = pump


def run_game(game_args=None):
    lock = preflight()
    inputs = None
    def stop_game(signum, frame):
        raise KeyboardInterrupt()
    signal.signal(signal.SIGTERM, stop_game)
    try:
        root = Path(__file__).resolve().parent
        os.chdir(root)
        sys.path.insert(0, str(root))
        from include import craspberry
        inputs = Inputs()

        # Fermeture Bluetooth avant un arret force de RaspyDarts
        original_exit = os._exit

        def clean_exit(status):
            try:
                inputs.close()
            finally:
                original_exit(status)

        os._exit = clean_exit
        attach(craspberry, inputs)

        # CHTI GRANBOARD : file Bluetooth
        import queue

        led_queue = queue.Queue(maxsize=64)
        original_led = inputs.send_round_led

        def led_worker():
            while True:
                args, kwargs = led_queue.get()
                try:
                    original_led(*args, **kwargs)
                except Exception as error:
                    log("Erreur LED : " + str(error))
                finally:
                    time.sleep(0.070)
                    led_queue.task_done()

        def queued_led(*args, **kwargs):
            try:
                led_queue.put_nowait((args, kwargs))
            except queue.Full:
                log("File LED GranBoard pleine")

        inputs.send_round_led = queued_led

        # CHTI GRANBOARD : guidage lumineux
        original_target_leds = craspberry.Craspberry.set_target_leds

        # CHTI GRANBOARD V6 : couleurs Cricket
        from games.classic import Cricket

        cricket_goals = {"data": None, "payload": None}

        original_cricket_pre = Cricket.Game.pre_dart_check

        def granboard_cricket_pre(game, players, actual_round,
                                 actual_player, player_launch):
            result = original_cricket_pre(
                game, players, actual_round,
                actual_player, player_launch
            )

            payload = bytearray(20)

            for ind, header in enumerate(game.headers):
                if not str(header).isdigit():
                    continue

                number = int(header)

                if not 1 <= number <= 20:
                    continue

                if game.enculette:
                    target = game.get_enculette_current_target_index(
                        players[actual_player]
                    )
                    if ind != target:
                        continue

                state = game.get_column_state(
                    actual_player, players, ind
                )

                marks = int(
                    players[actual_player].get_col_value(ind)
                )

                if state == 4:
                    color = 0
                elif marks >= 3:
                    color = 1
                else:
                    color = 4

                payload[number - 1] = color

            cricket_goals["data"] = game.raspberry.target_leds
            cricket_goals["payload"] = payload.hex()

            return result

        Cricket.Game.pre_dart_check = granboard_cricket_pre

        def granboard_send_goals(valeur):

            if (
                valeur
                and cricket_goals["payload"] is not None
                and valeur == cricket_goals["data"]
            ):
                inputs.send_round_led(
                    cricket_goals["payload"],
                    "Guidage Cricket V6 vert/rouge"
                )
                return

            payload = bytearray(20)
            numbers = set()

            for element in str(valeur or "").split("|"):
                segment = element.split("#", 1)[0].strip().upper()

                if len(segment) < 2:
                    continue

                if segment[0] not in ("S", "D", "T"):
                    continue

                if not segment[1:].isdigit():
                    continue

                number = int(segment[1:])

                if 1 <= number <= 20:
                    numbers.add(number)
                    payload[number - 1] = 5

            inputs.send_round_led(
                payload.hex(),
                "Guidage GranBoard : " + str(sorted(numbers))
            )

        def granboard_target_leds(rpi, valeur):
            cricket_goals["data"] = None
            cricket_goals["payload"] = None
            result = original_target_leds(rpi, valeur)

            if not valeur:
                granboard_send_goals("")

            return result

        craspberry.Craspberry.set_target_leds = granboard_target_leds

        log("Guidage lumineux GranBoard active")


        threading.Thread(
            target=led_worker,
            daemon=True
        ).start()

        # CHTI GRANBOARD : evenements RaspyDarts
        from include import cevent

        original_publish = cevent.Event.publish

        def granboard_publish(dispatcher, event,
                              data=None, ack=False, limit=None):

            animations = {
                "180": "11ffff00ff0000000000100005000000",
                "miss": "17ff000000000000000000001e000001",
                "setwinner": "1100ff000000ff000000100005000000",
                "winner": "11ffff00ff00ff000000100005000000"
            }

            if limit is None or "TARGET" in limit:
                if event == "goal" and not getattr(dispatcher, "quiet", False):
                    granboard_send_goals(data)
                elif event == "off":
                    granboard_send_goals("")

            key = "180" if event == "stroke" and str(data) == "180" else event

            if (
                key in animations
                and (limit is None or "TARGET" in limit)
                and not getattr(dispatcher, "quiet", False)
            ):
                inputs.send_round_led(
                    animations[key],
                    "Animation GranBoard " + key
                )

            return original_publish(
                dispatcher, event, data, ack, limit
            )

        cevent.Event.publish = granboard_publish

        # CHTI GRANBOARD : detection du BUST
        from games.classic import Ho_One

        original_post_dart = Ho_One.Game.post_dart_check

        def granboard_post_dart(game, *args, **kwargs):
            handler = original_post_dart(game, *args, **kwargs)

            if (
                isinstance(handler, dict)
                and handler.get("sound") == "whatamess"
                and handler.get("return_code") == 1
            ):
                inputs.send_round_led(
                    "17ff000000000000000000003c000001",
                    "Animation GranBoard BUST"
                )

            return handler

        Ho_One.Game.post_dart_check = granboard_post_dart

        log("Animation GranBoard BUST activee")


        log("Animations GranBoard V3 activees")

        from include import cscreen

        original_round = cscreen.Screen.sound_start_round

        def sound_start_round(screen, *args, **kwargs):
            threading.Thread(
                target=inputs.send_round_led,
                daemon=True
            ).start()
            return original_round(screen, *args, **kwargs)

        cscreen.Screen.sound_start_round = sound_start_round
        log("Animation LED GranBoard activee")

        from include import cgranboardmenu
        cgranboardmenu.granboard_inputs = inputs
        install_granboard_badge(inputs)
        log('Mode GranBoard actif ; matrice ED110 remplacee pour cette session.')
        sys.argv = [str(root / 'raspydarts.py')] + list(game_args or [])
        runpy.run_path(str(root / 'raspydarts.py'), run_name='__main__')
    finally:
        if inputs:
            inputs.close()
        lock.close()



if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    modes = parser.add_mutually_exclusive_group(required=True)
    for mode in ('run','receive','test','check'):
        modes.add_argument('--'+mode,action='store_true')
    if sys.argv[1:2] == ['--run']:
        args = parser.parse_args(['--run'])
        game_args = sys.argv[2:]
    else:
        args = parser.parse_args()
        game_args = []
    if game_args and not args.run:
        parser.error("Unexpected arguments")
    try:
        if args.run:
            run_game(game_args)
        elif args.receive or args.test:
            receive(human=args.test)
        elif args.check:
            lock = preflight()
            lock.close()
    except KeyboardInterrupt:
        pass
    except Exception as error:
        log(error)
        sys.exit(1)
