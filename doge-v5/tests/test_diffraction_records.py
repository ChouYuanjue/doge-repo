from __future__ import annotations

import sys
import tempfile
import types
import unittest
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from unittest.mock import patch

from PIL import Image, ImageChops

PLUGINS = Path(__file__).resolve().parents[1] / 'plugins'
sys.path.insert(0, str(PLUGINS))
from doge_shared.capabilities import match_invocation, search_capabilities
from doge_shared.diffraction_records import DiffractionRecords
from doge_shared.help_service import render_help
from doge_shared.visual_lab import help_text


class DiffractionTests(unittest.TestCase):
    def setUp(self):
        self.root = Path(self.enterContext(tempfile.TemporaryDirectory()))
        self.records = DiffractionRecords(self.root)

    def test_recombine_after_restart_and_replay_exact_values(self):
        self.records.run('group', ['4', '1', '0.5'])
        self.records.run('group', ['6', '2', '0.7'])
        records = DiffractionRecords(self.root)
        mix, caption = records.run('group', ['mix', 'D1', 'd2'])
        self.assertIn('D3 ·', caption)
        self.assertIn('缝距和缝宽来自 D1，波长来自 D2', caption)
        self.assertIn('/lab diffraction 4.0 1.0 0.7', caption)
        direct, _ = records.run('group', ['4', '1', '0.7'])
        self.assertNotEqual(mix, direct)
        with Image.open(mix) as a, Image.open(direct) as b:
            self.assertIsNone(ImageChops.difference(a, b).getbbox())
        _, reverse = records.run('group', ['mix', 'D2', 'D1'])
        self.assertIn('/lab diffraction 6.0 2.0 0.5', reverse)
        _, chained = records.run('group', ['mix', 'D5', 'D3'])
        self.assertIn('/lab diffraction 6.0 2.0 0.7', chained)

    def test_scope_invalid_inputs_and_failed_renders(self):
        self.records.run('a', [])
        self.assertNotIn('D1', self.records.run('b', ['list'])[1])
        with self.assertRaisesRegex(ValueError, '找不到 D1'):
            self.records.run('b', ['mix', 'D1', 'D1'])
        for args in (['mix'], ['mix', 'D1', 'D2'], ['mix', '4', 'D1'], ['inf'], ['nan'], ['0'], ['list', 'x']):
            with self.subTest(args=args), self.assertRaises(ValueError):
                self.records.run('a', args)
        with patch('doge_shared.diffraction_records.diffraction', side_effect=OSError('render failed')):
            with self.assertRaises(OSError):
                self.records.run('a', [])
        self.assertTrue(self.records.run('a', ['5'])[1].startswith('D2 ·'))

    def test_concurrent_identical_renders_and_retention(self):
        with ThreadPoolExecutor(max_workers=3) as pool:
            replies = list(pool.map(lambda _: self.records.run('a', []), range(3)))
        self.assertEqual(len({path for path, _ in replies}), 3)
        self.assertEqual({msg.split()[0] for _, msg in replies}, {'D1', 'D2', 'D3'})
        with patch.object(self.records, 'LIMIT', 3):
            self.records.run('a', ['mix', 'D2', 'D3'])
            rows = self.records.run('a', ['list'])[1].splitlines()
            self.assertEqual([row.split()[0] for row in rows], ['D4', 'D3', 'D2'])
            with self.assertRaisesRegex(ValueError, '找不到 D1'):
                self.records.run('a', ['mix', 'D1', 'D3'])

    def test_discovery(self):
        self.assertEqual(match_invocation('/lab slit mix D1 D2').capability_id, 'lab.diffraction.mix')
        self.assertEqual(match_invocation('/lab diffraction list').capability_id, 'lab.diffraction.list')
        self.assertIn('/lab diffraction mix', help_text())
        self.assertIn('/lab diffraction list', render_help('lab diffraction')[0])
        self.assertIn('lab.diffraction.mix', [op['id'] for op in search_capabilities('用第一张的缝距和第二张的波长')])


class PlotCommandTests(unittest.IsolatedAsyncioTestCase):
    async def test_other_members_can_use_session_ids(self):
        data = sys.modules.setdefault('data', types.ModuleType('data'))
        plugins = sys.modules.setdefault('data.plugins', types.ModuleType('data.plugins'))
        plugins.__path__ = [str(PLUGINS)]
        data.plugins = plugins
        from doge_playground import main as lab

        root = Path(self.enterContext(tempfile.TemporaryDirectory()))
        bot = object.__new__(lab.DogePlayground)
        bot.diffraction_records = DiffractionRecords(root)
        self.enterContext(patch.object(lab, 'image_result', lambda event, path, caption: caption))
        self.enterContext(patch.object(lab, 'text_result', lambda event, text, **kwargs: text))

        async def issue(sender, command):
            event = types.SimpleNamespace(unified_msg_origin='group', get_sender_id=lambda: sender,
                                          message_str='/lab ' + command)
            return [reply async for reply in bot.lab(event)][0]

        await issue('Alice', 'diffraction 4 1 0.5')
        await issue('Bob', 'slit 6 2 0.7')
        self.assertIn('D2 ·', await issue('Carol', 'diffraction list'))
        self.assertIn('/lab diffraction 4.0 1.0 0.7', await issue('Carol', 'diffraction mix D1 D2'))
        self.assertFalse(list(root.rglob('*.png')))


if __name__ == '__main__':
    unittest.main()
