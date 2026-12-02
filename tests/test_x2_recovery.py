"""恢复与身份：卡住的回合能救回、空故事能继续、回忆写的是真角色名。"""
from pathlib import Path
import sys
import unittest
from unittest import mock

sys.path[:0] = [str(Path(__file__).resolve().parents[1] / 'tools'),
                str(Path(__file__).resolve().parents[1] / 'runtime')]
import x2_character
import x2_trial
from x2_runtime import Controller, X2Error
from test_x2_runtime import request


class RecoveryTests(unittest.TestCase):
    def controller(self, identifier=None):
        c = Controller(identifier)
        self.addCleanup(c.close)
        return c

    def test_stuck_turn_without_any_write_is_recovered(self):
        c = self.controller()
        c.mutate('new', {})
        # 模拟"begin 已写入 pending，但联网前就崩溃、什么都没落库"
        with mock.patch.object(Controller, 'execute_pending', side_effect=RuntimeError('crash')):
            with self.assertRaises(X2Error) as caught:
                c.mutate('turn', request(text='这句话没有写进去'))
        self.assertEqual(caught.exception.code, 'RECOVERY_REQUIRED')
        self.assertIsNotNone(c.state['pending'])
        identifier = c.identifier
        c.close()

        again = self.controller(identifier)  # 以前这里会一直 RECOVERY_REQUIRED
        self.assertIsNone(again.state['pending'], '无任何写入的 pending 应被安全丢弃')
        self.assertEqual(again.view()['phase'], 'ended')

    def test_empty_session_reopens_as_ended(self):
        c = self.controller()
        c.mutate('new', {})
        identifier = c.identifier
        c.close()

        again = self.controller(identifier)
        self.assertEqual(again.view()['phase'], 'ended')
        again.mutate('new', {})  # 不再 END_ROLEPLAY_FIRST 死角
        self.assertEqual(again.view()['phase'], 'roleplay')


class CharacterIdentityTests(unittest.TestCase):
    def test_recall_uses_the_actual_character_name(self):
        character = x2_character.Character('审计角色', '你在便利店上夜班，说话随意。')
        c = Controller(character=character)
        self.addCleanup(c.close)
        c.mutate('new', {})
        c.mutate('turn', request(text='我们在蓝灯书店找到地图。'))
        c.mutate('finish', request())
        c.mutate('accept', request(revision=c.view()['revision']))
        recall = c.view('蓝灯书店')['recalls'][0]
        self.assertIn('审计角色', recall['content'])
        self.assertNotIn('灯塔守望者', recall['content'])
        self.assertEqual(c.view()['character_name'], '审计角色')


class SessionLimitTests(unittest.TestCase):
    def setUp(self):
        import shutil, tempfile
        self.home = tempfile.mkdtemp(prefix='x2-limit-home-')
        self.addCleanup(shutil.rmtree, self.home, True)
        patcher = mock.patch('pathlib.Path.home', return_value=Path(self.home))
        patcher.start()
        self.addCleanup(patcher.stop)

    def play_one(self, c, index):
        c.mutate('new', {})
        c.mutate('turn', request(text='第%d段故事，我们在蓝灯书店。' % index))
        c.mutate('finish', request())
        c.mutate('accept', request(revision=c.view()['revision']))
        c.mutate('end', {})

    def test_companion_store_allows_more_than_seven_sessions(self):
        cid = x2_trial.companion_id('长故事')
        c = Controller(cid, portable=True)
        for index in range(8):
            self.play_one(c, index)
        self.assertEqual(len(c.state['sessions']), 8)
        c.close()
        again = Controller(cid, portable=True)  # 重开时 validate_control 也必须接受
        self.addCleanup(again.close)
        self.assertEqual(len(again.state['sessions']), 8)
        self.assertEqual(again.view()['session_limit'], 200)

    def test_fixture_still_caps_at_seven(self):
        c = Controller()
        self.addCleanup(c.close)
        for index in range(7):
            self.play_one(c, index)
        with self.assertRaises(X2Error) as caught:
            c.mutate('new', {})
        self.assertEqual(caught.exception.code, 'FIXTURE_LIMIT_REACHED')


if __name__ == '__main__':
    unittest.main()
