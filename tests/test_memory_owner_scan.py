"""Owner 完整扫描：完整性预算、资格过滤与既有拒绝边界。"""
from dataclasses import replace
from unittest.mock import patch
import unittest

from memory_fixture import MemoryFixture
from life_engine.domain import (CanonStatus, DomainError, DomainId, IdKind, Principal,
                                Provenance, RealityStatus, SourceType)
from life_engine.memory_repository import MemoryFailure as MC, MemoryRuntimeError
from life_engine import memory_runtime as runtime
from life_engine import memory_sqlite_repository as storage
from life_engine.world_repository import FailureCode, WorldRuntimeError


class OwnerMemoryScanTests(MemoryFixture, unittest.TestCase):
    def assert_incomplete(self, **options):
        before = self.memory.collection_revision(self.owner)
        with self.assertRaises(MemoryRuntimeError) as caught:
            self.memory.scan_owner_memory(self.owner, **options)
        self.assertIs(caught.exception.code, MC.QUERY_INCOMPLETE)
        self.assertEqual(self.memory.collection_revision(self.owner), before)

    def test_more_than_100_records_complete_and_legacy_query_unchanged(self):
        for index in range(102):
            self.create(str(index), content=f'合成记录{index:03d}')
        self.assertEqual(len(self.memory.query(self.owner).records), 20)
        self.assertEqual(len(self.memory.query(self.owner, limit=100).records), 100)
        with self.assertRaises(MemoryRuntimeError):
            self.memory.query(self.owner, limit=101)
        complete = self.memory.scan_owner_memory(self.owner)
        self.assertEqual(len(complete.records), 102)
        self.assertEqual([str(record.memory_id) for record in complete.records],
                         sorted(str(record.memory_id) for record in complete.records))
        last = complete.records[-1]
        self.assertEqual(self.memory.scan_owner_memory(self.owner, query=last.content).records, (last,))

    def test_empty_exact_row_budget_and_budget_plus_one(self):
        self.assertEqual(self.memory.scan_owner_memory(self.owner, max_rows=1).records, ())
        self.create('one')
        self.assertEqual(len(self.memory.scan_owner_memory(self.owner, max_rows=1).records), 1)
        self.create('two')
        self.assert_incomplete(max_rows=1)

    def test_byte_budget_counts_utf8_entire_raw_row_and_accepts_exact_budget(self):
        self.create(content='合成🌧️' * 20)
        with self.repo.transaction() as tx:
            row = tx.db.execute('SELECT * FROM world_memories').fetchone()
            total = sum(len(value.encode('utf-8')) if isinstance(value, str) else len(value)
                        for value in row if isinstance(value, (str, bytes)))
        self.assertEqual(len(self.memory.scan_owner_memory(self.owner, max_bytes=total).records), 1)
        self.assert_incomplete(max_bytes=total - 1)

    def test_blocked_and_lineage_filtered_candidates_still_consume_budget(self):
        self.create('one')
        self.create('two')
        for predicate in ('blocked', 'lineage'):
            with self.subTest(predicate=predicate):
                if predicate == 'blocked':
                    manager = patch.object(storage.MemoryTransaction, 'blocked', return_value=True)
                else:
                    manager = patch.object(runtime, 'available', return_value=False)
                with manager:
                    self.assert_incomplete(max_rows=1)
                    self.assertEqual(self.memory.scan_owner_memory(self.owner, max_rows=2).records, ())

    def test_scan_is_owner_only_and_scope_authorization_remains(self):
        self.create()
        with self.assertRaises(MemoryRuntimeError) as caught:
            self.memory.scan_owner_memory(self.session)
        self.assertIs(caught.exception.code, MC.AUTHORIZATION_DENIED)
        with self.assertRaises(DomainError):
            replace(self.owner, principal=Principal(DomainId.new(IdKind.PRINCIPAL),
                                                    DomainId.new(IdKind.OWNER)))
        invalid = replace(self.owner, scope=replace(self.owner.scope,
                                                    timeline_id=DomainId.new(IdKind.TIMELINE)))
        with self.assertRaises(MemoryRuntimeError):
            self.memory.scan_owner_memory(invalid)
        other = self.make_world()
        self.assertEqual(self.memory.scan_owner_memory(replace(self.owner, scope=other.timeline.scope)).records, ())

    def test_actual_hidden_lineage_still_counts_raw_child_row(self):
        provenance = Provenance(SourceType.MODEL, '合成父记忆', self.now, self.actor,
                                RealityStatus.FICTIONAL, CanonStatus.ACCEPTED)
        parent = self.create('parent', provenance=provenance)
        self.create('derived', provenance=replace(provenance, source_id='合成派生'),
                    lineage=(parent.memory_id,))
        self.memory.hide_memory(self.owner, parent.memory_id,
                                self.memory.collection_revision(self.owner),
                                runtime.IdempotencyIdentity('scan', 'hide-parent'))
        visible = self.create('visible')
        self.assert_incomplete(max_rows=1)
        self.assertEqual([record.memory_id for record in self.memory.scan_owner_memory(
            self.owner, max_rows=2).records], [visible.memory_id])

    def test_candidate_hidden_history_and_forgotten_qualification(self):
        candidate = self.create('candidate', provenance=self.provenance(canon=CanonStatus.CANDIDATE))
        self.assertEqual(self.memory.scan_owner_memory(self.owner).records, ())
        self.assertEqual(len(self.memory.scan_owner_memory(self.owner, history=True).records), 1)
        self.memory.delete_memory(self.owner, candidate.memory_id,
                                  self.memory.collection_revision(self.owner),
                                  runtime.IdempotencyIdentity('scan', 'forget'))
        self.assertEqual(self.memory.scan_owner_memory(self.owner, history=True).records, ())
        accepted = self.create('accepted')
        self.memory.hide_memory(self.owner, accepted.memory_id,
                                self.memory.collection_revision(self.owner),
                                runtime.IdempotencyIdentity('scan', 'hide'))
        self.assertEqual(self.memory.scan_owner_memory(self.owner).records, ())
        self.assertEqual(len(self.memory.scan_owner_memory(self.owner, history=True).records), 1)

    def test_limits_only_lower_integer_values_and_old_hard_caps_unchanged(self):
        for key, maximum in (('max_rows', 10000), ('max_bytes', 16 * 1024 * 1024), ('max_seconds', 10)):
            for value in (True, 0, -1, 1.0, '1', maximum + 1):
                with self.subTest(key=key, value=value), self.assertRaises(MemoryRuntimeError) as caught:
                    self.memory.scan_owner_memory(self.owner, **{key: value})
                self.assertIs(caught.exception.code, MC.INVALID_ARGUMENT)

    def test_deadline_after_decode_discards_partial_result(self):
        self.create()
        clock = [0]
        original = storage.load_record

        def slow_decode(*args):
            result = original(*args)
            clock[0] = 2
            return result

        with patch.object(runtime.time, 'monotonic', lambda: clock[0]), patch.object(storage, 'load_record', slow_decode):
            self.assert_incomplete(max_seconds=1)

    def test_bad_decode_and_control_errors_are_not_relabelled_incomplete(self):
        self.create()
        for code in (FailureCode.STORAGE_CORRUPT,):
            with patch.object(storage, 'load_record', side_effect=WorldRuntimeError(code)):
                with self.assertRaises(WorldRuntimeError) as caught:
                    self.memory.scan_owner_memory(self.owner)
                self.assertIs(caught.exception.code, code)
        with patch.object(storage.MemoryTransaction, 'guard', side_effect=MemoryRuntimeError(MC.CONTROL_REQUIRED)):
            with self.assertRaises(MemoryRuntimeError) as caught:
                self.memory.scan_owner_memory(self.owner)
            self.assertIs(caught.exception.code, MC.CONTROL_REQUIRED)

    def test_one_transaction_covers_complete_scan(self):
        self.create()
        with patch.object(self.repo, 'transaction', wraps=self.repo.transaction) as transactions:
            result = self.memory.scan_owner_memory(self.owner)
        self.assertEqual(len(result.records), 1)
        self.assertEqual(transactions.call_count, 1)


if __name__ == '__main__':
    unittest.main()
