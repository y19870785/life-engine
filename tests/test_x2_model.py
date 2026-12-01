"""X2-B 模型出口：配置校验、账本硬预算、响应解析与失败隔离。"""
import json
import os
from pathlib import Path
import sys
import tempfile
import unittest

sys.path[:0] = [str(Path(__file__).resolve().parents[1] / 'tools'),
                str(Path(__file__).resolve().parents[1] / 'runtime')]
import x2_model
from x2_model import Ledger, ModelClient, ModelConfig, ModelError


def values(**overrides):
    base = {
        'authorization_id': 'X2-B-TEST',
        'endpoint': 'https://api.example.com/v1/chat/completions',
        'model': 'test-model',
        'credential_ref': 'env:X2_MODEL_API_KEY',
        'max_requests_total': 3,
        'max_input_tokens_total': 100000,
        'max_output_tokens_total': 3000,
        'max_output_tokens_per_request': 100,
        'max_body_bytes': 16384,
        'timeout_seconds': 10,
        'temperature': 0.7,
    }
    base.update(overrides)
    return base


class FakeResponse:
    def __init__(self, status, body):
        self.status = status
        self._body = body

    def read(self, amount=-1):
        return self._body[:amount] if amount >= 0 else self._body

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        return False


class FakeOpener:
    def __init__(self, *responses):
        self.responses = list(responses)
        self.calls = []

    def open(self, request, timeout=None, context=None):
        self.calls.append(request)
        result = self.responses.pop(0)
        if isinstance(result, Exception):
            raise result
        return result


def body(text='潮水退了半米。', prompt=120, completion=32):
    return json.dumps({'choices': [{'message': {'content': text}}],
                       'usage': {'prompt_tokens': prompt, 'completion_tokens': completion}}).encode()


class ConfigTests(unittest.TestCase):
    def test_rejects_insecure_or_polluted_endpoint(self):
        for endpoint in ('http://api.example.com/v1', 'https://user:pw@api.example.com/v1',
                         'https://api.example.com/v1?x=1', 'https://api.example.com/v1#f'):
            with self.subTest(endpoint=endpoint), self.assertRaises(ModelError) as caught:
                ModelConfig(values(endpoint=endpoint))
            self.assertEqual(caught.exception.code, 'MODEL_CONFIG_INVALID')

    def test_rejects_unknown_field_and_missing_field(self):
        with self.assertRaises(ModelError):
            ModelConfig(values(extra=1))
        incomplete = values()
        incomplete.pop('model')
        with self.assertRaises(ModelError):
            ModelConfig(incomplete)

    def test_rejects_limits_above_hard_caps(self):
        with self.assertRaises(ModelError):
            ModelConfig(values(max_requests_total=x2_model.HARD_REQUESTS_TOTAL + 1))
        with self.assertRaises(ModelError):
            ModelConfig(values(max_output_tokens_per_request=x2_model.HARD_OUTPUT_TOKENS_PER_REQUEST + 1))

    def test_rejects_credential_ref_not_env(self):
        with self.assertRaises(ModelError):
            ModelConfig(values(credential_ref='file:/etc/key'))

    def test_credential_from_environment_only(self):
        config = ModelConfig(values())
        self.assertEqual(config.credential({'X2_MODEL_API_KEY': 'k'}), 'k')
        with self.assertRaises(ModelError) as caught:
            config.credential({})
        self.assertEqual(caught.exception.code, 'MODEL_CREDENTIAL_MISSING')

    def test_load_missing_file(self):
        with self.assertRaises(ModelError) as caught:
            ModelConfig.load(Path(tempfile.gettempdir()) / 'no-such-x2-config.json')
        self.assertEqual(caught.exception.code, 'MODEL_CONFIG_MISSING')


class LedgerTests(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.TemporaryDirectory(prefix='x2-ledger-')
        self.addCleanup(self.dir.cleanup)
        self.path = Path(self.dir.name) / 'ledger.json'
        self.config = ModelConfig(values())

    def test_requests_hard_limit(self):
        ledger = Ledger(self.path, self.config)
        for _ in range(3):
            ledger.reserve(10)
        with self.assertRaises(ModelError) as caught:
            ledger.reserve(10)
        self.assertEqual(caught.exception.code, 'MODEL_BUDGET_EXHAUSTED')

    def test_output_budget_counts_worst_case(self):
        ledger = Ledger(self.path, self.config)
        ledger.reserve(10)
        with self.assertRaises(ModelError):
            for _ in range(40):
                ledger.reserve(10)

    def test_digest_mismatch_refuses_to_continue(self):
        ledger = Ledger(self.path, self.config)
        ledger.reserve(10)
        other = ModelConfig(values(max_requests_total=2))
        with self.assertRaises(ModelError) as caught:
            Ledger(self.path, other)
        self.assertEqual(caught.exception.code, 'MODEL_LEDGER_MISMATCH')

    def test_corrupt_ledger_stops(self):
        self.path.write_text('{not json', encoding='utf-8')
        with self.assertRaises(ModelError) as caught:
            Ledger(self.path, self.config)
        self.assertEqual(caught.exception.code, 'MODEL_LEDGER_CORRUPT')

    def test_settle_returns_unused_reservation(self):
        ledger = Ledger(self.path, self.config)
        ledger._worst_input = 1000
        ledger.reserve(1000)
        ledger.settle(120, 32)
        self.assertEqual(ledger.input_tokens, 120)
        self.assertEqual(ledger.output_tokens, 32)
        self.assertEqual(ledger.requests, 1)


class ClientTests(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.TemporaryDirectory(prefix='x2-client-')
        self.addCleanup(self.dir.cleanup)
        self.path = Path(self.dir.name) / 'ledger.json'
        self.config = ModelConfig(values())

    def client(self, opener):
        return ModelClient(self.config, Ledger(self.path, self.config),
                           environ={'X2_MODEL_API_KEY': 'k'}, opener=opener)

    def test_success_returns_text_and_settles_usage(self):
        opener = FakeOpener(FakeResponse(200, body()))
        text = self.client(opener).reply([{'role': 'user', 'content': '退潮了吗'}])
        self.assertEqual(text, '潮水退了半米。')
        sent = opener.calls[0]
        payload = json.loads(sent.data.decode('utf-8'))
        self.assertEqual(payload['model'], 'test-model')
        self.assertFalse(payload['stream'])
        self.assertEqual(payload['max_tokens'], 100)
        self.assertEqual(sent.get_header('Authorization'), 'Bearer k')

    def test_http_error_is_reported(self):
        opener = FakeOpener(FakeResponse(500, b'{}'))
        with self.assertRaises(ModelError) as caught:
            self.client(opener).reply([{'role': 'user', 'content': 'x'}])
        self.assertEqual(caught.exception.code, 'MODEL_HTTP_ERROR')

    def test_invalid_json_and_empty_content(self):
        for payload in (b'{oops', json.dumps({'choices': []}).encode(),
                        json.dumps({'choices': [{'message': {'content': '   '}}]}).encode()):
            with self.subTest(payload=payload), self.assertRaises(ModelError):
                self.client(FakeOpener(FakeResponse(200, payload))).reply([{'role': 'user', 'content': 'x'}])

    def test_redirect_is_denied(self):
        opener = FakeOpener(ModelError('MODEL_REDIRECT_DENIED'))
        with self.assertRaises(ModelError) as caught:
            self.client(opener).reply([{'role': 'user', 'content': 'x'}])
        self.assertEqual(caught.exception.code, 'MODEL_REDIRECT_DENIED')

    def test_body_limit_enforced_before_sending(self):
        config = ModelConfig(values(max_body_bytes=200))
        client = ModelClient(config, Ledger(self.path, config),
                             environ={'X2_MODEL_API_KEY': 'k'}, opener=FakeOpener())
        with self.assertRaises(ModelError) as caught:
            client.reply([{'role': 'user', 'content': 'x' * 400}])
        self.assertEqual(caught.exception.code, 'MODEL_BODY_TOO_LARGE')

    def test_usage_missing_keeps_worst_case(self):
        raw = json.dumps({'choices': [{'message': {'content': 'ok'}}]}).encode()
        client = self.client(FakeOpener(FakeResponse(200, raw)))
        client.reply([{'role': 'user', 'content': 'x'}])
        self.assertEqual(client.ledger.requests, 1)
        self.assertGreater(client.ledger.output_tokens, 0)

    def test_network_window_is_closed_outside_requests(self):
        self.assertFalse(x2_model.network_allowed())
        client = self.client(FakeOpener(FakeResponse(200, body())))
        client.reply([{'role': 'user', 'content': 'x'}])
        self.assertFalse(x2_model.network_allowed())


class MessageTests(unittest.TestCase):
    def test_boundary_and_recall_are_in_system_prompt(self):
        messages = x2_model.build_messages('角色', '这是扮演', '- 一起看过灯塔', [], '还记得吗')
        self.assertEqual(messages[0]['role'], 'system')
        self.assertIn('这是扮演', messages[0]['content'])
        self.assertIn('一起看过灯塔', messages[0]['content'])
        self.assertEqual(messages[-1], {'role': 'user', 'content': '还记得吗'})

    def test_no_recall_leaves_no_placeholder(self):
        messages = x2_model.build_messages('角色', '这是扮演', '', [], '你好')
        self.assertNotIn('可用回忆', messages[0]['content'])


if __name__ == '__main__':
    unittest.main()
