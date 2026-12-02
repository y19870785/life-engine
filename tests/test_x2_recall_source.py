"""回忆只收用户说过的内容：模型的临场细节不得变成"记得的事"。"""
from pathlib import Path
import sys
import unittest

sys.path[:0] = [str(Path(__file__).resolve().parents[1] / 'tools'),
                str(Path(__file__).resolve().parents[1] / 'runtime')]
from x2_runtime import Controller
from test_x2_runtime import request


class FakeModel:
    def __init__(self, reply):
        self.reply_text = reply

    def reply(self, messages):
        return self.reply_text


class RecallSourceTests(unittest.TestCase):
    def controller(self, reply):
        c = Controller(model=FakeModel(reply))
        self.addCleanup(c.close)
        return c

    def accepted_content(self, c):
        c.mutate('finish', request())
        c.mutate('accept', request(revision=c.view()['revision']))
        return c.view('')['recalls'][0]['content']

    def test_model_embellishment_never_enters_memory(self):
        # 模型在回复里补了"纸都发黄""边角卷着"——这些不是用户说过的事，
        # 不能变成"期间记得的事"。
        c = self.controller('（翻到一张纸都发黄的地图，边角还卷着）记得啊，我们那时候……')
        c.mutate('new', {})
        c.mutate('turn', request(text='我们在蓝灯书店找到一张旧地图。'))
        c.mutate('turn', request(text='你记得那张地图的样子吗？'))
        content = self.accepted_content(c)
        self.assertIn('我们在蓝灯书店找到一张旧地图。', content)
        for invented in ('发黄', '边角', '卷着'):
            self.assertNotIn(invented, content, '模型补写的细节不能进入回忆')

    def test_mixed_message_keeps_the_claim_and_drops_the_question(self):
        c = self.controller('（点头）嗯。')
        c.mutate('new', {})
        c.mutate('turn', request(text='我们捡到银铃。你还记得吗？'))
        content = self.accepted_content(c)
        self.assertIn('我们捡到银铃。', content)
        self.assertNotIn('你还记得吗', content)

    def test_question_without_punctuation_is_not_a_fact(self):
        c = self.controller('（摇头）不清楚。')
        c.mutate('new', {})
        c.mutate('turn', request(text='店主是不是叫阿青'))
        content = self.accepted_content(c)
        self.assertNotIn('阿青', content)

    def test_question_words_are_rejected_even_without_punctuation(self):
        c = self.controller('（想了想）不知道。')
        c.mutate('new', {})
        c.mutate('turn', request(text='明天几点出发'))
        content = self.accepted_content(c)
        self.assertNotIn('几点', content)

    def test_statement_without_punctuation_is_kept(self):
        c = self.controller('（记下了）嗯。')
        c.mutate('new', {})
        c.mutate('turn', request(text='我们捡到一枚银铃'))
        content = self.accepted_content(c)
        self.assertIn('银铃', content)

    def test_questions_are_not_recorded_as_events(self):
        c = self.controller('（点头）嗯。')
        c.mutate('new', {})
        c.mutate('turn', request(text='我们在蓝灯书店找到一张旧地图。'))
        c.mutate('turn', request(text='店主叫什么名字？'))
        content = self.accepted_content(c)
        self.assertIn('旧地图', content)
        self.assertNotIn('店主叫什么名字', content)

    def test_session_of_only_questions_still_creates_a_candidate(self):
        c = self.controller('（想了想）不知道。')
        c.mutate('new', {})
        c.mutate('turn', request(text='你还记得吗？'))
        content = self.accepted_content(c)
        self.assertIn('交互轮次：1', content)
        self.assertNotIn('期间记得的事', content)


if __name__ == '__main__':
    unittest.main()
