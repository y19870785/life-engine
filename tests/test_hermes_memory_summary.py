"""摘要仅选有界原文摘录；覆盖、来源锚点与幂等升级均用合成数据验证。"""
from datetime import datetime, timedelta, timezone
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch
import builtins
import json
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / 'runtime'), str(ROOT / 'integrations' / 'hermes_memory')]
import recall_service as service_module  # noqa: E402
from life_engine.domain import SourceType  # noqa: E402
from life_engine.memory_repository import MemoryFailure as MC, MemoryRuntimeError  # noqa: E402


class HighlightSelectionTests(unittest.TestCase):
    def records(self, count):
        return [SimpleNamespace(content=f'原文摘录{index:03d}',
                                provenance=SimpleNamespace(source_type=SourceType.USER_REPORT if index % 2 == 0 else SourceType.MODEL),
                                created_at=datetime(2026, 1, 1, tzinfo=timezone.utc) + timedelta(seconds=index))
                for index in range(count)]

    def select(self, records):
        return service_module._select_highlights(records)

    def test_midrange_first_and_latest_source_anchors_with_exact_ties(self):
        for count, positions in ((20, [0, 4, 9, 13, 18, 19]), (50, [0, 12, 24, 36, 48, 49])):
            with self.subTest(count=count):
                records = self.records(count)
                self.assertEqual(self.select(records), tuple(records[i].content for i in positions))

    def test_seven_same_side_turns_do_not_remove_other_latest_source(self):
        for major, minor in ((SourceType.MODEL, SourceType.USER_REPORT), (SourceType.USER_REPORT, SourceType.MODEL)):
            records = self.records(12)
            for record in records:
                record.provenance.source_type = major
            records[4].provenance.source_type = minor
            selected = self.select(records)
            self.assertIn(records[0].content, selected)
            self.assertIn(records[4].content, selected)
            self.assertIn(records[-1].content, selected)

    def test_empty_single_six_boundaries_and_other_source(self):
        for count in (0, 1, 2, 5, 6, 7):
            for source in (SourceType.USER_REPORT, SourceType.MODEL, SourceType.OBSERVATION):
                records = self.records(count)
                for record in records:
                    record.provenance.source_type = source
                selected = self.select(records)
                self.assertEqual(len(selected), min(count, 6))
                if count <= 6:
                    self.assertEqual(selected, tuple(record.content for record in records))

    def test_anchor_occurrences_are_not_replaced_by_first_occurrence(self):
        records = self.records(6)
        for record, text, source in zip(records, ['A', 'B', 'C', 'D', 'B', 'C'],
                                       [SourceType.MODEL, SourceType.USER_REPORT, SourceType.MODEL,
                                        SourceType.OBSERVATION, SourceType.USER_REPORT, SourceType.MODEL]):
            record.content, record.provenance.source_type = text, source
        self.assertEqual(self.select(records), ('A', 'D', 'B', 'C'))
        records[5].content = 'A'
        self.assertEqual(self.select(records), ('A', 'C', 'D', 'B'))

    def test_same_text_on_both_sides_uses_user_anchor_occurrence_once(self):
        records = self.records(6)
        for record, text in zip(records, ['A', 'B', 'C', 'D', 'X', 'X']):
            record.content = text
        self.assertEqual(self.select(records), ('A', 'B', 'C', 'D', 'X'))

    def test_exact_final_excerpt_dedup_empty_whitespace_and_prefix_collision(self):
        records = self.records(8)
        texts = ['   ', '相同  摘录', '单独片段', '相同\n摘录', '🌧' * 100 + '末尾甲',
                 '🌧' * 100 + '末尾乙', '', '相同 摘录']
        for record, text in zip(records, texts):
            record.content = text
        selected = self.select(records)
        expected = {service_module._excerpt(text) for text in texts} - {''}
        self.assertEqual(set(selected), expected)
        self.assertEqual(len(selected), len(set(selected)))
        self.assertTrue(all(len(text.encode('utf-8')) <= service_module.MAX_HIGHLIGHT_BYTES for text in selected))
        self.assertNotIn('末尾', ''.join(selected))

    def test_timestamp_changes_do_not_change_selection_and_claims_are_not_rewritten(self):
        records = self.records(20)
        before = self.select(records)
        for index, record in enumerate(records):
            record.created_at = datetime(2026, 1, 1, tzinfo=timezone.utc) - timedelta(days=index * 100)
        self.assertEqual(self.select(records), before)
        texts = ['We did not repair the vessel.', '如果完成检查再出发。', '他说“我已经处理”，我尚未确认。',
                 'a\u0301' * 100, '汉字🌧️' * 80]
        records = self.records(len(texts))
        for record, text in zip(records, texts):
            record.content = text
        self.assertEqual(self.select(records), tuple(service_module._excerpt(text) for text in texts))

    def test_long_input_excerpt_once_single_input_pass_and_bounded_distances(self):
        records = self.records(10000)
        visits = []
        class Once:
            def __iter__(self):
                visits.append(True)
                yield from records
        with (patch.object(service_module, '_excerpt', wraps=service_module._excerpt) as excerpt,
              patch.object(service_module, 'abs', wraps=builtins.abs, create=True) as distance,
              patch.object(service_module, 'max', wraps=builtins.max, create=True) as maximum):
            selected = self.select(Once())
        self.assertEqual(excerpt.call_count, 10000)
        self.assertEqual(visits, [True])
        self.assertLessEqual(distance.call_count, 6 * 10000)
        self.assertLessEqual(maximum.call_count, 6)
        self.assertEqual(len(selected), 6)


class SummaryFlushTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory(prefix='le-summary-synthetic-')
        self.addCleanup(directory.cleanup)
        self.base = Path(directory.name)
        self.service = service_module.RecallService(ROOT / 'runtime', self.base / 'store', self.base / 'profile', '合成角色')
        self.service.ensure()

    def batch(self, count=20):
        for index in range(count):
            self.service.remember_turn('user' if index % 2 == 0 else 'assistant', f'批次原文{index:03d}')

    def snapshot(self):
        result = self.service._memory.scan_owner_memory(self.service._soul_owner, history=True)
        with self.service._memory.repository.transaction() as tx:
            operations = tuple(tuple(row) for row in tx.db.execute('SELECT * FROM memory_operations ORDER BY sequence'))
        path = self.service.root / 'flush.json'
        return (result.records, self.service._memory.collection_revision(self.service._soul_owner), operations,
                path.read_bytes() if path.exists() else None)

    def fail_cursor(self, target, *args, **kwargs):
        if target == self.service.root / 'flush.json':
            raise OSError('SYNTHETIC_CURSOR_WRITE_FAILURE')
        return self.original_write(target, *args, **kwargs)

    def test_flush_keeps_entire_batch_metadata_and_coverage(self):
        self.batch()
        records = self.service._memory.scan_owner_memory(self.service._rp_owner, append_only=True).records
        self.service.flush_recall()
        recall = self.service.recall()[0]
        highlights = [line[2:] for line in recall.content.splitlines() if line.startswith('- ')]
        self.assertEqual(highlights, [f'批次原文{i:03d}' for i in [0, 4, 9, 13, 18, 19]])
        self.assertIn('交互轮次：10', recall.content)
        self.assertEqual(recall.provenance.created_at, max(record.created_at for record in records))
        self.assertEqual(json.loads((self.service.root / 'flush.json').read_text())['characters'][self.service.character_key]['flushed'], 20)
        self.assertEqual(recall.provenance.reality_status.value, 'fictional_shared_experience')

    def test_same_strategy_cursor_write_failure_retry_reuses_receipt(self):
        self.batch()
        self.original_write = Path.write_text
        with patch.object(Path, 'write_text', lambda path, *args, **kwargs: self.fail_cursor(path, *args, **kwargs)):
            with self.assertRaises(OSError):
                self.service.flush_recall()
        before = self.snapshot()
        receipt = self.service.flush_recall()
        after = self.snapshot()
        self.assertEqual(after[:3], before[:3])
        self.assertEqual(self.service.recall()[0].memory_id, receipt.memory_id)
        self.assertIsNone(self.service.flush_recall())

    def test_duplicate_excerpts_do_not_shrink_cursor_or_turn_count(self):
        for index in range(20):
            self.service.remember_turn('user' if index % 2 == 0 else 'assistant', '双方输入同文，不推断真实身份')
        self.service.flush_recall()
        recall = self.service.recall()[0]
        highlights = [line[2:] for line in recall.content.splitlines() if line.startswith('- ')]
        self.assertEqual(highlights, ['双方输入同文，不推断真实身份'])
        self.assertIn('交互轮次：10', recall.content)
        cursor = json.loads((self.service.root / 'flush.json').read_text())
        self.assertEqual(cursor['characters'][self.service.character_key]['flushed'], 20)

    def test_upgrade_old_committed_recall_unadvanced_cursor_conflicts_without_writes(self):
        self.batch()
        self.original_write = Path.write_text
        old = lambda records: tuple(service_module._excerpt(record.content) for record in records[-6:])
        with (patch.object(service_module, '_select_highlights', old, create=True),
              patch.object(Path, 'write_text', lambda path, *args, **kwargs: self.fail_cursor(path, *args, **kwargs))):
            with self.assertRaises(OSError):
                self.service.flush_recall()
        before = self.snapshot()
        with self.assertRaises(MemoryRuntimeError) as caught:
            self.service.flush_recall()
        self.assertIs(caught.exception.code, MC.IDEMPOTENCY_CONFLICT)
        self.assertEqual(self.snapshot(), before)


if __name__ == '__main__':
    unittest.main()
