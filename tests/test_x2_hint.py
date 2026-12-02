"""下一步提示：每个阶段都明确告诉用户"不点会怎样"。"""
from pathlib import Path
import sys
import unittest

sys.path[:0] = [str(Path(__file__).resolve().parents[1] / 'tools'),
                str(Path(__file__).resolve().parents[1] / 'runtime')]
from x2_runtime import Controller
from test_x2_runtime import request


class HintTests(unittest.TestCase):
    def controller(self, identifier=None):
        c = Controller(identifier)
        self.addCleanup(c.close)
        return c

    def steps(self, c):
        view = c.view()
        return view['next_step'], view['hint']

    def test_each_phase_has_an_actionable_hint(self):
        c = self.controller()
        self.assertEqual(self.steps(c)[0], 'START')
        c.mutate('new', {})
        self.assertEqual(self.steps(c)[0], 'NEEDS_TURN')
        c.mutate('turn', request(text='我们在蓝灯书店找到地图。'))
        step, hint = self.steps(c)
        self.assertEqual(step, 'NEEDS_FINISH')
        self.assertIn('不会被记住', hint)
        c.mutate('finish', request())
        step, hint = self.steps(c)
        self.assertEqual(step, 'NEEDS_ACCEPT')
        self.assertIn('明确接受', hint)
        c.mutate('accept', request(revision=c.view()['revision']))
        self.assertEqual(self.steps(c)[0], 'READY_TO_END')
        c.mutate('end', {})
        self.assertEqual(self.steps(c)[0], 'READY_TO_NEW')

    def test_interrupted_session_tells_user_how_to_rescue_it(self):
        c = self.controller()
        c.mutate('new', {})
        c.mutate('turn', request(text='我们在蓝灯书店找到地图。'))
        identifier = c.identifier
        c.close()  # 模拟直接关掉，没有收尾
        again = self.controller(identifier)
        self.assertEqual(again.view()['phase'], 'interrupted')
        step, hint = self.steps(again)
        self.assertEqual(step, 'NEEDS_FINISH')
        self.assertIn('没有收尾', hint)

        # A9 的另一半：有完整轮次时，按提示收尾应真的能收，而不是只给一句提示。
        again.mutate('finish', request())
        self.assertEqual(again.view()['phase'], 'candidate')
        again.mutate('accept', request(revision=again.view()['revision']))
        self.assertEqual(again.view()['phase'], 'accepted')
        self.assertEqual(len(again.view('蓝灯书店')['recalls']), 1)

    def test_view_exposes_storage_and_character(self):
        c = self.controller()
        view = c.view()
        self.assertEqual(view['storage'], 'FIXTURE')
        self.assertFalse(view['resumed'])
        self.assertTrue(view['character_name'])
        self.assertTrue(view['hint'])


if __name__ == '__main__':
    unittest.main()
