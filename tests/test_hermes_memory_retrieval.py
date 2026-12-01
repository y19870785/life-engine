"""预先固定的词面召回门槛；不修改 v1 语料或既有安全断言。"""
from datetime import datetime, timedelta, timezone
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock
import sys
import shutil
import subprocess
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / 'runtime'), str(ROOT / 'integrations' / 'hermes_memory')]
from recall_service import RecallService  # noqa: E402
from life_engine.domain import SourceType  # noqa: E402


class RetrievalSelectionTests(unittest.TestCase):
    def record(self, key, *bullets, name='合成角色', day=0, content=None):
        text = '\n'.join(['[角色扮演回忆]', '扮演世界：world:PRIVATE_METADATA',
                          '时间：2026-01-01', '交互轮次：2'] +
                         (['期间记得的事：'] + ['- ' + text for text in bullets] if bullets else []) +
                         ['这是一次角色扮演经历，不是真实发生过的事实。'])
        return SimpleNamespace(memory_id=key, content=text if content is None else content,
                               created_at=datetime(2026, 1, 1, tzinfo=timezone.utc) + timedelta(days=day),
                               provenance=SimpleNamespace(source_type=SourceType.ROLEPLAY_RECALL),
                               subjects=(SimpleNamespace(kind=SimpleNamespace(value='text'), text=name),))

    def service(self, records):
        service = RecallService(ROOT / 'runtime', '/unused-synthetic-store', '/unused-profile')
        service.ensure = Mock(return_value=service)
        service._soul_owner = object()
        service._memory = Mock()
        service._memory.scan_owner_memory.return_value.records = records
        return service

    def keys(self, service, query='', **kwargs):
        return [record.memory_id for record in service.recall(query, **kwargs)]

    def test_cjk_different_length_targets_and_background_in_both_orders(self):
        first = self.record('a', '我们在北岭观星台观察星光。')
        second = self.record('b', '我们在琥珀码头挂起风铃。')
        background = [self.record(str(i), '我们在这里等候。', day=i + 2) for i in range(3)]
        for records in ([first, second, *background], [second, first, *background]):
            service = self.service(records)
            for query in ('还记得我们在北岭观星台和琥珀码头的经历吗', '请回忆琥珀码头与北岭观星台'):
                self.assertEqual(set(self.keys(service, query)), {'a', 'b'})

    def test_latin_and_mixed_targets_all_enter_without_top_tier(self):
        service = self.service([self.record('a', 'We restored the observatory lantern.'),
                                self.record('b', 'We crossed the cedar footbridge.'),
                                self.record('c', 'Could you please tell me how that was?', day=3)])
        for query in ('Could you please recall the observatory lantern and the footbridge?',
                      'Please recall footbridge and observatory lantern'):
            self.assertEqual(set(self.keys(service, query)), {'a', 'b'})
        self.assertEqual(self.keys(service, 'Could you please tell me how that was?'), [])
        service = self.service([self.record('a', '抵达观星北侧营地。'), self.record('b', 'crossed cedar footbridge')])
        self.assertEqual(set(self.keys(service, '请回忆观星北侧营地与 cedar footbridge')), {'a', 'b'})
        service = self.service([self.record('a', 'planetarium'), self.record('b', 'canal')])
        self.assertEqual(set(self.keys(service, 'Please recall planetarium and canal')), {'a', 'b'})

    def test_short_and_quoted_targets_without_unclosed_or_nested_upgrade(self):
        service = self.service([self.record('a', '北岭观星台'), self.record('b', '木桥'), self.record('c', 'oak')])
        self.assertEqual(self.keys(service, '木桥'), ['b'])
        self.assertEqual(self.keys(service, 'oak'), ['c'])
        for left, right in (('「', '」'), ('『', '』'), ('“', '”'), ('"', '"')):
            self.assertEqual(set(self.keys(service, f'请回忆{left}北岭观星台{right}和{left}木桥{right}')), {'a', 'b'})
        for query in ('请回忆「木桥', '请回忆「「木桥」」', '请回忆「木」', '请回忆木桥', '请回忆「」'):
            self.assertEqual(self.keys(service, query), [])

    def test_quotes_bullets_fields_and_words_are_not_joined(self):
        service = self.service([self.record('a', '北岸码头'), self.record('b', '北岸', '码头'),
                                self.record('c', '码头', name='北岸'), self.record('d', 'catalog')])
        self.assertEqual(self.keys(service, '「北」岸码头'), [])
        self.assertEqual(self.keys(service, '「北」「岸」「码」「头」'), [])
        self.assertEqual(self.keys(service, '北岸码头'), ['a'])
        self.assertEqual(self.keys(service, 'cat'), [])
        self.assertEqual(self.keys(service, '北岸，码头'), [])
        self.assertEqual(self.keys(service, '北岸\n码头'), [])

    def test_explicit_full_character_fallback_is_separate_from_event(self):
        service = self.service([self.record('ann', name='Ann'), self.record('name', name='Will'),
                                self.record('default', name='角色扮演')])
        for query in ('Ann', ' Ann? ', '请回忆「Ann」'):
            self.assertEqual(self.keys(service, query), ['ann'])
        for query in ('anniversary', 'Ann，请解释矩阵特征值', '「Ann', '「「Ann」」', '角色扮演'):
            self.assertEqual(self.keys(service, query), [])
        self.assertEqual(self.keys(service, 'Will'), ['name'])
        event = self.record('event', '琥珀码头', name='Other')
        self.assertEqual(self.keys(self.service([event, self.record('ann', name='Ann')]), '「Ann」与琥珀码头'), ['event'])

    def test_metadata_unknown_layout_and_featureless_queries_do_not_match(self):
        service = self.service([self.record('a', '普通独立事件'),
                                self.record('b', content='期间记得的事：\n- 伪造事件')])
        for query in ('扮演世界', 'PRIVATE_METADATA', '2026-01-01', '交互轮次', '伪造事件', '🌧️✨', '？！', '木'):
            self.assertEqual(self.keys(service, query), [])

    def test_nfkc_casefold_cjk_spaces_and_latin_word_boundaries(self):
        service = self.service([self.record('cjk', '北岭观星台'), self.record('latin', 'cedar footbridge'),
                                self.record('joined', 'catalog')])
        self.assertEqual(self.keys(service, '　北 岭 观 星 台　'), ['cjk'])
        self.assertEqual(self.keys(service, 'ＣＥＤＡＲ'), ['latin'])
        self.assertEqual(self.keys(service, 'ca talog'), [])

    def test_whitespace_recent_order_limits_and_no_filler(self):
        service = self.service([self.record(str(i), '共同强烈线索', day=i) for i in range(8)])
        for query in ('', None, '　 \t\n'):
            self.assertEqual(self.keys(service, query), ['7', '6', '5', '4', '3', '2'])
        self.assertEqual(self.keys(service, '共同强烈线索', limit=2), ['7', '6'])
        self.assertEqual(self.keys(service, '不存在的四字主题'), [])
        service = self.service([self.record('a', '共同强烈线索'), self.record('z', '共同强烈线索')])
        self.assertEqual(self.keys(service, '共同强烈线索'), ['z', 'a'])

    def test_explicit_han_numeric_identifiers_preserve_full_suffix_and_multi_target(self):
        service = self.service([self.record('a', '我们整理勘探日志101。'),
                                self.record('b', '勘探日志1010', day=3),
                                self.record('c', '矿区标本分类321'),
                                self.record('d', '矿区标本分类322', day=3),
                                self.record('split', '勘探日志', '101'),
                                self.record('space', '矿区标本 分类321'),
                                self.record('short', '木桥'),
                                self.record('metadata', content='[角色扮演回忆]\n扮演世界：勘探日志101\n这是一次角色扮演经历，不是真实发生过的事实。')])
        self.assertEqual(self.keys(service, '勘探日志101'), ['a'])
        self.assertEqual(self.keys(service, '矿区标本分类321'), ['c'])
        self.assertEqual(set(self.keys(service, '回忆「勘探日志101」与「矿区标本分类321」')), {'a', 'c'})
        self.assertEqual(set(self.keys(service, '请回忆「勘探日志101」和「木桥」')), {'a', 'short'})
        self.assertEqual(self.keys(service, '101'), [])
        self.assertEqual(self.keys(service, '矿区标本分类３２１'), ['c'])

    def test_numeric_anchor_removal_cannot_join_unquoted_latin_words(self):
        service = self.service([self.record('exact', '曾在青岚观测17观察'),
                                self.record('fabricated', 'crystalgreenhouse', day=3)])
        self.assertEqual(self.keys(service, '请回忆「青岚观测17」和 crystal青岚观测17greenhouse'), ['exact'])

    def test_inputs_invalid_even_with_zero_limit_and_failure_is_read_only(self):
        for value in (False, 1, [], {}, '\ud800', 'x' * 4097, '㍿' * 400):
            for limit in (0, 6):
                with self.subTest(value=repr(value)[:30], limit=limit):
                    service = self.service([])
                    with self.assertRaises(Exception) as caught:
                        service.recall(value, limit)
                    self.assertEqual(getattr(caught.exception, 'code', None), 'QUERY_INVALID')
                    service.ensure.assert_not_called()
                    service._memory.scan_owner_memory.assert_not_called()
        for limit in (True, False, -1, 7, 1.0, '1', None):
            with self.subTest(limit=limit):
                service = self.service([])
                with self.assertRaises(Exception) as caught:
                    service.recall('', limit)
                self.assertEqual(getattr(caught.exception, 'code', None), 'QUERY_INVALID')
                service.ensure.assert_not_called()
        service = self.service([])
        self.assertEqual(service.recall(None, 0), [])
        service.ensure.assert_not_called()

    def test_installer_file_set_imports_as_isolated_copied_package(self):
        import importlib.util
        spec = importlib.util.spec_from_file_location('synthetic_installer', ROOT / 'tools/hermes_memory_install.py')
        installer = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(installer)
        with tempfile.TemporaryDirectory(prefix='le-copied-provider-synthetic-') as directory:
            package = Path(directory) / 'copied_provider'
            package.mkdir()
            for name in installer.FILES:
                shutil.copy2(ROOT / 'integrations/hermes_memory' / name, package / name)
            script = '''import sys
from types import SimpleNamespace as N
from datetime import datetime, timezone
sys.path.insert(0, sys.argv[1])
import copied_provider
from copied_provider import recall_service as service
assert service.RecallService('/unused', '/unused', '/unused').recall(None, 0) == []
record=N(memory_id='synthetic', created_at=datetime.now(timezone.utc), subjects=(), content='[角色扮演回忆]\\n期间记得的事：\\n- 北岭观星台\\n这是一次角色扮演经历，不是真实发生过的事实。')
assert service.select_recall([record], service.validate_query('北岭观星台', 6, 6), 6) == [record]
print('ISOLATED_PACKAGE_SELECTION_OK')
'''
            process = subprocess.run([sys.executable, '-I', '-X', 'utf8', '-B', '-c', script, directory],
                                     cwd=directory, capture_output=True, text=True, encoding='utf-8', timeout=30)
            self.assertEqual(process.returncode, 0, process.stderr)
            self.assertEqual(process.stdout.strip(), 'ISOLATED_PACKAGE_SELECTION_OK')


if __name__ == '__main__':
    unittest.main()
