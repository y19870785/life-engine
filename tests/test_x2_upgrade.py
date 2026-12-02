"""代码更新后旧记忆仍能打开：显式升级走 durable.upgrade，记忆不丢。"""
import shutil
from pathlib import Path
import sys
import tempfile
import unittest
from unittest import mock

sys.path[:0] = [str(Path(__file__).resolve().parents[1] / 'tools'),
                str(Path(__file__).resolve().parents[1] / 'runtime')]
from life_engine import durable
import x2_trial
from x2_runtime import Controller, X2Error, companion_path, upgrade_companion
from test_x2_runtime import request


class UpgradeTests(unittest.TestCase):
    def setUp(self):
        self.home = tempfile.mkdtemp(prefix='x2-upgrade-home-')
        self.addCleanup(shutil.rmtree, self.home, True)
        patcher = mock.patch('pathlib.Path.home', return_value=Path(self.home))
        patcher.start()
        self.addCleanup(patcher.stop)

    def populated(self):
        cid = x2_trial.companion_id('墨墨')
        c = Controller(cid, portable=True)
        c.mutate('new', {})
        c.mutate('turn', request(text='我们在蓝灯书店找到地图。'))
        c.mutate('finish', request())
        c.mutate('accept', request(revision=c.view()['revision']))
        c.mutate('end', {})
        c.close()
        return cid

    def changed_code(self):
        original = durable.release_files
        def release_files(package):
            files = dict(original(package))
            files['runtime/life_engine/extra_upgrade_probe.py'] = b'# new code after upgrade\n'
            return files
        return mock.patch('life_engine.durable.release_files', release_files)

    def test_new_code_blocks_open_until_upgraded(self):
        cid = self.populated()
        with self.changed_code():
            with self.assertRaises(X2Error) as caught:
                Controller(cid, portable=True)
            self.assertEqual(caught.exception.code, 'PACKAGE_MISMATCH')
            upgrade_companion(cid)
            reopened = Controller(cid, portable=True)
            self.addCleanup(reopened.close)
            self.assertTrue(reopened.resumed)
            self.assertEqual(len(reopened.view('蓝灯书店')['recalls']), 1)

    def test_upgrade_keeps_store_directory(self):
        cid = self.populated()
        root = companion_path(cid)
        with self.changed_code():
            upgrade_companion(cid)
        self.assertEqual(companion_path(cid), root)
        self.assertTrue((root / 'x2.json').is_file())

    def test_upgrade_missing_store_is_rejected(self):
        with self.assertRaises(X2Error) as caught:
            upgrade_companion(x2_trial.companion_id('不存在'))
        self.assertEqual(caught.exception.code, 'COMPANION_NOT_FOUND')


if __name__ == '__main__':
    unittest.main()
