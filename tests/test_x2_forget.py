"""撤回可见性：被撤回的回忆不再被召回，但数据保留、可再查询审计。"""
from pathlib import Path
import sys
import unittest

sys.path[:0] = [str(Path(__file__).resolve().parents[1] / 'tools'),
                str(Path(__file__).resolve().parents[1] / 'runtime')]
from x2_runtime import Controller, X2Error
from test_x2_runtime import request


class ForgetTests(unittest.TestCase):
    def accepted(self):
        c = Controller()
        self.addCleanup(c.close)
        c.mutate('new', {})
        c.mutate('turn', request(text='我们在蓝灯书店找到地图。'))
        c.mutate('finish', request())
        c.mutate('accept', request(revision=c.view()['revision']))
        c.mutate('end', {})
        return c

    def test_forget_removes_from_recall_but_keeps_view_working(self):
        c = self.accepted()
        recalls = c.view('蓝灯书店')['recalls']
        self.assertEqual(len(recalls), 1)
        after = c.forget(recalls[0]['id'])
        self.assertEqual(after['recalls'], [])
        self.assertEqual(after['retrieval'], 'NONE')
        self.assertEqual(after['diagnostic'], 'NO_ACCEPTED_RECALL')
        self.assertEqual(c.view('蓝灯书店')['recalls'], [])

    def test_forget_is_idempotent_for_the_same_memory(self):
        c = self.accepted()
        target = c.view('蓝灯书店')['recalls'][0]['id']
        c.forget(target)
        c.forget(target)  # 重复撤回不应报错也不应复活
        self.assertEqual(c.view('蓝灯书店')['recalls'], [])

    def test_cannot_forget_a_non_recall(self):
        c = Controller()
        self.addCleanup(c.close)
        c.mutate('new', {})
        c.mutate('turn', request(text='这是普通一轮。'))
        turn_id = c.current()['turns'][0]['user']
        with self.assertRaises(X2Error) as caught:
            c.forget(turn_id)
        self.assertEqual(caught.exception.code, 'NOT_A_RECALL')

    def test_invalid_id_is_rejected(self):
        c = self.accepted()
        for value in ('', 'not-an-id', '0' * 8):
            with self.subTest(value=value), self.assertRaises(X2Error) as caught:
                c.forget(value)
            self.assertIn(caught.exception.code, ('MEMORY_ID_INVALID', 'NOT_A_RECALL'))


    def test_http_forget_route(self):
        import threading
        from test_x2_web import Client
        from x2_web import make_server
        c = Controller()
        self.addCleanup(c.close)
        server = make_server(c)
        thread = threading.Thread(target=server.serve_forever, kwargs={'poll_interval': .05})
        thread.start()
        self.addCleanup(thread.join, 5)
        self.addCleanup(server.server_close)
        self.addCleanup(server.shutdown)
        client = Client(server.launch_url)
        state = client.bootstrap()
        client.send('POST', '/api/new', {})
        client.send('POST', '/api/turn', {'request': 'a' * 32, 'text': '我们在蓝灯书店找到地图。'})
        _, state, _ = client.send('POST', '/api/finish', {'request': 'b' * 32})
        _, state, _ = client.send('POST', '/api/accept', {'request': 'c' * 32, 'revision': state['revision']})
        _, found, _ = client.send('POST', '/api/query', {'query': '蓝灯书店'})
        self.assertEqual(len(found['recalls']), 1)
        status, after, _ = client.send('POST', '/api/forget', {'id': found['recalls'][0]['id']})
        self.assertEqual(status, 200, after)
        self.assertEqual(after['recalls'], [])
        status, bad, _ = client.send('POST', '/api/forget', {'id': 'not-an-id'})
        self.assertEqual(status, 409)
        self.assertEqual(bad['code'], 'MEMORY_ID_INVALID')


if __name__ == '__main__':
    unittest.main()
