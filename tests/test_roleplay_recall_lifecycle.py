"""汇总重试不恢复隐藏/不可见目标；Core Owner 接受能力本身不改变。"""
import contextlib
from dataclasses import replace
from pathlib import Path
import sqlite3
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / 'runtime'), str(ROOT / 'integrations' / 'hermes_memory')]
from recall_service import RecallService  # noqa: E402
from life_engine import roleplay_recall as recall  # noqa: E402
from life_engine.domain import CanonStatus, DomainId, IdKind, RealityStatus, SourceType  # noqa: E402
from life_engine.memory import AudienceKind, IdempotencyIdentity, MemoryAudience, MemoryKind  # noqa: E402
from life_engine.memory_repository import MemoryFailure as MC, MemoryRuntimeError  # noqa: E402
from life_engine.world_repository import FailureCode, WorldRuntimeError  # noqa: E402


class RecallLifecycleTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory(prefix='le-recall-lifecycle-synthetic-')
        self.addCleanup(directory.cleanup)
        self.base = Path(directory.name)
        self.sequence = 0

    def service(self):
        self.sequence += 1
        service = RecallService(ROOT / 'runtime', self.base / f'store-{self.sequence}',
                                self.base / f'profile-{self.sequence}', '合成生命周期角色')
        service.remember_turn('user', '合成待处理原文')
        service.remember_turn('assistant', '合成待处理回应')
        return service

    def snapshot(self, service):
        with contextlib.closing(sqlite3.connect(service._memory.repository.path)) as db:
            result = {table: tuple(db.execute(f'SELECT * FROM {table} ORDER BY 1,2')) for table in
                      ('world_memories', 'memory_audiences', 'memory_subjects', 'memory_lineage',
                       'memory_collection_state', 'memory_operations', 'memory_idempotency')}
        cursor = service.root / 'flush.json'
        result['cursor'] = cursor.read_bytes() if cursor.exists() else None
        result['state'] = (service.root / 'state.json').read_bytes()
        return result

    def commit_without_cursor(self, service, *, accept):
        original = Path.write_text
        def fail(path, *args, **kwargs):
            if path == service.root / 'flush.json':
                raise OSError('SYNTHETIC_CURSOR_FAILURE')
            return original(path, *args, **kwargs)
        with patch.object(recall, 'record_recall', wraps=recall.record_recall) as recorder:
            with patch.object(Path, 'write_text', fail):
                with self.assertRaises(OSError):
                    service.flush_recall(accept=accept)
        records = service._memory.scan_owner_memory(service._soul_owner, history=True).records
        candidate = next(record for record in records if record.provenance.canon_status is CanonStatus.CANDIDATE)
        accepted = next((record for record in records if record.provenance.canon_status is CanonStatus.ACCEPTED), None)
        return candidate, accepted, recorder.call_args

    def mutate(self, service, method, target, **extra):
        return getattr(service._memory, method)(service._soul_owner, target,
                service._memory.collection_revision(service._soul_owner),
                IdempotencyIdentity('lifecycle-owner', method), **extra)

    def refused_unchanged(self, service, *, accept):
        before = self.snapshot(service)
        with self.assertRaises(MemoryRuntimeError) as raised:
            service.flush_recall(accept=accept)
        self.assertIs(raised.exception.code, MC.NOT_AVAILABLE)
        self.assertEqual(self.snapshot(service), before)
        self.assertEqual(len(service._memory.scan_owner_memory(service._rp_owner, append_only=True).records), 2)

    def test_hidden_candidate_is_refused_before_accept_core_call(self):
        service = self.service()
        candidate, _, _ = self.commit_without_cursor(service, accept=False)
        self.mutate(service, 'hide_memory', candidate.memory_id)
        with patch.object(service._memory, 'accept_memory', wraps=service._memory.accept_memory) as acceptance:
            self.refused_unchanged(service, accept=True)
        acceptance.assert_not_called()
        self.assertEqual(service.recall(), [])

    def test_candidate_mode_hidden_or_superseded_cannot_claim_live_candidate(self):
        for action in ('hide_memory', 'accept_memory', 'reject_memory'):
            with self.subTest(action=action):
                service = self.service()
                candidate, _, _ = self.commit_without_cursor(service, accept=False)
                self.mutate(service, action, candidate.memory_id)
                self.refused_unchanged(service, accept=False)

    def test_accepted_result_hidden_deleted_or_superseded_cannot_replay_success(self):
        for action in ('hide_memory', 'delete_memory', 'supersede_memory'):
            with self.subTest(action=action):
                service = self.service()
                _, accepted, _ = self.commit_without_cursor(service, accept=True)
                extra = {'content': '其他Owner的新正文', 'provenance': accepted.provenance} if action == 'supersede_memory' else {}
                self.mutate(service, action, accepted.memory_id, **extra)
                self.refused_unchanged(service, accept=True)

    def test_other_accept_reject_supersede_cannot_be_borrowed_by_flush_identity(self):
        for action in ('accept_memory', 'reject_memory', 'supersede_memory'):
            with self.subTest(action=action):
                service = self.service()
                candidate, _, _ = self.commit_without_cursor(service, accept=False)
                extra = {'content': '其他候选正文', 'provenance': candidate.provenance} if action == 'supersede_memory' else {}
                self.mutate(service, action, candidate.memory_id, **extra)
                self.refused_unchanged(service, accept=True)

    def test_current_candidate_and_accepted_write_failure_retries_keep_receipts(self):
        for accept in (False, True):
            with self.subTest(accept=accept):
                service = self.service()
                candidate, accepted, _ = self.commit_without_cursor(service, accept=accept)
                before = self.snapshot(service)
                receipt = service.flush_recall(accept=accept)
                after = self.snapshot(service)
                self.assertEqual(receipt.memory_id, accepted.memory_id if accept else candidate.memory_id)
                self.assertEqual({key: value for key, value in before.items() if key != 'cursor'},
                                 {key: value for key, value in after.items() if key != 'cursor'})
                self.assertIsNotNone(after['cursor'])
                self.assertIsNone(service.flush_recall(accept=accept))

    def test_requesting_candidate_after_own_accept_is_not_live_candidate_success(self):
        service = self.service()
        self.commit_without_cursor(service, accept=True)
        self.refused_unchanged(service, accept=False)

    def test_forgotten_original_stays_unavailable(self):
        service = self.service()
        candidate, _, _ = self.commit_without_cursor(service, accept=False)
        self.mutate(service, 'delete_memory', candidate.memory_id)
        self.refused_unchanged(service, accept=False)
        self.refused_unchanged(service, accept=True)

    def test_existing_receipt_source_unavailable_does_not_bypass_new_create_checks(self):
        service = self.service()
        _, _, call = self.commit_without_cursor(service, accept=False)
        with service._memory.repository.transaction() as tx:
            world_class = type(tx.world)
        original = world_class.get_world
        def unavailable(tx, world_id):
            if world_id == service._rp_owner.scope.world_id:
                raise WorldRuntimeError(FailureCode.WORLD_NOT_FOUND)
            return original(tx, world_id)
        with patch.object(world_class, 'get_world', unavailable):
            receipt = recall.record_recall(*call.args, identity=call.kwargs['identity'], accept=True)
            result = service._memory.get_memory(service._soul_owner, receipt.memory_id)
            self.assertIs(result.provenance.canon_status, CanonStatus.ACCEPTED)
            before = self.snapshot(service)
            with self.assertRaises(MemoryRuntimeError) as raised:
                recall.record_recall(*call.args, identity=IdempotencyIdentity('new-source-required', 'fresh'), accept=True)
            self.assertIs(raised.exception.code, MC.INVALID_SOURCE)
            self.assertEqual(self.snapshot(service), before)

    def test_result_shape_predecessor_and_source_must_match(self):
        service = self.service()
        candidate, accepted, call = self.commit_without_cursor(service, accept=True)
        mutations = [replace(accepted, predecessor=None), replace(accepted, kind=MemoryKind.EPISODIC),
                     replace(accepted, audience=(MemoryAudience(AudienceKind.WORLD),)),
                     replace(accepted, provenance=replace(accepted.provenance, reality_status=RealityStatus.USER_CLAIMED)),
                     replace(accepted, provenance=replace(accepted.provenance, source_id='不同来源')),
                     replace(accepted, scope=replace(accepted.scope, world_id=DomainId.new(IdKind.WORLD)))]
        for invalid in mutations:
            with self.subTest(invalid=invalid.memory_id):
                with patch.object(service._memory, 'get_memory', side_effect=[candidate, invalid]):
                    with self.assertRaises(MemoryRuntimeError) as raised:
                        recall.record_recall(*call.args, identity=call.kwargs['identity'], accept=True)
                self.assertIs(raised.exception.code, MC.NOT_AVAILABLE)


if __name__ == '__main__':
    unittest.main()
