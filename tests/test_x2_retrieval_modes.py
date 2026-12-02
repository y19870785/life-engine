"""检索模式：词面命中、换说法的兜底、以及两者都没有时的空结果。"""
from pathlib import Path
import sys
import unittest

sys.path[:0] = [str(Path(__file__).resolve().parents[1] / 'tools'),
                str(Path(__file__).resolve().parents[1] / 'runtime')]
from x2_runtime import Controller
from test_x2_model_turn import FakeModel
from test_x2_runtime import request

PROBE = '你还记得咱们上次那回事吗'
TOPIC = '购买咖啡'


class RetrievalModeTests(unittest.TestCase):
    def accepted(self, model=None):
        c = Controller(model=model)
        self.addCleanup(c.close)
        c.mutate('new', {})
        c.mutate('turn', request(text='我们在蓝灯书店找到地图，约定明天去灯塔。'))
        c.mutate('finish', request())
        c.mutate('accept', request(revision=c.view()['revision']))
        c.mutate('end', {})
        return c

    def test_lexical_hit(self):
        c = self.accepted()
        selected, mode, _ = c._recall_selection('蓝灯书店')
        self.assertEqual(mode, 'LEXICAL')
        self.assertEqual(len(selected), 1)

    def test_paraphrase_with_probe_falls_back(self):
        c = self.accepted()
        selected, mode, _ = c._recall_selection(PROBE)
        self.assertEqual(mode, 'FALLBACK')
        self.assertEqual(len(selected), 1)

    def test_paraphrase_without_probe_stays_empty(self):
        c = self.accepted()
        selected, mode, _ = c._recall_selection(TOPIC)
        self.assertEqual(mode, 'NONE')
        self.assertEqual(selected, [])

    def test_empty_query_returns_recent(self):
        c = self.accepted()
        selected, mode, _ = c._recall_selection('')
        self.assertEqual(mode, 'RECENT')
        self.assertEqual(len(selected), 1)

    def test_view_exposes_retrieval_and_diagnostic(self):
        c = self.accepted()
        falling = c.view(PROBE)
        self.assertEqual(falling['retrieval'], 'FALLBACK')
        self.assertEqual(falling['diagnostic'], 'RECENT_FALLBACK')
        self.assertEqual(len(falling['recalls']), 1)
        empty = c.view(TOPIC)
        self.assertEqual(empty['retrieval'], 'NONE')
        self.assertEqual(empty['diagnostic'], 'NO_LEXICAL_MATCH')

    def test_fallback_is_labelled_in_the_prompt(self):
        model = FakeModel()
        c = self.accepted(model=model)
        c.mutate('new', {})
        c.mutate('turn', request(text=PROBE))
        system = model.messages[-1][0]['content']
        self.assertIn('未必与这句话相关', system)
        self.assertIn('蓝灯书店', system)

    def test_lexical_hit_is_not_labelled_as_guess(self):
        model = FakeModel()
        c = self.accepted(model=model)
        c.mutate('new', {})
        c.mutate('turn', request(text='还记得蓝灯书店吗'))
        system = model.messages[-1][0]['content']
        self.assertNotIn('未必与这句话相关', system)
        self.assertIn('蓝灯书店', system)


if __name__ == '__main__':
    unittest.main()
