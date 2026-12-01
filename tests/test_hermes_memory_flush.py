"""手动 flush 只操作临时合成 store，不接 Hermes、模型或渠道。"""
import contextlib
import io
import json
from pathlib import Path
import sys
import subprocess
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))
sys.path.insert(0, str(ROOT / 'integrations' / 'hermes_memory'))

import hermes_memory_flush as cli  # noqa: E402
from recall_service import RecallService  # noqa: E402


class ManualFlushTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory(prefix='lew-manual-flush-')
        self.addCleanup(directory.cleanup)
        self.base = Path(directory.name).resolve()
        self.profile = self.base / 'character-one'
        self.profile.mkdir()
        self.store = self.base / 'store'

    def service(self, profile=None):
        service = RecallService(ROOT / 'runtime', self.store,
                                profile or self.profile, '合成角色')
        service.ensure()
        return service

    def run_cli(self, *extra, profile=None):
        output = io.StringIO()
        with contextlib.redirect_stdout(output):
            code = cli.main(['--root', str(self.store), '--profile-home',
                             str(profile or self.profile), *extra])
        return code, json.loads(output.getvalue())

    def test_accept_flushes_once_and_keeps_fictional_boundary(self):
        service = self.service()
        service.remember_turn('user', '一起找到了虚构世界里的旧书店')
        self.assertEqual(service.recall(), [])
        code, report = self.run_cli('--accept')
        self.assertEqual(code, 0)
        self.assertEqual(report['status'], 'FLUSHED')
        record = self.service().recall()[0]
        self.assertEqual(str(record.memory_id), report['memory_id'])
        self.assertEqual(record.provenance.reality_status.value, 'fictional_shared_experience')
        self.assertEqual(record.provenance.source_type.value, 'roleplay_recall')
        self.assertIn('这是一次角色扮演经历，不是真实发生过的事实。', record.content)
        code, report = self.run_cli('--accept')
        self.assertEqual((code, report['status']), (0, 'NO_PENDING_TURNS'))
        self.assertEqual(len(self.service().recall()), 1)

    def test_default_candidate_is_not_recalled_or_upgraded_by_replay(self):
        service = self.service()
        service.remember_turn('assistant', '虚构角色的一段经历')
        code, report = self.run_cli()
        self.assertEqual((code, report['requested_canon_status']), (0, 'candidate'))
        self.assertEqual(self.service().recall(), [])
        code, report = self.run_cli('--accept')
        self.assertEqual((code, report['status']), (0, 'NO_PENDING_TURNS'))
        self.assertEqual(self.service().recall(), [])

    def test_missing_store_is_not_bootstrapped(self):
        code, report = self.run_cli('--accept')
        self.assertEqual((code, report['failure_code']), (1, 'STORE_NOT_INITIALIZED'))
        self.assertFalse(self.store.exists())

    def test_unknown_profile_is_not_registered(self):
        self.service()
        before = (self.store / 'state.json').read_bytes()
        unknown = self.base / 'unknown'
        unknown.mkdir()
        code, report = self.run_cli('--accept', profile=unknown)
        self.assertEqual((code, report['failure_code']), (1, 'CHARACTER_NOT_REGISTERED'))
        self.assertEqual((self.store / 'state.json').read_bytes(), before)

    def test_legacy_state_is_not_migrated(self):
        self.service()
        path = self.store / 'state.json'
        state = json.loads(path.read_text(encoding='utf-8'))
        state.pop('version')
        path.write_text(json.dumps(state), encoding='utf-8')
        before = path.read_bytes()
        code, report = self.run_cli()
        self.assertEqual((code, report['failure_code']), (1, 'STORE_VERSION_UNSUPPORTED'))
        self.assertEqual(path.read_bytes(), before)

    def test_only_selected_character_pending_turns_are_flushed(self):
        first = self.service()
        first.remember_turn('user', '第一角色独有的山谷')
        second_profile = self.base / 'character-two'
        second_profile.mkdir()
        second = self.service(second_profile)
        second.remember_turn('user', '第二角色独有的海岛')
        code, report = self.run_cli('--accept')
        self.assertEqual((code, report['character_key']), (0, self.profile.name))
        content = self.service().recall()[0].content
        self.assertIn('山谷', content)
        self.assertNotIn('海岛', content)
        self.assertIsNotNone(self.service(second_profile).flush_recall())

    def test_real_cli_process_outputs_receipt_without_conversation(self):
        service = self.service()
        service.remember_turn('user', 'PRIVATE_SYNTHETIC_TURN_DO_NOT_PRINT')
        command = [sys.executable, '-X', 'utf8', '-B',
                   str(ROOT / 'tools' / 'hermes_memory_flush.py'),
                   '--root', str(self.store), '--profile-home', str(self.profile), '--accept']
        process = subprocess.run(command, capture_output=True, text=True,
                                 encoding='utf-8', timeout=30)
        self.assertEqual(process.returncode, 0, process.stderr)
        self.assertEqual(json.loads(process.stdout)['status'], 'FLUSHED')
        self.assertNotIn('PRIVATE_SYNTHETIC', process.stdout + process.stderr)
        self.assertEqual(len(self.service().recall()), 1)

    def test_service_error_is_nonzero_without_raw_exception(self):
        self.service()
        with patch.object(RecallService, 'flush_recall',
                          side_effect=RuntimeError('PRIVATE_BODY_AND_PATH')):
            code, report = self.run_cli('--accept')
        self.assertEqual((code, report['failure_code']), (1, 'FLUSH_FAILED'))
        self.assertNotIn('PRIVATE', json.dumps(report))

    def test_overlong_character_key_cannot_create_truncated_character(self):
        self.service()
        profile = self.base / ('x' * 65)
        profile.mkdir()
        path = self.store / 'state.json'
        state = json.loads(path.read_text(encoding='utf-8'))
        state['characters'][profile.name] = state['characters'][self.profile.name]
        path.write_text(json.dumps(state), encoding='utf-8')
        before = {p: p.read_bytes() for p in self.store.rglob('*') if p.is_file()}
        code, report = self.run_cli(profile=profile)
        self.assertEqual((code, report['failure_code']), (1, 'CHARACTER_KEY_INVALID'))
        self.assertEqual({p: p.read_bytes() for p in self.store.rglob('*') if p.is_file()}, before)

    def test_cursor_write_failure_retry_does_not_duplicate_committed_recall(self):
        service = self.service()
        service.remember_turn('user', '合成重试场景')
        original = Path.write_text

        def fail_cursor(path, *args, **kwargs):
            if path == self.store / 'flush.json':
                raise OSError('SYNTHETIC_CURSOR_WRITE_FAILURE')
            return original(path, *args, **kwargs)

        with patch.object(Path, 'write_text', fail_cursor):
            code, report = self.run_cli('--accept')
        self.assertEqual((code, report['failure_code']), (1, 'FLUSH_FAILED'))
        committed = self.service().recall()
        self.assertEqual(len(committed), 1)
        code, report = self.run_cli('--accept')
        self.assertEqual((code, report['status']), (0, 'FLUSHED'))
        records = self.service().recall()
        self.assertEqual(len(records), 1)
        self.assertEqual(records[0].memory_id, committed[0].memory_id)


if __name__ == '__main__':
    unittest.main()
