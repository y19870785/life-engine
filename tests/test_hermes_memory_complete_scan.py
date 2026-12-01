"""Provider 完整扫描：完整轮次、末尾回忆与预算失败无副作用。"""
import contextlib
import io
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'runtime'))
sys.path.insert(0, str(ROOT / 'integrations' / 'hermes_memory'))
sys.path.insert(0, str(ROOT / 'tools'))
from recall_service import RecallService  # noqa: E402
import hermes_memory_flush as cli  # noqa: E402
from life_engine.memory_repository import MemoryFailure as MC, MemoryRuntimeError  # noqa: E402


class CompleteProviderScanTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory(prefix='le-provider-complete-synthetic-')
        self.addCleanup(directory.cleanup)
        self.base = Path(directory.name)
        self.profile = self.base / 'synthetic-profile'
        self.profile.mkdir()
        self.service = RecallService(ROOT / 'runtime', self.base / 'store', self.profile, '合成角色')
        self.service.ensure()

    def test_25_then_26_turns_and_more_than_100_are_all_flushed(self):
        for index in range(25):
            self.service.remember_turn('user', f'合成轮次{index:03d}')
        self.service.flush_recall()
        cursor = self.service.root / 'flush.json'
        self.assertEqual(json.loads(cursor.read_text())['characters'][self.profile.name]['flushed'], 25)
        self.assertIn('交互轮次：25', self.service.recall()[0].content)
        self.service.remember_turn('user', '第26条新经历')
        self.assertIsNotNone(self.service.flush_recall())
        self.assertEqual(json.loads(cursor.read_text())['characters'][self.profile.name]['flushed'], 26)
        for index in range(26, 102):
            self.service.remember_turn('user', f'合成轮次{index:03d}')
        self.assertIsNotNone(self.service.flush_recall())
        self.assertEqual(json.loads(cursor.read_text())['characters'][self.profile.name]['flushed'], 102)
        self.assertIsNone(self.service.flush_recall())
        self.assertEqual(len(self.service.recall()), 3)

    def test_recall_reads_record_after_first_20_and_100_random_ids(self):
        from life_engine import roleplay_recall as recall
        from life_engine.domain import CanonStatus
        from life_engine.memory import IdempotencyIdentity, MemoryKind
        for index in range(102):
            source = recall.RecallSource(self.service._rp_owner.scope, character_name='合成角色',
                                         ended_at=self.service.clock(), highlights=(f'唯一标记{index:03d}',))
            self.service._memory.create_owner_memory(
                self.service._soul_owner,
                self.service._memory.collection_revision(self.service._soul_owner),
                IdempotencyIdentity('complete-recall', str(index)),
                content=recall.digest(source), kind=MemoryKind.SHARED_EXPERIENCE,
                provenance=recall.build_provenance(source, self.service._actor, canon=CanonStatus.ACCEPTED),
                audience=recall.recall_audience(self.service._soul_owner.scope.soul_id))
        all_records = self.service._memory.scan_owner_memory(self.service._soul_owner).records
        target = all_records[-1]
        marker = next(line[2:] for line in target.content.splitlines() if line.startswith('- 唯一标记'))
        self.assertNotIn(target.memory_id, {record.memory_id for record in self.service._memory.query(
            self.service._soul_owner, limit=100).records})
        self.assertEqual(self.service.recall(marker)[0].memory_id, target.memory_id)

    def test_each_budget_failure_preserves_soul_and_cursor_and_cli_reports_error(self):
        self.service.remember_turn('user', '第一批合成经历')
        self.service.flush_recall()
        self.service.remember_turn('user', '第二批合成经历')
        cursor = self.service.root / 'flush.json'
        old_cursor = cursor.read_bytes()
        old_soul = self.service._memory.scan_owner_memory(self.service._soul_owner).records
        original = self.service._memory.scan_owner_memory
        for options in ({'max_rows': 1}, {'max_bytes': 1}, {'max_seconds': 1}):
            def limited(context, **kwargs):
                if 'max_seconds' in options:
                    # 实际扫描入口在开始检查时已截止，不能写入部分摘要。
                    from life_engine import memory_runtime
                    with patch.object(memory_runtime.time, 'monotonic', side_effect=[0, 2]):
                        return original(context, **kwargs, **options)
                return original(context, **kwargs, **options)
            with self.subTest(options=options), patch.object(self.service._memory, 'scan_owner_memory', limited):
                with self.assertRaises(MemoryRuntimeError) as caught:
                    self.service.flush_recall()
                self.assertIs(caught.exception.code, MC.QUERY_INCOMPLETE)
            self.assertEqual(cursor.read_bytes(), old_cursor)
            self.assertEqual(original(self.service._soul_owner).records, old_soul)
        output = io.StringIO()
        with patch.object(cli, 'existing_service', return_value=self.service), patch.object(
                self.service._memory, 'scan_owner_memory', side_effect=MemoryRuntimeError(MC.QUERY_INCOMPLETE)), contextlib.redirect_stdout(output):
            code = cli.main(['--root', str(self.service.root), '--profile-home', str(self.profile), '--accept'])
        self.assertEqual(code, 1)
        self.assertEqual(json.loads(output.getvalue()), {'ok': False, 'failure_code': MC.QUERY_INCOMPLETE.value})
        self.assertNotIn('NO_PENDING_TURNS', output.getvalue())
        self.assertEqual(cursor.read_bytes(), old_cursor)
        self.assertEqual(original(self.service._soul_owner).records, old_soul)


if __name__ == '__main__':
    unittest.main()
