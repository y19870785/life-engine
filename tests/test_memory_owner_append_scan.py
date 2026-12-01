"""纯追加证明使用同 Scope 审计顺序，合法编辑与损坏分别拒绝。"""
from dataclasses import replace
from datetime import datetime
from unittest.mock import patch
import unittest

from memory_fixture import MemoryFixture
from life_engine.domain import CanonStatus, DomainId, IdKind
from life_engine.memory import IdempotencyIdentity
from life_engine.memory_repository import MemoryFailure as MC, MemoryRuntimeError
from life_engine.world_repository import FailureCode, WorldRuntimeError
from life_engine import memory_runtime as runtime


class OwnerAppendScanTests(MemoryFixture, unittest.TestCase):
    def scan(self, **kwargs):
        return self.memory.scan_owner_memory(self.owner, append_only=True, **kwargs)

    def assert_code(self, code, **kwargs):
        with self.assertRaises(MemoryRuntimeError) as caught:
            self.scan(**kwargs)
        self.assertIs(caught.exception.code, code)

    def test_empty_and_creation_order_allow_global_sequence_gaps(self):
        self.assertEqual(self.scan().records, ())
        first = self.create('first')
        other = self.make_world()
        context = replace(self.owner, scope=other.timeline.scope)
        self.memory.create_owner_memory(context, self.memory.collection_revision(context),
                                       IdempotencyIdentity('other', 'create'),
                                       content='隔离记录', kind=runtime.MemoryKind.EPISODIC,
                                       provenance=self.provenance(canon=CanonStatus.ACCEPTED),
                                       audience=(self.context(other).viewer,))
        second = self.create('second')
        self.assertEqual([r.memory_id for r in self.scan().records], [first.memory_id, second.memory_id])
        self.assertEqual(len(self.memory.scan_owner_memory(context, append_only=True).records), 1)

    def test_default_mode_and_version_binding(self):
        self.create()
        ordinary = self.memory.scan_owner_memory(self.owner)
        explicit = self.memory.scan_owner_memory(self.owner, append_only=False)
        self.assertEqual(ordinary, explicit)
        self.assertNotEqual(ordinary.version, self.scan().version)

    def test_strict_mode_owner_and_unfiltered_arguments(self):
        for value in (None, 0, 1, '', 'true', []):
            with self.subTest(value=value), self.assertRaises(MemoryRuntimeError) as caught:
                self.memory.scan_owner_memory(self.owner, append_only=value)
            self.assertIs(caught.exception.code, MC.INVALID_ARGUMENT)
        for options in ({'query': 'x'}, {'query': ' '}, {'history': True}):
            self.assert_code(MC.INVALID_ARGUMENT, **options)
        with self.assertRaises(MemoryRuntimeError) as caught:
            self.memory.scan_owner_memory(self.session, append_only=True)
        self.assertIs(caught.exception.code, MC.AUTHORIZATION_DENIED)
        wrong = replace(self.owner, scope=replace(self.owner.scope, timeline_id=DomainId.new(IdKind.TIMELINE)))
        with self.assertRaises(MemoryRuntimeError):
            self.memory.scan_owner_memory(wrong, append_only=True)

    def test_candidate_is_legal_nonappend_and_default_history_stays(self):
        self.create(provenance=self.provenance(canon=CanonStatus.CANDIDATE))
        self.assert_code(MC.HISTORY_NOT_APPEND_ONLY)
        self.assertEqual(len(self.memory.scan_owner_memory(self.owner, history=True).records), 1)

    def test_hide_unhide_repeated_id_and_delete_are_legal_nonappend(self):
        record = self.create()
        for action in ('hide_memory', 'unhide_memory', 'delete_memory'):
            getattr(self.memory, action)(self.owner, record.memory_id,
                                        self.memory.collection_revision(self.owner),
                                        IdempotencyIdentity('append', action))
            self.assert_code(MC.HISTORY_NOT_APPEND_ONLY)

    def test_accept_reject_supersede_and_audience_change_nonappend(self):
        candidate = self.create('candidate', provenance=self.provenance(canon=CanonStatus.CANDIDATE))
        self.memory.accept_memory(self.owner, candidate.memory_id, self.memory.collection_revision(self.owner),
                                  IdempotencyIdentity('append', 'accept'))
        self.assert_code(MC.HISTORY_NOT_APPEND_ONLY)
        candidate = self.create('reject-candidate', provenance=self.provenance(canon=CanonStatus.CANDIDATE))
        self.memory.reject_memory(self.owner, candidate.memory_id, self.memory.collection_revision(self.owner),
                                  IdempotencyIdentity('append', 'reject'))
        self.assert_code(MC.HISTORY_NOT_APPEND_ONLY)
        record = self.create('replace')
        self.memory.supersede_memory(self.owner, record.memory_id, self.memory.collection_revision(self.owner),
                                     IdempotencyIdentity('append', 'supersede'), content='替换',
                                     provenance=self.provenance(canon=CanonStatus.ACCEPTED))
        self.assert_code(MC.HISTORY_NOT_APPEND_ONLY)
        record = self.create('audience')
        self.memory.change_audience(self.owner, record.memory_id, self.memory.collection_revision(self.owner),
                                    IdempotencyIdentity('append', 'audience'), audience=(self.session.viewer,))
        self.assert_code(MC.HISTORY_NOT_APPEND_ONLY)

    def test_shared_row_and_utf8_metadata_byte_budget_exact_boundary(self):
        self.create(content='合成🌧️')
        with self.repo.transaction() as tx:
            rows = [*tx.db.execute('SELECT * FROM world_memories'), *tx.db.execute('SELECT * FROM memory_operations')]
            total = sum(len(v.encode('utf-8')) if isinstance(v, str) else len(v)
                        for row in rows for v in row if isinstance(v, (str, bytes)))
        self.assertEqual(len(self.scan(max_rows=2, max_bytes=total).records), 1)
        self.assert_code(MC.QUERY_INCOMPLETE, max_rows=1)
        self.assert_code(MC.QUERY_INCOMPLETE, max_bytes=total - 1)

    def test_nonvisible_raw_rows_still_consume_shared_budget(self):
        self.create('candidate', provenance=self.provenance(canon=CanonStatus.CANDIDATE))
        self.assert_code(MC.QUERY_INCOMPLETE, max_rows=1)
        self.assert_code(MC.HISTORY_NOT_APPEND_ONLY, max_rows=2)

    def test_audit_deadline_and_single_authorized_transaction(self):
        self.create()
        clock = [0]
        original = runtime.fingerprint
        def expire(value):
            result = original(value)
            clock[0] = 2
            return result
        with patch.object(runtime.time, 'monotonic', lambda: clock[0]), patch.object(runtime, 'fingerprint', expire):
            self.assert_code(MC.QUERY_INCOMPLETE, max_seconds=1)
        with patch.object(self.repo, 'transaction', wraps=self.repo.transaction) as transactions:
            self.assertEqual(len(self.scan().records), 1)
        self.assertEqual(transactions.call_count, 1)

    def test_deadline_during_audit_metadata_processing(self):
        self.create()
        clock = [0]
        class SlowAuditDate(datetime):
            @classmethod
            def fromisoformat(cls, value):
                result = datetime.fromisoformat(value)
                clock[0] = 2
                return result
        with patch.object(runtime.time, 'monotonic', lambda: clock[0]), patch.object(runtime, '_audit_datetime', SlowAuditDate):
            self.assert_code(MC.QUERY_INCOMPLETE, max_seconds=1)

    def test_known_actions_cannot_reference_unborn_ids_or_missing_predecessor(self):
        self.create('one')
        self.create('two')
        alterations = (
            "UPDATE memory_operations SET action='hide' WHERE revision=1",
            "UPDATE memory_operations SET action='hide' WHERE revision=2",
            "UPDATE memory_operations SET action='accept' WHERE revision=2",
            "UPDATE memory_operations SET action='supersede',predecessor=(SELECT memory_id FROM memory_operations WHERE revision=1) WHERE revision=2",
        )
        for statement in alterations:
            with self.subTest(statement=statement), self.repo.transaction() as tx:
                tx.db.execute('SAVEPOINT corrupt')
                tx.db.execute(statement)
                from contextlib import nullcontext
                with patch.object(self.repo, 'transaction', return_value=nullcontext(tx)):
                    with self.assertRaises(WorldRuntimeError) as caught:
                        self.scan()
                self.assertIs(caught.exception.code, FailureCode.STORAGE_CORRUPT)
                tx.db.execute('ROLLBACK TO corrupt')
                tx.db.execute('RELEASE corrupt')

    def test_bad_later_audit_is_not_hidden_by_earlier_legal_nonappend(self):
        record = self.create('one')
        self.memory.hide_memory(self.owner, record.memory_id, self.memory.collection_revision(self.owner),
                                IdempotencyIdentity('append', 'hide'))
        self.memory.unhide_memory(self.owner, record.memory_id, self.memory.collection_revision(self.owner),
                                  IdempotencyIdentity('append', 'unhide'))
        with self.repo.transaction() as tx:
            tx.db.execute('UPDATE memory_operations SET revision=2 WHERE revision=3')
            from contextlib import nullcontext
            with patch.object(self.repo, 'transaction', return_value=nullcontext(tx)):
                with self.assertRaises(WorldRuntimeError) as caught:
                    self.scan()
            self.assertIs(caught.exception.code, FailureCode.STORAGE_CORRUPT)

    def test_cross_scope_audit_reference_is_corrupt_not_nonappend(self):
        self.create('one')
        other = self.make_world()
        context = replace(self.owner, scope=other.timeline.scope)
        receipt = self.memory.create_owner_memory(
            context, self.memory.collection_revision(context), IdempotencyIdentity('other', 'create'),
            content='其他Scope记录', kind=runtime.MemoryKind.EPISODIC,
            provenance=self.provenance(canon=CanonStatus.ACCEPTED), audience=(self.context(other).viewer,))
        with self.repo.transaction() as tx:
            tx.db.execute('UPDATE memory_operations SET memory_id=? WHERE world_id=?',
                          (str(receipt.memory_id), str(self.owner.scope.world_id)))
            from contextlib import nullcontext
            with patch.object(self.repo, 'transaction', return_value=nullcontext(tx)):
                with self.assertRaises(WorldRuntimeError) as caught:
                    self.scan()
            self.assertIs(caught.exception.code, FailureCode.STORAGE_CORRUPT)

    def test_corrupt_audit_revision_duplicate_create_scope_reference_and_missing(self):
        self.create('one')
        self.create('two')
        alterations = (
            "UPDATE memory_operations SET revision=1 WHERE revision=2",
            "UPDATE memory_operations SET memory_id=(SELECT memory_id FROM memory_operations WHERE revision=1) WHERE revision=2",
            "DELETE FROM memory_operations WHERE revision=2",
        )
        for statement in alterations:
            with self.subTest(statement=statement), self.repo.transaction() as tx:
                tx.db.execute('SAVEPOINT corrupt')
                if statement.startswith('DELETE'):
                    tx.db.execute('DELETE FROM memory_idempotency WHERE revision=2')
                tx.db.execute(statement)
                # 仓储事务锁不可重入；只在本合成测试替换事务入口复用同一授权事务。
                from contextlib import nullcontext
                with patch.object(self.repo, 'transaction', return_value=nullcontext(tx)):
                    with self.assertRaises(WorldRuntimeError) as caught:
                        self.scan()
                self.assertIs(caught.exception.code, FailureCode.STORAGE_CORRUPT)
                tx.db.execute('ROLLBACK TO corrupt')
                tx.db.execute('RELEASE corrupt')


if __name__ == '__main__':
    unittest.main()
