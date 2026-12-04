"""书瑶状态注入：纯逻辑、只读、失败不打断。"""
from pathlib import Path
import json
import shutil
import sys
import tempfile
import unittest

sys.path[:0] = [str(Path(__file__).resolve().parents[1] / 'integrations' / 'hermes_shuyao_self')]
import injection


class InjectionTests(unittest.TestCase):
    def setUp(self):
        self.root = Path(tempfile.mkdtemp(prefix='shuyao-inject-'))
        self.addCleanup(shutil.rmtree, self.root, True)
        (self.root / 'persona').mkdir()
        (self.root / 'persona' / 'shuyao-soul.md').write_text('我是林书瑶，三姐。', encoding='utf-8')
        (self.root / 'persona' / 'shuyao-chat.md').write_text('我说话短。', encoding='utf-8')
        (self.root / 'self' / 'shuyao').mkdir(parents=True)
        state = dict(
            card=dict(address='主人', recent=['下周三有面试'], open_loops=[], rules=[]),
            rulebook=dict(rules=[
                dict(id=1, when='我抱怨时', text='先听一会儿', source='user', status='active'),
                dict(id=2, when='', text='旧规则', source='card', status='expired')]),
            notebook=dict(topic='记你的习惯', entries=['他累的时候话会变少'],
                          open_question='他说随便时是什么意思？'))
        (self.root / 'self' / 'shuyao' / 'self.json').write_text(
            json.dumps(state, ensure_ascii=False), encoding='utf-8')

    def test_block_contains_state_and_skips_expired(self):
        block = injection.build_block(self.root)
        self.assertIn('我说话短', block)
        self.assertIn('称呼：主人', block)
        self.assertIn('先听一会儿', block)
        self.assertNotIn('旧规则', block)
        self.assertIn('他累的时候话会变少', block)
        self.assertIn('还没想通', block)

    def test_missing_state_returns_none(self):
        empty = self.root / 'empty'
        empty.mkdir()
        self.assertIsNone(injection.build_block(empty))

    def test_corrupt_state_returns_none(self):
        (self.root / 'self' / 'shuyao' / 'self.json').write_text('{not json', encoding='utf-8')
        self.assertIsNone(injection.build_block(self.root))

    def test_oversized_block_returns_none(self):
        state = json.loads((self.root / 'self' / 'shuyao' / 'self.json').read_text(encoding='utf-8'))
        state['notebook']['entries'] = ['很长的观察' * 5000]
        (self.root / 'self' / 'shuyao' / 'self.json').write_text(
            json.dumps(state, ensure_ascii=False), encoding='utf-8')
        self.assertIsNone(injection.build_block(self.root))

    def test_inject_after_first_system_and_idempotent(self):
        request = dict(messages=[
            {'role': 'system', 'content': 'SOUL'},
            {'role': 'user', 'content': '在吗'}])
        block = '【状态】\n称呼：主人'
        result = injection.inject(request, block)
        self.assertEqual(len(result['messages']), 3)
        self.assertEqual(result['messages'][1]['role'], 'system')
        self.assertIn(injection.MARKER, result['messages'][1]['content'])
        again = injection.inject(result, block)
        self.assertEqual(len(again['messages']), 3)

    def test_inject_without_messages_is_unchanged(self):
        request = {'model': 'x'}
        self.assertEqual(injection.inject(request, 'block'), request)


if __name__ == '__main__':
    unittest.main()
