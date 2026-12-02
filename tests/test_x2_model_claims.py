"""角色自己说过的话：只有用户逐条确认过的原句才能进入回忆。"""
from pathlib import Path
import sys
import unittest

sys.path[:0] = [str(Path(__file__).resolve().parents[1] / 'tools'),
                str(Path(__file__).resolve().parents[1] / 'runtime')]
from x2_runtime import Controller, X2Error
from x2_selection import memory_candidates
from x2_web import make_server
from test_x2_runtime import request
from test_x2_web import Client
import threading

REPLY = '我答应你，明天陪你去灯塔。风大的话我们就早点回来。'
FIRST = '我答应你，明天陪你去灯塔。'


class FakeModel:
    def __init__(self, reply=REPLY):
        self.reply_text = reply

    def reply(self, messages):
        return self.reply_text


class ConfirmedClaimTests(unittest.TestCase):
    def controller(self):
        c = Controller(model=FakeModel())
        self.addCleanup(c.close)
        return c

    def session(self, c):
        c.mutate('new', {})
        c.mutate('turn', request(text='明天陪我去灯塔好吗'))
        return c

    def recall(self, c):
        c.mutate('accept', request(revision=c.view()['revision']))
        return c.view('')['recalls'][0]

    def test_without_claims_recall_has_no_second_section(self):
        c = self.session(self.controller())
        c.mutate('finish', request())
        record = self.recall(c)
        self.assertNotIn('她说过、你确认过的', record['content'])
        self.assertEqual(record['reality'], 'fictional_shared_experience')

    def test_confirmed_sentence_enters_second_section(self):
        c = self.session(self.controller())
        c.mutate('finish', {'request': 'f' * 32, 'claims': [FIRST]})
        record = self.recall(c)
        self.assertIn('她说过、你确认过的（同为虚构）：', record['content'])
        self.assertIn(FIRST, record['content'])
        self.assertEqual(record['reality'], 'fictional_shared_experience')
        self.assertEqual(record['source'], 'roleplay_recall')

    def test_candidate_is_not_recalled_before_accept(self):
        c = self.session(self.controller())
        c.mutate('finish', {'request': 'f' * 32, 'claims': [FIRST]})
        self.assertEqual(c.view('')['recalls'], [])
        self.assertEqual(c.view()['candidate']['canon'], 'candidate')

    def test_text_not_verbatim_in_model_turn_is_rejected(self):
        c = self.session(self.controller())
        with self.assertRaises(X2Error) as caught:
            c.mutate('finish', {'request': 'f' * 32, 'claims': ['我答应明天带你去坐船。']})
        self.assertEqual(caught.exception.code, 'CLAIM_NOT_FROM_TURN')
        self.assertIsNone(c.state['pending'])

    def test_more_than_two_claims_rejected(self):
        c = self.session(self.controller())
        with self.assertRaises(X2Error) as caught:
            c.mutate('finish', {'request': 'f' * 32, 'claims': [FIRST, FIRST, FIRST]})
        self.assertEqual(caught.exception.code, 'CLAIM_INVALID')

    def test_overlong_claim_rejected(self):
        c = self.session(self.controller())
        with self.assertRaises(X2Error) as caught:
            c.mutate('finish', {'request': 'f' * 32, 'claims': ['长' * 100]})
        self.assertEqual(caught.exception.code, 'CLAIM_INVALID')

    def test_view_suggests_sentences_from_last_reply(self):
        c = self.session(self.controller())
        self.assertEqual(c.view()['suggested_claims'][0], FIRST)
        self.assertTrue(all(len(item.encode('utf-8')) for item in c.view()['suggested_claims']))


class ClaimHttpTests(unittest.TestCase):
    def test_http_finish_and_accept_with_selected_claim(self):
        controller = Controller(model=FakeModel())
        server = make_server(controller)
        thread = threading.Thread(target=server.serve_forever, kwargs={'poll_interval': .05})
        thread.start()
        self.addCleanup(thread.join, 5)
        self.addCleanup(server.server_close)
        self.addCleanup(server.shutdown)
        self.addCleanup(controller.close)
        client = Client(server.launch_url)
        client.bootstrap()
        client.send('POST', '/api/new', {})
        _, state, _ = client.send('POST', '/api/turn', {'request': 'a' * 32, 'text': '明天陪我去灯塔好吗'})
        claims = state['suggested_claims'][:1]
        self.assertTrue(claims)
        code, state, _ = client.send('POST', '/api/finish', {'request': 'b' * 32, 'claims': claims})
        self.assertEqual(code, 200, state)
        code, state, _ = client.send('POST', '/api/accept', {'request': 'c' * 32, 'revision': state['revision']})
        self.assertEqual(code, 200, state)
        _, found, _ = client.send('POST', '/api/query', {'query': ''})
        self.assertIn('她说过、你确认过的', found['recalls'][0]['content'])
        self.assertIn(claims[0], found['recalls'][0]['content'])


class CandidateFilterTests(unittest.TestCase):
    def test_only_complete_statements_are_offered(self):
        reply = ('（听到灯塔两个字，她的手收紧了些）……灯塔。'
                 '（她低下头）我小时候，家里人说灯塔是给迷路的人照路的。'
                 '后来我就一直觉得，那地方挺干净的。'
                 '（她抬眼看你）你想去做什么？')
        picked = memory_candidates(reply)
        self.assertIn('（听到灯塔两个字，她的手收紧了些）……灯塔。', picked)
        self.assertIn('（她低下头）我小时候，家里人说灯塔是给迷路的人照路的。', picked)
        self.assertIn('后来我就一直觉得，那地方挺干净的。', picked)
        self.assertNotIn('你想去做什么？', picked)
        for item in picked:
            self.assertTrue(item.endswith(('。', '！', '!')), item)

    def test_action_only_fragment_is_not_a_candidate(self):
        self.assertEqual(memory_candidates('（她顿了顿，抬眼看你）'), [])


if __name__ == '__main__':
    unittest.main()
