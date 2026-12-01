"""角色轮次按 Core 审计追加顺序汇总；历史编辑明确拒绝。"""
import contextlib
from datetime import datetime, timezone
import io
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / 'runtime'), str(ROOT / 'integrations' / 'hermes_memory'), str(ROOT / 'tools')]
from recall_service import RecallService  # noqa: E402
from life_engine.domain import DomainId, IdKind  # noqa: E402
from life_engine.memory import IdempotencyIdentity  # noqa: E402
from life_engine.memory_repository import MemoryFailure as MC, MemoryRuntimeError  # noqa: E402
from life_engine import memory_runtime as runtime  # noqa: E402
import hermes_memory_flush as cli  # noqa: E402


class FlushAppendTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory(prefix='le-append-synthetic-')
        self.addCleanup(directory.cleanup)
        self.base = Path(directory.name)
        profile = self.base / 'profile'
        profile.mkdir()
        self.service = RecallService(ROOT / 'runtime', self.base / 'store', profile, '合成角色')
        self.service.ensure()

    def turn(self, text, identifier, year=2026):
        original = DomainId.new
        class FixedDate(datetime):
            @classmethod
            def now(cls, tz=None):
                return datetime(year, 10, 22, tzinfo=timezone.utc)
        with patch.object(runtime, 'datetime', FixedDate), patch.object(
                DomainId, 'new', side_effect=lambda kind: DomainId.parse(identifier) if kind is IdKind.MEMORY else original(kind)):
            return self.service.remember_turn('assistant', text)

    def test_same_created_at_reverse_random_id_keeps_new_turn_and_retry(self):
        self.turn('OLD_HIGH', 'memory:ffffffff-ffff-4fff-bfff-ffffffffffff')
        self.service.flush_recall()
        self.turn('NEW_LOW', 'memory:00000000-0000-4000-8000-000000000001')
        self.assertIsNotNone(self.service.flush_recall())
        contents = [r.content for r in self.service.recall()]
        self.assertEqual(sum('OLD_HIGH' in c for c in contents), 1)
        self.assertEqual(sum('NEW_LOW' in c for c in contents), 1)
        self.assertIsNone(self.service.flush_recall())

    def test_core_creation_clock_rollback_keeps_new_turn(self):
        self.turn('FIRST_2026', 'memory:ffffffff-ffff-4fff-bfff-ffffffffffff', 2026)
        self.service.flush_recall()
        self.turn('LATER_CREATED_2025', 'memory:00000000-0000-4000-8000-000000000001', 2025)
        self.service.flush_recall()
        contents = [r.content for r in self.service.recall()]
        self.assertEqual(sum('FIRST_2026' in c for c in contents), 1)
        self.assertEqual(sum('LATER_CREATED_2025' in c for c in contents), 1)

    def test_delete_then_append_explicit_failure_soul_cursor_unchanged(self):
        first = self.service.remember_turn('user', '已处理后删除')
        self.service.flush_recall()
        self.service._memory.delete_memory(self.service._rp_owner, first.memory_id,
                                           self.service._memory.collection_revision(self.service._rp_owner),
                                           IdempotencyIdentity('append', 'delete'))
        self.service.remember_turn('assistant', '新增轮不能被静默忽略')
        path = self.service.root / 'flush.json'
        raw = path.read_bytes()
        records = self.service.recall()
        revision = self.service._memory.collection_revision(self.service._soul_owner)
        with self.assertRaises(MemoryRuntimeError) as caught:
            self.service.flush_recall()
        self.assertIs(caught.exception.code, MC.HISTORY_NOT_APPEND_ONLY)
        self.assertEqual(path.read_bytes(), raw)
        self.assertEqual(self.service.recall(), records)
        self.assertEqual(self.service._memory.collection_revision(self.service._soul_owner), revision)
        output = io.StringIO()
        with patch.object(cli, 'existing_service', return_value=self.service), contextlib.redirect_stdout(output):
            code = cli.main(['--root', str(self.service.root), '--profile-home', str(self.service.profile_home)])
        self.assertEqual(code, 1)
        self.assertEqual(json.loads(output.getvalue()), {'ok': False, 'failure_code': MC.HISTORY_NOT_APPEND_ONLY.value})

    def test_append_budget_failure_cannot_flush_or_advance(self):
        self.service.remember_turn('user', '第一批')
        self.service.flush_recall()
        self.service.remember_turn('assistant', '下一批')
        path = self.service.root / 'flush.json'
        raw = path.read_bytes()
        before = self.service._memory.collection_revision(self.service._soul_owner)
        original = self.service._memory.scan_owner_memory
        def bounded(context, **options):
            return original(context, max_rows=2, **options)
        with patch.object(self.service._memory, 'scan_owner_memory', bounded):
            with self.assertRaises(MemoryRuntimeError) as caught:
                self.service.flush_recall()
        self.assertIs(caught.exception.code, MC.QUERY_INCOMPLETE)
        self.assertEqual(path.read_bytes(), raw)
        self.assertEqual(self.service._memory.collection_revision(self.service._soul_owner), before)


if __name__ == '__main__':
    unittest.main()
