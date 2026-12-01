"""归档存储：同名即同一段关系；工具演进不作废记忆；合成 fixture 仍严格。"""
import shutil
from pathlib import Path
import sys
import tempfile
import unittest
from unittest import mock

sys.path[:0] = [str(Path(__file__).resolve().parents[1] / 'tools'),
                str(Path(__file__).resolve().parents[1] / 'runtime')]
import x2_trial
from x2_runtime import Controller, X2Error, companion_path
from test_x2_runtime import request


class CompanionNameTests(unittest.TestCase):
    def test_same_name_maps_to_same_store(self):
        self.assertEqual(x2_trial.companion_id('墨墨'), x2_trial.companion_id(' 墨墨 '))
        self.assertNotEqual(x2_trial.companion_id('墨墨'), x2_trial.companion_id('冬雪'))
        self.assertRegex(x2_trial.companion_id('墨墨'), '^[0-9a-f]{32}$')

    def test_bad_names_are_rejected(self):
        for name in ('', '   ', 'x' * 41, None, 7):
            with self.subTest(name=name), self.assertRaises(X2Error):
                x2_trial.companion_id(name)


class PortableStoreTests(unittest.TestCase):
    def setUp(self):
        self.home = tempfile.mkdtemp(prefix='x2-home-')
        self.addCleanup(shutil.rmtree, self.home, True)
        patcher = mock.patch('pathlib.Path.home', return_value=Path(self.home))
        patcher.start()
        self.addCleanup(patcher.stop)

    def controller(self, identifier, **kwargs):
        c = Controller(identifier, portable=True, **kwargs)
        self.addCleanup(c.close)
        return c

    def test_create_then_resume_keeps_memory(self):
        cid = x2_trial.companion_id('墨墨')
        first = self.controller(cid)
        self.assertFalse(first.resumed)
        self.assertEqual(first.storage, 'COMPANION')
        self.assertEqual(first.view()['storage'], 'COMPANION')
        first.mutate('new', {})
        first.mutate('turn', request(text='我们在蓝灯书店找到地图。'))
        first.mutate('finish', request())
        first.mutate('accept', request(revision=first.view()['revision']))
        first.mutate('end', {})
        first.close()

        again = self.controller(cid)
        self.assertTrue(again.resumed)
        self.assertEqual(len(again.view('蓝灯书店')['recalls']), 1)
        self.assertEqual(again.view()['sessions'], 1)

    def test_tool_hash_change_does_not_invalidate_companion(self):
        cid = x2_trial.companion_id('墨墨')
        first = self.controller(cid)
        first.mutate('new', {})
        first.close()
        # 模拟 tools/ 变化：package_hash 与建立时不同
        with mock.patch('x2_runtime.package_hash', return_value='0' * 64):
            again = self.controller(cid)
            self.assertTrue(again.resumed)
            self.assertEqual(again.view()['sessions'], 1)

    def test_fixture_still_requires_the_same_code(self):
        first = Controller()
        ident = first.identifier
        first.close()
        with mock.patch('x2_runtime.package_hash', return_value='0' * 64):
            with self.assertRaises(X2Error) as caught:
                Controller(ident)
        self.assertEqual(caught.exception.code, 'FIXTURE_VERSION_MISMATCH')

    def test_unknown_companion_id_is_created_not_random(self):
        cid = x2_trial.companion_id('新角色')
        c = self.controller(cid)
        self.assertEqual(c.identifier, cid)
        self.assertTrue(companion_path(cid).is_dir())

    def test_retire_moves_aside_without_deleting(self):
        cid = x2_trial.companion_id('墨墨')
        first = self.controller(cid)
        first.mutate('new', {})
        first.close()
        with mock.patch('pathlib.Path.home', return_value=Path(self.home)):
            retired = x2_trial.retire_store(cid)
        self.assertIsNotNone(retired)
        self.assertTrue(Path(retired).is_dir())
        self.assertFalse(companion_path(cid).exists())
        self.assertIsNone(x2_trial.retire_store(cid))


if __name__ == '__main__':
    unittest.main()
