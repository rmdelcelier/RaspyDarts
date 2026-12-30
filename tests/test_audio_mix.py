"""No audio server, pygame, speakers or user configuration needed."""
import copy
import gettext
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch, Mock

from include import caudio, caudiomix as mix, cconfig


def stream(index, name, pid):
    return {'index': index, 'client': index+1, 'sink': 1,
            'properties': {'application.name': name, 'application.process.id': str(pid)},
            'volume': {'left': {'value': 60000}, 'right': {'value': 30000}}}


class AudioTests(unittest.TestCase):
    def setUp(self):
        self.m = mix.Mixer()
        self.m.output = 'bluetooth'
        self.pc = {'name': 'alsa_output.pci', 'index': 1}
        self.bt = {'name': 'bluez_output.AA_BB_CC_DD_EE_FF.1', 'index': 2, 'description': 'Speaker'}
        self.sinks = [self.pc, self.bt]
        self.game = stream(10, 'python3', os.getpid())
        self.player = stream(11, 'Firefox', os.getpid()+10)
        self.other = stream(12, 'python3', os.getpid()+2)
        self.streams = [self.game, self.player, self.other]
        self.calls = []
        mock = patch.object(mix, 'pactl', self.call)
        mock.start()
        self.addCleanup(mock.stop)

    def call(self, *args):
        import json
        if args[:3] == ('-f', 'json', 'list'):
            return json.dumps(self.sinks if args[-1] == 'sinks' else self.streams)
        if args == ('get-default-sink',):
            return self.pc['name']
        self.calls.append(args)
        row = next(s for s in self.streams if s['index'] == int(args[1]))
        if args[0] == 'move-sink-input':
            row['sink'] = next(s['index'] for s in self.sinks if s['name'] == args[2])
        elif args[0] == 'set-sink-input-volume':
            for channel, value in zip(row['volume'].values(), args[2:]):
                channel['value'] = int(value)
        else:
            self.fail(args)

    def volumes(self):
        return [s['volume']['left']['value'] for s in self.streams]

    def test_legacy_auto_order(self):
        self.assertEqual(caudio.choose('auto', [('hdmi', 'screen'), ('usb', 'card')]), ('usb', 'card'))

    def test_no_legacy_thread_for_system_or_bt(self):
        with patch.object(mix, 'mixer'), patch.object(caudio.threading, 'Thread') as worker, \
                patch.object(caudio, '_intro', {'sink': ('hdmi', 'screen')}), patch.object(caudio, '_generation', 0):
            caudio.apply('bluetooth', Mock())
            worker.assert_not_called()
            self.assertIsNone(caudio._intro['sink'])
            caudio.apply('auto', Mock())
            worker.return_value.start.assert_called_once()

    def test_save_reload(self):
        with tempfile.TemporaryDirectory() as folder:
            config = object.__new__(cconfig.Config)
            config.logs = Mock()
            config.config = copy.deepcopy(cconfig.DefaultConfig)
            config.configFile = str(Path(folder)/'raspydarts.cfg')
            config.config['SectionGlobals'].update(mix_balance=65, voice_tone=25,
                                                   sound_output='bt_AA_BB_CC_DD_EE_FF')
            config.write_file()
            values = config.read_file('SectionGlobals')
            self.assertEqual(str(values['mix_balance']), '65')
            self.assertEqual(str(values['voice_tone']), '25')
            self.assertEqual(values['sound_output'], 'bt_AA_BB_CC_DD_EE_FF')

    def test_translations(self):
        for lang in ('fr_FR', 'en_GB', 'de_DE', 'es_ES', 'it_IT', 'nl_NL'):
            with Path('locales', lang, 'LC_MESSAGES', 'pydarts.mo').open('rb') as f:
                catalog = gettext.GNUTranslations(f)
            self.assertNotEqual(catalog.gettext('mix_balance'), 'mix_balance')

    def test_no_default_change(self):
        self.m.output = 'auto'
        self.m.update()
        self.assertEqual(self.calls, [])

    def test_multiple_speakers(self):
        other = dict(self.bt, name='bluez_sink.00_11_22_33_44_55.a2dp_sink', index=3)
        self.sinks.append(other)
        self.assertEqual(len(set(mix.outputs().values())), 2)
        self.assertIs(mix.destination(self.sinks, other['name']), other)
        self.m.output = mix.bluetooth(other)
        self.m.update()
        self.assertEqual(self.game['sink'], 3)
        self.assertEqual(self.player['sink'], 3)
        self.assertEqual(self.other['sink'], 1)

    def test_reconnect_new_profile(self):
        self.m.output = mix.bluetooth(self.bt)
        self.sinks.pop()
        self.m.update()
        self.assertIsNone(self.m.target)
        self.assertFalse(self.calls)
        self.sinks.append(dict(self.bt, name=self.bt['name'][:-1]+'2', index=7))
        self.m.update()
        self.assertEqual(self.game['sink'], 7)

    def test_refresh(self):
        ui = Mock(res={'x': 800}, res_y_16=37)
        ui.lang.translate.side_effect = lambda text: text
        ui.dropdown.side_effect = ['refresh', mix.bluetooth(self.bt)]
        with patch.object(mix, 'outputs', side_effect=[{}, mix.outputs()]):
            choice, names = mix.select(ui, 'bluetooth')
        self.assertEqual(names[choice], 'Speaker')
        self.assertEqual(ui.dropdown.call_count, 2)

    def test_cancel(self):
        ui = Mock(res={'x': 800}, res_y_16=37)
        ui.dropdown.return_value = 'escape'
        self.assertEqual(mix.select(ui, 'bluetooth')[0], 'escape')

    def test_no_server(self):
        with patch.object(mix, 'pactl', side_effect=FileNotFoundError):
            self.assertEqual(mix.outputs(), {})

    def test_no_compounding(self):
        self.m.update()
        self.player['volume']['left']['value'] += 4
        before = self.volumes()
        for _ in range(100):
            self.m.update()
        self.assertEqual(self.volumes(), before)
        self.m.update(restore=True)
        self.assertEqual(self.volumes(), [60000]*3)

    def test_native_player_priority(self):
        player = stream(13, 'Spotify', 0)
        self.streams.append(player)
        self.m.update()
        self.assertEqual(player['sink'], 2)
        self.assertEqual(self.player['sink'], 1)

    def test_mix_extremes(self):
        self.m.balance = 100
        self.m.update()
        self.assertEqual(self.volumes()[0], 0)
        self.m.balance = 0
        self.m.update()
        self.assertEqual(self.volumes()[:2], [60000, 0])

    def test_voice_filter(self):
        from include import cvoicetone
        from array import array
        raw = array('h', [1000, 0]*500).tobytes()
        self.assertEqual(cvoicetone.filtered(raw, 22050, 2, 100), raw)
        result = array('h', cvoicetone.filtered(raw, 22050, 2, 25))
        self.assertLess(result[-2], 600)
        self.assertEqual(result[-1], 0)
