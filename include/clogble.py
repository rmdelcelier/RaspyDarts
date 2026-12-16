#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Envoyer mes journaux, borne sans réseau : the archive given in Bluetooth Low Energy to the page
of RaspyHub (https://raspydarts.raspyhub.fr/journaux, Web Bluetooth : Chrome on Android, Bluefy on
iPhone), which sends it. Started by the game while its screen Bluetooth is shown (include/clogsend.py),
stopped by it ; stops by itself after LIFE.

The service (the same UUID in the page of RaspyHub) :
- CODE (write) : the 6 figures shown on the borne ; a wrong code : refused, the phone disconnected,
  after TRIES wrong codes the server stops
- META (read) : JSON {size, chunk, sha256, infos, machine_id, version}
- INDEX (write) : the number of the part wanted (uint32 little-endian)
- CHUNK (read) : this part (CHUNK bytes, fewer for the last one)
META and CHUNK are read only by a phone which gave the code.

What happens is written on stdout for the game, one line each :
    ready <name> | none <reason> | connected | authorized | refused | progress <n> <total> | done | locked

Usage :
    python3 include/clogble.py <folder of journaux.tar.gz and journaux.json> <code>
"""
import hashlib
import json
import os
import signal
import sys

import dbus
import dbus.exceptions
import dbus.service
from dbus.mainloop.glib import DBusGMainLoop
from gi.repository import GLib

SERVICE = '77efe297-74ec-4cdc-b1ca-1339f8035351'
CODE = 'e7913531-70da-4ea5-8528-29d3f1616dab'
META = 'fb8b64cc-a5ad-4375-90cd-2c2387bd9699'
INDEX = 'ae5b4d62-0449-4783-9d71-d20b26d632b8'
CHUNK = '51eb973a-f30d-4aa1-a25a-af3d731c8f90'
CHUNK_SIZE = 480
LIFE = 15 * 60
TRIES = 5

BLUEZ = 'org.bluez'
ADAPTER = 'org.bluez.Adapter1'
DEVICE = 'org.bluez.Device1'
GATT_MANAGER = 'org.bluez.GattManager1'
ADVERTISING_MANAGER = 'org.bluez.LEAdvertisingManager1'
PROPERTIES = 'org.freedesktop.DBus.Properties'
OBJECT_MANAGER = 'org.freedesktop.DBus.ObjectManager'
ROOT = '/org/raspydarts/journaux'


def say(*words):
    print(' '.join(str(word) for word in words), flush=True)


class NotPermitted(dbus.exceptions.DBusException):
    _dbus_error_name = 'org.bluez.Error.NotPermitted'


class InvalidArgs(dbus.exceptions.DBusException):
    _dbus_error_name = 'org.freedesktop.DBus.Error.InvalidArgs'


class Advertisement(dbus.service.Object):
    '''
    What the phones see : the service (the page asks for it), the name of the borne if it holds
    '''
    def __init__(self, bus, name):
        self.path = f'{ROOT}/advertisement'
        self.name = name
        dbus.service.Object.__init__(self, bus, self.path)

    def properties(self):
        found = {'Type': 'peripheral', 'ServiceUUIDs': dbus.Array([SERVICE], signature='s'), 'Discoverable': True}
        if self.name:
            found['LocalName'] = self.name
        return {'org.bluez.LEAdvertisement1': found}

    @dbus.service.method(PROPERTIES, in_signature='s', out_signature='a{sv}')
    def GetAll(self, interface):    # pylint: disable=invalid-name
        return self.properties().get(interface, {})

    @dbus.service.method('org.bluez.LEAdvertisement1')
    def Release(self):    # pylint: disable=invalid-name
        pass


class Characteristic(dbus.service.Object):
    def __init__(self, bus, server, number, uuid, flags):
        self.path = f'{ROOT}/service/char{number}'
        self.server = server
        self.uuid = uuid
        self.flags = flags
        dbus.service.Object.__init__(self, bus, self.path)

    def properties(self):
        return {'org.bluez.GattCharacteristic1': {
            'Service': dbus.ObjectPath(f'{ROOT}/service'), 'UUID': self.uuid,
            'Flags': dbus.Array(self.flags, signature='s'), 'Descriptors': dbus.Array([], signature='o')}}

    @dbus.service.method(PROPERTIES, in_signature='s', out_signature='a{sv}')
    def GetAll(self, interface):    # pylint: disable=invalid-name
        return self.properties().get(interface, {})

    @dbus.service.method('org.bluez.GattCharacteristic1', in_signature='a{sv}', out_signature='ay')
    def ReadValue(self, options):    # pylint: disable=invalid-name
        return dbus.ByteArray(self.server.read(self.uuid, str(options.get('device', '')), int(options.get('offset', 0))))

    @dbus.service.method('org.bluez.GattCharacteristic1', in_signature='aya{sv}')
    def WriteValue(self, value, options):    # pylint: disable=invalid-name
        self.server.write(self.uuid, str(options.get('device', '')), bytes(value))

    @dbus.service.method('org.bluez.GattCharacteristic1')
    def StartNotify(self):    # pylint: disable=invalid-name
        raise NotPermitted('no notification')

    @dbus.service.method('org.bluez.GattCharacteristic1')
    def StopNotify(self):    # pylint: disable=invalid-name
        pass


class Application(dbus.service.Object):
    '''
    The service and its characteristics, given to BlueZ (GattManager1.RegisterApplication)
    '''
    def __init__(self, bus, server):
        self.path = ROOT
        dbus.service.Object.__init__(self, bus, self.path)
        self.service_path = f'{ROOT}/service'
        self.characteristics = [Characteristic(bus, server, 0, CODE, ['write']),
                                Characteristic(bus, server, 1, META, ['read']),
                                Characteristic(bus, server, 2, INDEX, ['write']),
                                Characteristic(bus, server, 3, CHUNK, ['read'])]

    @dbus.service.method(OBJECT_MANAGER, out_signature='a{oa{sa{sv}}}')
    def GetManagedObjects(self):    # pylint: disable=invalid-name
        objects = {dbus.ObjectPath(self.service_path): {'org.bluez.GattService1': {
            'UUID': SERVICE, 'Primary': True,
            'Characteristics': dbus.Array([dbus.ObjectPath(item.path) for item in self.characteristics], signature='o')}}}
        for item in self.characteristics:
            objects[dbus.ObjectPath(item.path)] = item.properties()
        return objects


class Server:
    def __init__(self, bus, loop, folder, code):
        self.bus = bus
        self.loop = loop
        self.code = code
        with open(os.path.join(folder, 'journaux.tar.gz'), 'rb') as source:
            self.data = source.read()
        with open(os.path.join(folder, 'journaux.json'), encoding='utf-8') as source:
            meta = json.load(source)
        self.meta = json.dumps({'size': len(self.data), 'chunk': CHUNK_SIZE, 'sha256': hashlib.sha256(self.data).hexdigest(),
                                'infos': meta.get('infos', ''), 'machine_id': meta.get('machine_id', ''),
                                'version': meta.get('version', '')}, ensure_ascii=False).encode('utf-8')
        self.total = max(1, -(-len(self.data) // CHUNK_SIZE))
        self.allowed = set()
        self.index = {}
        self.wrong = 0
        self.seen = set()

    def known(self, device):
        if device not in self.seen:
            self.seen.add(device)
            say('connected')

    def read(self, uuid, device, offset):
        self.known(device)
        if device not in self.allowed:
            raise NotPermitted('code first')
        if uuid == META:
            return self.meta[offset:]
        if uuid == CHUNK:
            number = self.index.get(device, 0)
            if offset == 0:
                say('progress', number + 1, self.total)
                if number + 1 >= self.total:
                    say('done')
            return self.data[number * CHUNK_SIZE:(number + 1) * CHUNK_SIZE][offset:]
        raise NotPermitted('not readable')

    def write(self, uuid, device, value):
        self.known(device)
        if uuid == CODE:
            if value.decode('ascii', 'replace').strip() == self.code:
                self.allowed.add(device)
                say('authorized')
                return
            # A wrong code takes back the right given before (another person on the same phone)
            self.allowed.discard(device)
            self.wrong += 1
            say('refused')
            # The answer first (the page says « code faux »), then the phone sent away
            GLib.timeout_add(500, self.disconnect, device)
            if self.wrong >= TRIES:
                say('locked')
                GLib.timeout_add(1000, self.loop.quit)
            raise NotPermitted('wrong code')
        if uuid == INDEX:
            if device not in self.allowed:
                raise NotPermitted('code first')
            if len(value) != 4:
                raise InvalidArgs('uint32 little-endian')
            number = int.from_bytes(value, 'little')
            if number >= self.total:
                raise InvalidArgs('no such part')
            self.index[device] = number
            return
        raise NotPermitted('not writable')

    def disconnect(self, device):
        try:
            dbus.Interface(self.bus.get_object(BLUEZ, device), DEVICE).Disconnect(
                reply_handler=lambda: None, error_handler=lambda error: None)
        except dbus.exceptions.DBusException:
            pass
        return False


def adapter_path(bus):
    manager = dbus.Interface(bus.get_object(BLUEZ, '/'), OBJECT_MANAGER)
    for path, interfaces in manager.GetManagedObjects().items():
        if GATT_MANAGER in interfaces and ADVERTISING_MANAGER in interfaces:
            return path
    return None


def main():
    if len(sys.argv) != 3:
        print(__doc__)
        return 2
    folder, code = sys.argv[1], sys.argv[2]
    DBusGMainLoop(set_as_default=True)
    loop = GLib.MainLoop()
    try:
        bus = dbus.SystemBus()
        path = adapter_path(bus)
    except dbus.exceptions.DBusException as error:
        say('none', f'bluez {error.get_dbus_name()}')
        return 1
    if path is None:
        say('none', 'no adapter')
        return 1
    try:
        server = Server(bus, loop, folder, code)
    except (OSError, ValueError) as error:
        say('none', f'archive {error}')
        return 1
    adapter = bus.get_object(BLUEZ, path)
    properties = dbus.Interface(adapter, PROPERTIES)
    # Switched on for the time of the sending only, as it was found after
    was_powered = bool(properties.Get(ADAPTER, 'Powered'))
    if not was_powered:
        try:
            properties.Set(ADAPTER, 'Powered', dbus.Boolean(True))
        except dbus.exceptions.DBusException as error:
            say('none', f'power {error.get_dbus_name()}')
            return 1
    name = str(properties.Get(ADAPTER, 'Alias') or '')
    application = Application(bus, server)
    gatt = dbus.Interface(adapter, GATT_MANAGER)
    advertising = dbus.Interface(adapter, ADVERTISING_MANAGER)
    state = {'application': False, 'advertisement': None, 'status': 1}

    def stop(*_args):
        loop.quit()
        return False

    def advertised(_ignored=None):
        state['status'] = 0
        say('ready', state['advertisement'].name or '-')

    def advertise(with_name):
        state['advertisement'] = Advertisement(bus, name if with_name else '')
        advertising.RegisterAdvertisement(state['advertisement'].path, {}, reply_handler=advertised,
                                          error_handler=lambda error: not_advertised(error, with_name))

    def not_advertised(error, with_name):
        if with_name:
            # The name does not hold with the service in 31 bytes : without it (the page asks
            # for the service, the borne is the only one found)
            state['advertisement'].remove_from_connection()
            advertise(False)
            return
        say('none', f'advertising {error.get_dbus_name()}')
        loop.quit()

    def registered():
        state['application'] = True
        advertise(bool(name))

    def not_registered(error):
        say('none', f'gatt {error.get_dbus_name()}')
        loop.quit()

    gatt.RegisterApplication(application.path, {}, reply_handler=registered, error_handler=not_registered)
    GLib.timeout_add_seconds(LIFE, stop)
    # The game gone (its end of the pipe closed) : stopped too
    GLib.io_add_watch(sys.stdin.fileno(), GLib.IO_HUP | GLib.IO_ERR, stop)
    GLib.unix_signal_add(GLib.PRIORITY_DEFAULT, signal.SIGTERM, stop)
    GLib.unix_signal_add(GLib.PRIORITY_DEFAULT, signal.SIGINT, stop)
    try:
        loop.run()
    finally:
        try:
            if state['advertisement'] is not None and state['status'] == 0:
                advertising.UnregisterAdvertisement(state['advertisement'].path)
            if state['application']:
                gatt.UnregisterApplication(application.path)
            if not was_powered:
                properties.Set(ADAPTER, 'Powered', dbus.Boolean(False))
        except dbus.exceptions.DBusException:
            pass
    return state['status']


if __name__ == '__main__':
    sys.exit(main())
