"""模型回合：只有注入的出口能产生回复；失败不留半轮；回忆能进提示。"""
from pathlib import Path
import sys
import unittest

sys.path[:0] = [str(Path(__file__).resolve().parents[1] / 'tools'),
                str(Path(__file__).resolve().parents[1] / 'runtime')]
import x2_model
from x2_runtime import BOUNDARY, Controller, X2Error
from test_x2_runtime import request


class FakeModel:
    def __init__(self, reply='潮水退了半米。', error=None):
        self.reply_text, self.error, self.messages = reply, error, []

    def reply(self, messages):
        self.messages.append(messages)
        if self.error is not None:
            raise self.error
        return self.reply_text


class ModelTurnTests(unittest.TestCase):
    def controller(self, model=None):
        c = Controller(model=model)
        self.addCleanup(c.close)
        return c

    def test_offline_mode_is_unchanged(self):
        c = self.controller()
        c.mutate('new', {})
        c.mutate('turn', request(text='退潮了吗'))
        self.assertEqual(c.view()['mode'], 'OFFLINE_REPLAY / MODEL_NOT_CONNECTED')
        self.assertIn('OFFLINE_REPLAY', c.view()['turns'][-1]['model'])

    def test_meta_rules_are_in_every_real_request(self):
        from x2_runtime import META_RULES
        model = FakeModel()
        c = self.controller(model)
        c.mutate('new', {})
        c.mutate('turn', request(text='你是谁'))
        c.mutate('turn', request(text='再说一句'))
        self.assertEqual(len(model.messages), 2)
        for messages in model.messages:
            system = messages[0]
            self.assertEqual(system['role'], 'system')
            self.assertIn(META_RULES, system['content'])
            self.assertTrue(system['content'].rstrip().endswith(META_RULES))

    def test_model_reply_is_recorded_and_boundary_in_prompt(self):
        model = FakeModel()
        c = self.controller(model)
        self.assertEqual(c.view()['mode'], 'MODEL_CONNECTED')
        c.mutate('new', {})
        c.mutate('turn', request(text='退潮了吗'))
        self.assertEqual(c.view()['turns'][-1]['model'], '潮水退了半米。')
        system = model.messages[0][0]
        self.assertEqual(system['role'], 'system')
        self.assertIn(BOUNDARY.split('。')[0], system['content'])

    def test_model_failure_leaves_no_pending_and_retry_works(self):
        model = FakeModel(error=x2_model.ModelError('MODEL_TRANSPORT_ERROR', 'unknown_outcome'))
        c = self.controller(model)
        c.mutate('new', {})
        with self.assertRaises(X2Error) as caught:
            c.mutate('turn', request(text='退潮了吗'))
        self.assertEqual(caught.exception.code, 'MODEL_FAILED')
        self.assertIsNone(c.state['pending'], '模型失败不得留下待恢复日志')
        self.assertEqual(len(c.current()['turns']), 0, '模型失败不得写入半轮')
        c.model = FakeModel()
        c.mutate('turn', request(text='退潮了吗'))
        self.assertEqual(len(c.current()['turns']), 1)

    def test_accepted_recall_reaches_the_model_prompt(self):
        model = FakeModel()
        c = self.controller(model)
        c.mutate('new', {})
        c.mutate('turn', request(text='我们在蓝灯书店找到地图。'))
        c.mutate('finish', request())
        c.mutate('accept', request(revision=c.view()['revision']))
        c.mutate('end', {})
        c.mutate('new', {})
        c.mutate('turn', request(text='还记得蓝灯书店吗'))
        system = model.messages[-1][0]['content']
        self.assertIn('蓝灯书店', system, '已接受的扮演回忆必须进入模型提示')
        self.assertIn('不是现实经历', system)

    def test_candidate_recall_not_injected_before_accept(self):
        model = FakeModel()
        c = self.controller(model)
        c.mutate('new', {})
        c.mutate('turn', request(text='我们在蓝灯书店找到地图。'))
        c.mutate('finish', request())
        c.mutate('end', {})
        c.mutate('new', {})
        c.mutate('turn', request(text='还记得蓝灯书店吗'))
        self.assertNotIn('蓝灯书店', model.messages[-1][0]['content'],
                         '未接受的候选不能进入模型提示')


if __name__ == '__main__':
    unittest.main()
