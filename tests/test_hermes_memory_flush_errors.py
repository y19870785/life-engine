"""手动 flush 只公开固定冲突码；真实 CLI 重开合成 store 验证业务数据不变。"""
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
sys.path[:0] = [str(ROOT / 'runtime'), str(ROOT / 'integrations' / 'hermes_memory'), str(ROOT / 'tools')]
import hermes_memory_flush as cli  # noqa: E402
import recall_service as service_module  # noqa: E402
from life_engine.memory_repository import MemoryFailure as MC, MemoryRuntimeError  # noqa: E402
from life_engine.world_repository import FailureCode, WorldRuntimeError  # noqa: E402

PRIVATE = 'PRIVATE_SYNTHETIC_BODY_AND_PATH_DO_NOT_PRINT'


class FlushFailureMappingTests(unittest.TestCase):
    def invoke(self, error):
        error.args = (PRIVATE,)
        service = SimpleNamespace(flush_recall=Mock(side_effect=error))
        output, diagnostic = io.StringIO(), io.StringIO()
        with (patch.object(cli, 'existing_service', return_value=service),
              contextlib.redirect_stdout(output), contextlib.redirect_stderr(diagnostic)):
            code = cli.main(['--root', '/synthetic-unused', '--profile-home', '/synthetic-unused-profile'])
        self.assertEqual(code, 1)
        self.assertEqual(diagnostic.getvalue(), '')
        self.assertNotIn(PRIVATE, output.getvalue())
        report = json.loads(output.getvalue())
        self.assertEqual(set(report), {'ok', 'failure_code'})
        self.assertIs(report['ok'], False)
        return report['failure_code']

    def test_only_three_exact_memory_enum_values_are_public(self):
        allowed = {MC.QUERY_INCOMPLETE, MC.HISTORY_NOT_APPEND_ONLY, MC.IDEMPOTENCY_CONFLICT}
        for code in MC:
            with self.subTest(code=code):
                self.assertEqual(self.invoke(MemoryRuntimeError(code)), code.value if code in allowed else 'FLUSH_FAILED')

    def test_polluted_or_missing_codes_cannot_serialize_arbitrary_value(self):
        class Spoof:
            value = PRIVATE
            def __eq__(self, other):
                return True
        class Explosive:
            @property
            def value(self):
                raise AssertionError(PRIVATE)
            def __eq__(self, other):
                raise AssertionError(PRIVATE)
        for code in (None, True, 'MemoryQueryIncomplete', 'MemoryIdempotencyConflict',
                     SimpleNamespace(value=PRIVATE), Spoof(), Explosive()):
            with self.subTest(kind=type(code).__name__):
                error = MemoryRuntimeError(MC.INVALID_ARGUMENT)
                error.code = code
                self.assertEqual(self.invoke(error), 'FLUSH_FAILED')
        error = MemoryRuntimeError(MC.INVALID_ARGUMENT)
        del error.code
        self.assertEqual(self.invoke(error), 'FLUSH_FAILED')

    def test_world_io_and_unknown_failures_remain_generic_without_detail(self):
        for error in (WorldRuntimeError(FailureCode.STORAGE_CORRUPT), OSError(PRIVATE), RuntimeError(PRIVATE)):
            with self.subTest(kind=type(error).__name__):
                self.assertEqual(self.invoke(error), 'FLUSH_FAILED')


class FlushConflictProcessTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory(prefix='le-flush-error-synthetic-')
        self.addCleanup(directory.cleanup)
        self.base = Path(directory.name)
        self.profile = self.base / 'synthetic-profile'
        self.profile.mkdir()
        self.service = service_module.RecallService(ROOT / 'runtime', self.base / 'store', self.profile, '合成角色')
        self.service.remember_turn('user', '已完成的首批')
        self.service.flush_recall()
        self.original_cursor = (self.service.root / 'flush.json').read_bytes()
        for index in range(20):
            self.service.remember_turn('user' if index % 2 == 0 else 'assistant', f'{PRIVATE} 待处理原文{index:03d}')

    def snapshot(self):
        scope = self.service._soul_owner.scope
        values = [str(getattr(scope, field + '_id')) for field in ('owner', 'soul', 'world', 'timeline')]
        where = ' AND '.join('m.' + field + '=?' for field in ('owner_id', 'soul_id', 'world_id', 'timeline_id'))
        with contextlib.closing(sqlite3.connect(self.service._memory.repository.path)) as db:
            result = {'records': tuple(db.execute('SELECT m.* FROM world_memories m WHERE ' + where + ' ORDER BY memory_id', values)),
                      'revision': tuple(db.execute('SELECT m.* FROM memory_collection_state m WHERE ' + where, values)),
                      'operations': tuple(db.execute('SELECT * FROM memory_operations ORDER BY sequence'))}
            for table in ('memory_audiences', 'memory_subjects', 'memory_lineage'):
                result[table] = tuple(db.execute(f'SELECT a.* FROM {table} a JOIN world_memories m ON m.memory_id=a.memory_id WHERE ' + where + ' ORDER BY a.memory_id,2', values))
        result['state'] = (self.service.root / 'state.json').read_bytes()
        result['cursor'] = (self.service.root / 'flush.json').read_bytes()
        return result

    def commit_without_cursor(self, *, old_strategy):
        original = Path.write_text
        def fail_cursor(path, *args, **kwargs):
            if path == self.service.root / 'flush.json':
                raise OSError(PRIVATE)
            return original(path, *args, **kwargs)
        old = lambda records: tuple(service_module._excerpt(record.content) for record in records[-6:])
        strategy = patch.object(service_module, '_select_highlights', old) if old_strategy else contextlib.nullcontext()
        with strategy, patch.object(Path, 'write_text', fail_cursor):
            with self.assertRaises(OSError):
                self.service.flush_recall()
        self.assertEqual((self.service.root / 'flush.json').read_bytes(), self.original_cursor)

    def process(self):
        result = subprocess.run([sys.executable, '-X', 'utf8', '-B', str(ROOT / 'tools/hermes_memory_flush.py'),
                                 '--root', str(self.service.root), '--profile-home', str(self.profile), '--accept'],
                                capture_output=True, text=True, encoding='utf-8', timeout=30)
        self.assertEqual(result.stderr, '')
        self.assertNotIn(PRIVATE, result.stdout + result.stderr)
        self.assertNotIn(str(self.base), result.stdout + result.stderr)
        return result.returncode, json.loads(result.stdout)

    def test_old_strategy_committed_with_existing_cursor_reports_conflict_without_business_writes(self):
        self.commit_without_cursor(old_strategy=True)
        before = self.snapshot()
        code, report = self.process()
        self.assertEqual((code, report), (1, {'ok': False, 'failure_code': 'MemoryIdempotencyConflict'}))
        self.assertEqual(self.snapshot(), before)

    def test_same_strategy_real_process_retry_reuses_record_and_advances_existing_cursor(self):
        self.commit_without_cursor(old_strategy=False)
        before = self.snapshot()
        code, report = self.process()
        self.assertEqual((code, report['status']), (0, 'FLUSHED'))
        after = self.snapshot()
        self.assertEqual({key: value for key, value in after.items() if key != 'cursor'},
                         {key: value for key, value in before.items() if key != 'cursor'})
        self.assertIn(report['memory_id'], {row[0] for row in before['records']})
        self.assertEqual(json.loads(after['cursor'])['characters'][self.profile.name]['flushed'], 21)
        code, report = self.process()
        self.assertEqual((code, report['status']), (0, 'NO_PENDING_TURNS'))
        self.assertEqual(self.snapshot(), after)


if __name__ == '__main__':
    unittest.main()
