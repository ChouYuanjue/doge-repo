"""Exercise the Life command at the plugin boundary without a live QQ account."""
import asyncio
import sys
import tempfile
import types
import unittest
from contextlib import aclosing
from pathlib import Path
from unittest.mock import patch

import numpy as np

PLUGINS = Path(__file__).resolve().parents[1] / 'plugins'
sys.path.insert(0, str(PLUGINS))
data = sys.modules.setdefault('data', types.ModuleType('data'))
plugins = sys.modules.setdefault('data.plugins', types.ModuleType('data.plugins'))
plugins.__path__ = [str(PLUGINS)]
data.plugins = plugins

from doge_playground import main as lab
from data.plugins.doge_shared.visual_lab_fun import _life_step


class LifeHandoffTests(unittest.IsolatedAsyncioTestCase):
    def setUp(self):
        root = Path(self.enterContext(tempfile.TemporaryDirectory()))
        self.bot = object.__new__(lab.DogePlayground)
        self.bot.data_dir = root
        self.bot.life_store = lab.LifeSessionStore(root / 'boards')
        self.enterContext(patch.object(lab, 'image_result', lambda event, path, caption: path))
        self.enterContext(patch.object(lab, 'text_result', lambda event, text, **kwargs: text))

    def command(self, session, payload):
        event = types.SimpleNamespace(unified_msg_origin=session, message_str='/lab ' + payload)
        return self.bot.lab(event)

    async def send(self, session, payload):
        async with aclosing(self.command(session, payload)) as replies:
            return await anext(replies)

    async def test_two_continuations_use_successive_grids(self):
        await self.send('a', 'life glider 4 B3/S23 wrap 41')
        expected = self.bot.life_store.load('a')['board']
        for _ in range(7):
            expected = _life_step(expected, boundary='wrap')
        await asyncio.gather(self.send('a', 'life continue 3'), self.send('a', 'conway continue 4'))
        state = self.bot.life_store.load('a')
        self.assertEqual(state['generation'], 11)
        np.testing.assert_array_equal(state['board'], expected)

    async def test_clear_waits_for_pending_render(self):
        started, release = asyncio.Event(), asyncio.Event()
        render = asyncio.to_thread

        async def pause(*args, **kwargs):
            started.set()
            await release.wait()
            return await render(*args, **kwargs)

        with patch.object(lab.asyncio, 'to_thread', pause):
            first = asyncio.create_task(self.send('a', 'life glider 2'))
            await asyncio.wait_for(started.wait(), 3)
            clear = asyncio.create_task(self.send('a', 'life clear'))
            await asyncio.sleep(0)
            release.set()
            await asyncio.gather(first, clear)
        self.assertIsNone(self.bot.life_store.load('a'))

    async def test_other_session_and_upload_do_not_hold_up_the_queue(self):
        async with self.bot.life_store.session_lock('a'):
            text = await asyncio.wait_for(self.send('b', 'life status'), 2)
            self.assertIn('没有保存', text)
        async with aclosing(self.command('a', 'life glider 2')) as replies:
            image = await anext(replies)
            self.assertTrue(image.exists())
            status = await asyncio.wait_for(self.send('a', 'life status'), 2)
            self.assertIn('generation=2', status)
            await self.send('b', 'life glider 2')
            self.assertTrue(image.exists())
        self.assertFalse(image.exists())


if __name__ == '__main__':
    unittest.main()
