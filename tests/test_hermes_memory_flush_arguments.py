"""手动汇总的参数拒绝不打开业务；所有实际数据均为临时合成 store。"""
import contextlib
import io
import json
from pathlib import Path
import sqlite3
import subprocess
import sys
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import Mock, patch


ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / 'tools'), str(ROOT / 'integrations/hermes_memory'), str(ROOT / 'runtime')]
import hermes_memory_flush as cli  # noqa: E402
from recall_service import RecallService  # noqa: E402
from life_engine.memory_repository import MemoryFailure, MemoryRuntimeError  # noqa: E402

PRIVATE = 'PRIVATE_ARGUMENT_BODY_AND_PATH'
INVALID = {'ok': False, 'failure_code': 'ARGUMENT_INVALID'}
LAYOUT_CODES = ('STORE_NOT_INITIALIZED', 'PROFILE_NOT_FOUND', 'CHARACTER_KEY_INVALID',
                'STORE_STATE_INVALID', 'STORE_VERSION_UNSUPPORTED', 'CHARACTER_NOT_REGISTERED')


class FlushArgumentTests(unittest.TestCase):
    def invoke(self, args, *, error=None):
        output, diagnostic = io.StringIO(), io.StringIO()
        service = SimpleNamespace(character_key='synthetic', flush_recall=Mock(return_value=None))
        with (patch.object(cli, 'existing_service', return_value=service, side_effect=error) as opened,
              contextlib.redirect_stdout(output), contextlib.redirect_stderr(diagnostic)):
            code = cli.main(args)
        self.assertEqual(diagnostic.getvalue(), '')
        self.assertEqual(len(output.getvalue().splitlines()), 1)
        self.assertNotIn(PRIVATE, output.getvalue())
        return code, json.loads(output.getvalue()), opened, service

    def test_parse_errors_are_single_safe_json_and_never_open_store(self):
        for args in ([], ['--root', PRIVATE], ['--profile-home', PRIVATE],
                     ['--root', PRIVATE, '--profile-home'],
                     ['--root', 'r', '--profile-home', 'p', '--unknown=' + PRIVATE],
                     ['--root', 'r', '--profile-home', 'p', PRIVATE],
                     ['--roo', PRIVATE, '--profile-home', 'p'],
                     ['--root', 'r', '--profile-h', PRIVATE],
                     ['--root', 'r', '--profile-home', 'p', '--acc']):
            with self.subTest(args=args):
                code, report, opened, _ = self.invoke(args)
                self.assertEqual((code, report), (1, INVALID))
                opened.assert_not_called()

    def test_empty_targets_rejected_before_path_expansion_or_open(self):
        for target in ('--root', '--profile-home'):
            for value in ('', ' ', '\t\n'):
                args = ['--root', 'explicit-root', '--profile-home', 'explicit-profile']
                args[args.index(target) + 1] = value
                with self.subTest(target=target, value=repr(value)), \
                        patch.object(cli, 'Path', side_effect=AssertionError(PRIVATE)):
                    code, report, opened, _ = self.invoke(args)
                    self.assertEqual((code, report), (1, INVALID))
                    opened.assert_not_called()

    def test_valid_explicit_relative_paths_and_accept_flag_preserve_behavior(self):
        for root, profile, accept in (('.', './profile', False), ('store space', 'profile space', True)):
            args = ['--root', root, '--profile-home', profile] + (['--accept'] if accept else [])
            code, report, opened, service = self.invoke(args)
            self.assertEqual((code, report['status']), (0, 'NO_PENDING_TURNS'))
            opened.assert_called_once_with(Path(root), Path(profile))
            service.flush_recall.assert_called_once_with(accept=accept)

    def test_help_remains_static_and_zero_without_opening_store(self):
        output, diagnostic = io.StringIO(), io.StringIO()
        with (patch.object(cli, 'existing_service') as opened,
              contextlib.redirect_stdout(output), contextlib.redirect_stderr(diagnostic)):
            with self.assertRaises(SystemExit) as stopped:
                cli.main(['--help'])
        self.assertEqual(stopped.exception.code, 0)
        self.assertIn('--profile-home', output.getvalue())
        self.assertEqual(diagnostic.getvalue(), '')
        opened.assert_not_called()

    def test_flush_error_only_exact_fixed_strings_are_public(self):
        class StringSubclass(str):
            pass
        class Spoof:
            def __eq__(self, other):
                raise AssertionError(PRIVATE)
            def __str__(self):
                return PRIVATE
        for value in (*LAYOUT_CODES, 'ARGUMENT_INVALID', PRIVATE, None, False, 1,
                      ['STORE_NOT_INITIALIZED'], {'private': PRIVATE},
                      StringSubclass('STORE_NOT_INITIALIZED'), Spoof()):
            with self.subTest(kind=type(value).__name__, code=repr(value)):
                code, report, _, _ = self.invoke(['--root', 'r', '--profile-home', 'p'],
                                                error=cli.FlushError(value))
                allowed = type(value) is str and value in (*LAYOUT_CODES, 'ARGUMENT_INVALID')
                self.assertEqual((code, report), (1, {'ok': False, 'failure_code': value if allowed else 'FLUSH_FAILED'}))

    def test_memory_failure_allowlist_remains_exact_enum(self):
        for value in (MemoryFailure.QUERY_INCOMPLETE, MemoryFailure.HISTORY_NOT_APPEND_ONLY,
                      MemoryFailure.IDEMPOTENCY_CONFLICT, MemoryFailure.INVALID_ARGUMENT):
            code, report, _, _ = self.invoke(['--root', 'r', '--profile-home', 'p'],
                                            error=MemoryRuntimeError(value))
            self.assertEqual((code, report['failure_code']),
                             (1, value.value if value is not MemoryFailure.INVALID_ARGUMENT else 'FLUSH_FAILED'))


class FlushArgumentProcessTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory(prefix='le-flush-argument-')
        self.addCleanup(temporary.cleanup)
        self.base = Path(temporary.name)
        self.store = self.base / 'synthetic store'
        self.profile = self.base / 'synthetic profile'
        self.profile.mkdir()
        self.service = RecallService(ROOT / 'runtime', self.store, self.profile, '合成角色')
        self.service.remember_turn('user', PRIVATE + ' 待处理虚构经历')

    def snapshot(self):
        with contextlib.closing(sqlite3.connect(self.service._memory.repository.path)) as db:
            business = tuple(db.iterdump())
        return {'business': business, 'state': (self.store / 'state.json').read_bytes(),
                'cursor': (self.store / 'flush.json').read_bytes() if (self.store / 'flush.json').exists() else None}

    def process(self, args, *, cwd=None):
        return subprocess.run([sys.executable, '-B', '-X', 'utf8', str(ROOT / 'tools/hermes_memory_flush.py'), *args],
                              cwd=cwd or self.base, capture_output=True, text=True, encoding='utf-8', timeout=30)

    def test_actual_cwd_store_empty_root_and_bad_args_never_change_business(self):
        for args in (['--root', '', '--profile-home', str(self.profile), '--accept'],
                     ['--root', ' ', '--profile-home', str(self.profile), '--accept'],
                     ['--root', str(self.store), '--profile-home', ''],
                     ['--root', str(self.store), '--profile-home', '\t'],
                     ['--root', str(self.store), '--profile-home', str(self.profile), '--unknown=' + PRIVATE],
                     ['--root', str(self.store), '--profile-home', str(self.profile), '--acc'], []):
            with self.subTest(args=args):
                before = self.snapshot()
                result = self.process(args, cwd=self.store)
                self.assertEqual(self.snapshot(), before)
                self.assertEqual(result.returncode, 1)
                self.assertEqual(result.stderr, '')
                self.assertEqual(len(result.stdout.splitlines()), 1)
                self.assertEqual(json.loads(result.stdout), INVALID)
                self.assertNotIn(PRIVATE, result.stdout + result.stderr)
                self.assertNotIn(str(self.base), result.stdout + result.stderr)

    def test_actual_absolute_candidate_then_relative_accept_keep_success_semantics(self):
        result = self.process(['--root', str(self.store), '--profile-home', str(self.profile)])
        self.assertEqual(result.returncode, 0, result.stderr)
        report = json.loads(result.stdout)
        self.assertEqual((report['status'], report['requested_canon_status']), ('FLUSHED', 'candidate'))
        # CLI 重开已有 store 后，按既有恢复契约重开父进程服务，不复用旧句柄。
        self.service = RecallService(ROOT / 'runtime', self.store, self.profile, '合成角色')
        self.assertEqual(self.service.recall(), [])
        self.service.remember_turn('assistant', '第二批相对路径虚构经历')
        result = self.process(['--root', self.store.name, '--profile-home', self.profile.name, '--accept'])
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(json.loads(result.stdout)['requested_canon_status'], 'accepted')
        self.service = RecallService(ROOT / 'runtime', self.store, self.profile, '合成角色')
        records = self.service.recall()
        self.assertEqual(len(records), 1)
        self.assertIn('第二批相对路径', records[0].content)
        result = self.process(['--root', '.', '--profile-home', str(self.profile), '--accept'], cwd=self.store)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(json.loads(result.stdout)['status'], 'NO_PENDING_TURNS')


if __name__ == '__main__':
    unittest.main()
