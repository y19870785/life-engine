"""候选管理仅操作临时合成 store；实际 CLI 验证目标绑定、CAS 与幂等。"""
import contextlib
from dataclasses import replace
import io
import json
from pathlib import Path
import sqlite3
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / 'runtime'), str(ROOT / 'integrations/hermes_memory'), str(ROOT / 'tools')]
import hermes_memory_manage as manage  # noqa: E402
from recall_service import RecallService  # noqa: E402
from life_engine.domain import CanonStatus, DomainId, IdKind, RealityStatus, SourceType  # noqa: E402
from life_engine.memory import AudienceKind, IdempotencyIdentity, MemoryAudience, MemoryKind  # noqa: E402
from life_engine.memory_repository import MemoryFailure as MC, MemoryRuntimeError  # noqa: E402

PRIVATE = 'PRIVATE_SYNTHETIC_BODY_DO_NOT_PRINT'


class ManageArgumentTests(unittest.TestCase):
    def test_invalid_arguments_do_not_open_store_or_echo_input(self):
        mid = str(DomainId.new(IdKind.MEMORY))
        base = ['accept', '--root', '/PRIVATE_PATH', '--profile-home', '/PRIVATE_PROFILE', '--memory-id', mid]
        cases = [[], ['unknown', PRIVATE], ['inspect'], base,
                 base + ['--expected-revision', '0', '--unknown', PRIVATE]]
        for revision in ('-1', 'True', '１', '١', '9223372036854775808', '1.0', PRIVATE):
            cases.append(base + ['--expected-revision', revision])
        for index in (2, 4):
            for value in ('', ' \t\n'):
                arguments = base + ['--expected-revision', '0']
                arguments[index] = value
                cases.append(arguments)
        for identifier in ('memory:not-a-uuid', str(DomainId.new(IdKind.WORLD)), mid.upper(), PRIVATE):
            cases.append(['inspect', '--root', '/PRIVATE_PATH', '--profile-home', '/PRIVATE_PROFILE', '--memory-id', identifier])
        for arguments in cases:
            with self.subTest(arguments=arguments):
                output, errors = io.StringIO(), io.StringIO()
                with (patch.object(manage, 'existing_service') as opener,
                      contextlib.redirect_stdout(output), contextlib.redirect_stderr(errors)):
                    code = manage.main(arguments)
                opener.assert_not_called()
                self.assertEqual(code, 1)
                self.assertEqual(json.loads(output.getvalue()), {'ok': False, 'failure_code': 'ARGUMENT_INVALID'})
                self.assertEqual(errors.getvalue(), '')
                self.assertNotIn('PRIVATE', output.getvalue())


class ManageProcessTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory(prefix='le-manage-synthetic-')
        self.addCleanup(directory.cleanup)
        self.base = Path(directory.name)
        self.store = self.base / 'store'
        self.profile = self.base / 'profile'
        self.profile.mkdir()
        service = self.open()
        service.remember_turn('user', PRIVATE)
        receipt = service.flush_recall(accept=False)
        self.mid = receipt.memory_id
        self.revision = receipt.revision.value
        self.dbpath = service._memory.repository.path
        self.assertEqual(service.recall(), [])

    def open(self, profile=None, store=None):
        service = RecallService(ROOT / 'runtime', store or self.store, profile or self.profile, '同名合成角色')
        service.ensure()
        return service

    def snapshot(self):
        with contextlib.closing(sqlite3.connect(self.dbpath)) as db:
            result = {table: tuple(db.execute(f'SELECT * FROM {table} ORDER BY 1,2')) for table in
                      ('world_memories', 'memory_audiences', 'memory_subjects', 'memory_lineage',
                       'memory_collection_state', 'memory_operations', 'memory_idempotency')}
        result['state'] = (self.store / 'state.json').read_bytes()
        result['cursor'] = (self.store / 'flush.json').read_bytes()
        return result

    def command(self, verb='inspect', *, mid=None, revision=None, profile=None, store=None):
        arguments = [sys.executable, '-X', 'utf8', '-B', str(ROOT / 'tools/hermes_memory_manage.py'), verb,
                     '--root', str(store or self.store), '--profile-home', str(profile or self.profile),
                     '--memory-id', str(mid or self.mid)]
        if verb == 'accept':
            arguments += ['--expected-revision', str(self.revision if revision is None else revision)]
        process = subprocess.run(arguments, capture_output=True, text=True, encoding='utf-8', timeout=30)
        self.assertEqual(process.stderr, '')
        self.assertNotIn(PRIVATE, process.stdout)
        self.assertNotIn(str(self.base), process.stdout)
        self.assertEqual(len(process.stdout.splitlines()), 1)
        return process.returncode, json.loads(process.stdout)

    def assert_target_failure(self, **options):
        before = self.snapshot()
        code, report = self.command(**options)
        self.assertEqual((code, report), (1, {'ok': False, 'failure_code': 'TARGET_NOT_AVAILABLE'}))
        self.assertEqual(self.snapshot(), before)

    def test_default_candidate_inspect_accept_real_successor_and_cross_process_replays(self):
        before = self.snapshot()
        code, report = self.command()
        self.assertEqual(code, 0)
        self.assertEqual(report['canon_status'], 'candidate')
        self.assertEqual(report['lifecycle'], 'live')
        self.assertEqual(report['collection_revision'], self.revision)
        self.assertNotIn('content', report)
        self.assertEqual(self.snapshot(), before)
        code, accepted = self.command('accept')
        self.assertEqual(code, 0)
        self.assertEqual(accepted['requested_memory_id'], str(self.mid))
        self.assertNotEqual(accepted['resulting_memory_id'], str(self.mid))
        service = self.open()
        result = service.recall()
        self.assertEqual(len(result), 1)
        self.assertEqual(str(result[0].memory_id), accepted['resulting_memory_id'])
        self.assertEqual(result[0].predecessor, self.mid)
        self.assertEqual(result[0].provenance.canon_status, CanonStatus.ACCEPTED)
        self.assertEqual(accepted['revision'], self.revision + 1)
        after = self.snapshot()
        self.assertEqual(after['cursor'], before['cursor'])
        self.assertEqual(after['state'], before['state'])
        self.assertEqual(len(after['world_memories']), len(before['world_memories']) + 1)
        for revision in (self.revision, 0, 9223372036854775807):
            code, replay = self.command('accept', revision=revision)
            self.assertEqual((code, replay), (0, accepted))
            self.assertEqual(self.snapshot(), after)
        code, original = self.command()
        self.assertEqual((code, original['lifecycle']), (0, 'superseded'))
        self.assertEqual(original['superseded_by'], accepted['resulting_memory_id'])
        self.assert_target_failure(verb='accept', mid=DomainId.parse(accepted['resulting_memory_id']))

    def test_first_write_preserves_cas_and_does_not_refresh_revision(self):
        self.command()
        service = self.open()
        service._memory.create_owner_memory(service._soul_owner, service._memory.collection_revision(service._soul_owner),
                                            IdempotencyIdentity('management-test', 'unrelated'), content='其他合法记录',
                                            kind=MemoryKind.EPISODIC,
                                            audience=(MemoryAudience(AudienceKind.SOUL, service._soul_owner.scope.soul_id),),
                                            provenance=replace(service._memory.get_memory(service._soul_owner, self.mid, history=True).provenance,
                                                               source_type=SourceType.USER_REPORT, canon_status=CanonStatus.ACCEPTED,
                                                               reality_status=RealityStatus.USER_CLAIMED,
                                                               source_world_id=None, source_timeline_id=None))
        before = self.snapshot()
        code, report = self.command('accept')
        self.assertEqual((code, report), (1, {'ok': False, 'failure_code': 'MemoryRevisionConflict'}))
        self.assertEqual(self.snapshot(), before)

    def test_wrong_character_same_display_name_and_cross_soul_and_unknown(self):
        other = self.base / 'other-character'
        other.mkdir()
        self.open(other)
        self.assert_target_failure(profile=other)
        foreign_store = self.base / 'foreign-store'
        self.open(store=foreign_store)
        self.assert_target_failure(store=foreign_store)
        self.assert_target_failure(mid=DomainId.new(IdKind.MEMORY))

    def test_hidden_candidate_inspect_allowed_but_accept_cannot_resurrect(self):
        service = self.open()
        service._memory.hide_memory(service._soul_owner, self.mid,
                                    service._memory.collection_revision(service._soul_owner), IdempotencyIdentity('manage-test', 'hide'))
        before = self.snapshot()
        code, report = self.command()
        self.assertEqual((code, report['lifecycle']), (0, 'hidden'))
        self.assertEqual(self.snapshot(), before)
        self.assert_target_failure(verb='accept', revision=self.revision + 1)

    def test_rejected_or_other_superseded_original_is_not_tool_replay(self):
        service = self.open()
        receipt = service._memory.reject_memory(service._soul_owner, self.mid,
                                               service._memory.collection_revision(service._soul_owner), IdempotencyIdentity('manage-test', 'reject'))
        self.assert_target_failure(verb='accept')
        self.assert_target_failure(verb='accept', mid=receipt.memory_id)

    def test_forgotten_original_and_success_receipt_result_cannot_fake_success(self):
        code, report = self.command('accept')
        self.assertEqual(code, 0)
        result = DomainId.parse(report['resulting_memory_id'])
        service = self.open()
        service._memory.hide_memory(service._soul_owner, result,
                                    service._memory.collection_revision(service._soul_owner), IdempotencyIdentity('manage-test', 'hide-result'))
        self.assert_target_failure(verb='accept')
        service = self.open()
        service._memory.unhide_memory(service._soul_owner, result,
                                      service._memory.collection_revision(service._soul_owner), IdempotencyIdentity('manage-test', 'unhide-result'))
        service._memory.delete_memory(service._soul_owner, result,
                                      service._memory.collection_revision(service._soul_owner), IdempotencyIdentity('manage-test', 'forget-result'))
        self.assert_target_failure(verb='accept')
        service = self.open()
        service._memory.delete_memory(service._soul_owner, self.mid,
                                      service._memory.collection_revision(service._soul_owner), IdempotencyIdentity('manage-test', 'forget-original'))
        self.assert_target_failure()
        self.assert_target_failure(verb='accept')

    def test_source_archived_or_tombstoned_does_not_add_dependency(self):
        service = self.open()
        source = str(service._rp_owner.scope.world_id)
        for status in ('archived', 'tombstoned'):
            with contextlib.closing(sqlite3.connect(self.dbpath)) as db:
                db.execute('UPDATE worlds SET status=? WHERE world_id=?', (status, source))
                db.commit()
            before = self.snapshot()
            self.assertEqual(self.command()[0], 0)
            self.assertEqual(self.snapshot(), before)
        self.assertEqual(self.command('accept')[0], 0)

    def test_unregistered_profile_and_legacy_layout_do_not_initialize_or_migrate(self):
        unknown = self.base / 'unknown'
        unknown.mkdir()
        before = self.snapshot()
        code, report = self.command(profile=unknown)
        self.assertEqual((code, report), (1, {'ok': False, 'failure_code': 'CHARACTER_NOT_REGISTERED'}))
        self.assertEqual(self.snapshot(), before)
        path = self.store / 'state.json'
        state = json.loads(path.read_text(encoding='utf-8'))
        state.pop('version')
        path.write_text(json.dumps(state), encoding='utf-8')
        before = self.snapshot()
        code, report = self.command()
        self.assertEqual((code, report), (1, {'ok': False, 'failure_code': 'STORE_VERSION_UNSUPPORTED'}))
        self.assertEqual(self.snapshot(), before)

    def test_same_basename_alias_is_only_local_character_key_not_path_authentication(self):
        alias = self.base / 'alias-parent' / self.profile.name
        alias.mkdir(parents=True)
        before = self.snapshot()
        code, report = self.command(profile=alias)
        self.assertEqual((code, report['character_key']), (0, self.profile.name))
        self.assertEqual(self.snapshot(), before)

    def test_nonrecall_target_and_other_supersede_cannot_be_accepted(self):
        service = self.open()
        original = service._memory.get_memory(service._soul_owner, self.mid, history=True)
        ordinary = service._memory.create_owner_memory(
            service._soul_owner, service._memory.collection_revision(service._soul_owner),
            IdempotencyIdentity('manage-test', 'ordinary'), content=PRIVATE, kind=MemoryKind.EPISODIC,
            audience=original.audience, provenance=replace(original.provenance, source_type=SourceType.USER_REPORT,
                                                         reality_status=RealityStatus.USER_CLAIMED,
                                                         source_world_id=None, source_timeline_id=None))
        self.assert_target_failure(mid=ordinary.memory_id)
        service = self.open()
        original = service._memory.get_memory(service._soul_owner, self.mid, history=True)
        service._memory.supersede_memory(service._soul_owner, self.mid,
                                         service._memory.collection_revision(service._soul_owner),
                                         IdempotencyIdentity('manage-test', 'other-supersede'),
                                         content='其他明确候选修订', provenance=original.provenance)
        self.assert_target_failure(verb='accept')

    def test_semantic_binding_and_receipt_predecessor_are_checked(self):
        service = self.open()
        original = service._memory.get_memory(service._soul_owner, self.mid, history=True)
        for record in (replace(original, kind=MemoryKind.EPISODIC),
                       replace(original, audience=(MemoryAudience(AudienceKind.WORLD),)),
                       replace(original, provenance=replace(original.provenance, source_timeline_id=DomainId.new(IdKind.TIMELINE)))):
            with self.assertRaises(manage.ManagementError) as caught:
                manage._bound_target(record, service)
            self.assertEqual(caught.exception.code, 'TARGET_NOT_AVAILABLE')
        args = ['accept', '--root', str(self.store), '--profile-home', str(self.profile),
                '--memory-id', str(self.mid), '--expected-revision', str(self.revision)]
        accepted = service._memory.accept_memory(service._soul_owner, self.mid,
                                                 service._memory.collection_revision(service._soul_owner),
                                                 IdempotencyIdentity('manage-test', 'fixture-accept'))
        result = service._memory.get_memory(service._soul_owner, accepted.memory_id)
        with (patch.object(manage, 'existing_service', return_value=service),
              patch.object(service._memory, 'get_memory', side_effect=[original, replace(result, predecessor=None)]),
              patch.object(service._memory, 'accept_memory', return_value=accepted)):
            output = io.StringIO()
            with contextlib.redirect_stdout(output):
                code = manage.main(args)
        self.assertEqual((code, json.loads(output.getvalue())),
                         (1, {'ok': False, 'failure_code': 'TARGET_NOT_AVAILABLE'}))


if __name__ == '__main__':
    unittest.main()
