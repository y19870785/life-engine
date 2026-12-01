"""损坏游标只在临时合成 store 复现；拒绝不能写 Soul 或改原始游标。"""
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
sys.path.insert(0, str(ROOT / 'runtime'))
sys.path.insert(0, str(ROOT / 'integrations' / 'hermes_memory'))
sys.path.insert(0, str(ROOT / 'tools'))
from recall_service import RecallCursorError, RecallService  # noqa: E402
import hermes_memory_flush as cli  # noqa: E402


class FlushCursorTests(unittest.TestCase):
    @contextlib.contextmanager
    def store(self):
        with tempfile.TemporaryDirectory(prefix='le-cursor-synthetic-') as directory:
            base = Path(directory)
            profile = base / 'synthetic-profile'
            profile.mkdir()
            service = RecallService(ROOT / 'runtime', base / 'store', profile, '合成角色')
            service.remember_turn('user', '第一批已登记的合成经历')
            service.flush_recall()
            service.remember_turn('assistant', '第二批待登记的合成经历')
            yield service

    def invalid_documents(self, key):
        yield 'bad-json', b'{PRIVATE_SYNTHETIC'
        yield 'bad-utf8', b'\xff'
        for value in (None, [], 1, 'PRIVATE_SYNTHETIC', {},
                      {'flushed': 1}, {'characters': None}, {'characters': []},
                      {'characters': {key: None}}, {'characters': {key: []}},
                      {'characters': {key: {}}}):
            yield repr(value), json.dumps(value).encode('utf-8')
        for value in (-1, True, False, '1', 1.0, None, 3, 10**80):
            yield f'flushed={value!r}', json.dumps(
                {'characters': {key: {'flushed': value}}}).encode('utf-8')

    def snapshot(self, service):
        result = service._memory.scan_owner_memory(service._soul_owner)
        # query version 绑定 runtime generation；跨进程验证使用持久集合 revision。
        return result.records, service._memory.collection_revision(service._soul_owner)

    def test_invalid_cursor_service_rejects_without_any_write(self):
        with self.store() as service:
            path = service.root / 'flush.json'
            before = self.snapshot(service)
            for label, raw in self.invalid_documents(service.character_key):
                with self.subTest(label=label):
                    path.write_bytes(raw)
                    with self.assertRaises(RecallCursorError) as raised:
                        service.flush_recall()
                    self.assertEqual(getattr(raised.exception, 'code', None), 'CURSOR_INVALID')
                    self.assertEqual(path.read_bytes(), raw)
                    self.assertEqual(self.snapshot(service), before)

    def test_invalid_cursor_cli_is_explicit_and_private(self):
        with self.store() as service:
            path = service.root / 'flush.json'
            before = self.snapshot(service)
            for label, raw in self.invalid_documents(service.character_key):
                with self.subTest(label=label):
                    path.write_bytes(raw)
                    output = io.StringIO()
                    with patch.object(cli, 'existing_service', return_value=service), contextlib.redirect_stdout(output):
                        code = cli.main(['--root', str(service.root), '--profile-home', str(service.profile_home)])
                    self.assertEqual(code, 1)
                    self.assertEqual(json.loads(output.getvalue()),
                                     {'ok': False, 'failure_code': 'CURSOR_INVALID'})
                    self.assertNotIn('PRIVATE_SYNTHETIC', output.getvalue())
                    self.assertEqual(path.read_bytes(), raw)
                    self.assertEqual(self.snapshot(service), before)

    def test_missing_file_with_new_character_starts_normally(self):
        with tempfile.TemporaryDirectory(prefix='le-new-cursor-synthetic-') as directory:
            base = Path(directory)
            service = RecallService(ROOT / 'runtime', base / 'store', base / 'profile', '新角色')
            service.remember_turn('user', '首次经历')
            self.assertFalse((service.root / 'flush.json').exists())
            self.assertIsNotNone(service.flush_recall())
            self.assertIsNone(service.flush_recall())

    def test_empty_world_without_cursor_returns_none_without_file(self):
        with tempfile.TemporaryDirectory(prefix='le-empty-cursor-synthetic-') as directory:
            base = Path(directory)
            service = RecallService(ROOT / 'runtime', base / 'store', base / 'profile', '新角色')
            service.ensure()
            self.assertIsNone(service.flush_recall())
            self.assertFalse((service.root / 'flush.json').exists())

    def test_real_cli_process_rejects_corruption_without_soul_or_cursor_write(self):
        for raw in (b'\xff', b'{PRIVATE_SYNTHETIC',
                    b'{"characters":{"synthetic-profile":{"flushed":3}}}'):
            with self.subTest(raw=raw), self.store() as service:
                path = service.root / 'flush.json'
                path.write_bytes(raw)
                before = self.snapshot(service)
                process = subprocess.run(
                    [sys.executable, '-X', 'utf8', '-B', str(ROOT / 'tools/hermes_memory_flush.py'),
                     '--root', str(service.root), '--profile-home', str(service.profile_home), '--accept'],
                    capture_output=True, text=True, encoding='utf-8', timeout=30)
                self.assertEqual(process.returncode, 1, process.stderr)
                self.assertEqual(json.loads(process.stdout), {'ok': False, 'failure_code': 'CURSOR_INVALID'})
                self.assertEqual(process.stderr, '')
                self.assertEqual(path.read_bytes(), raw)
                reopened = RecallService(ROOT / 'runtime', service.root, service.profile_home, '合成角色')
                reopened.ensure()
                self.assertEqual(self.snapshot(reopened), before)

    def test_missing_character_starts_and_preserves_other_entries(self):
        with self.store() as service:
            path = service.root / 'flush.json'
            other = {'flushed': '未解释的其他角色字段', 'extra': [1, None]}
            document = {'characters': {'other': other}, 'extra': {'preserve': True}}
            path.write_text(json.dumps(document), encoding='utf-8')
            # 此场景模拟新角色无游标；独立身份空间避免与旧登记身份重放冲突。
            new = RecallService(ROOT / 'runtime', service.root, service.profile_home,
                                '新角色', character_key='new-character')
            new.remember_turn('user', '新角色首次经历')
            self.assertIsNotNone(new.flush_recall())
            after = json.loads(path.read_text(encoding='utf-8'))
            self.assertEqual(after['characters']['other'], other)
            self.assertEqual(after['extra'], document['extra'])
            self.assertEqual(after['characters']['new-character']['flushed'], 1)

    def test_exact_length_returns_none_and_preserves_bytes(self):
        with self.store() as service:
            path = service.root / 'flush.json'
            raw = json.dumps({'characters': {service.character_key: {'flushed': 2}}}, indent=4).encode()
            path.write_bytes(raw)
            before = self.snapshot(service)
            self.assertIsNone(service.flush_recall())
            self.assertEqual(path.read_bytes(), raw)
            self.assertEqual(self.snapshot(service), before)

    def test_zero_is_valid_and_current_extra_fields_preserved(self):
        with tempfile.TemporaryDirectory(prefix='le-zero-cursor-synthetic-') as directory:
            base = Path(directory)
            service = RecallService(ROOT / 'runtime', base / 'store', base / 'profile', '合成')
            service.remember_turn('user', '首次经历')
            path = service.root / 'flush.json'
            path.write_text(json.dumps({'characters': {service.character_key: {'flushed': 0, 'extra': 7}}}), encoding='utf-8')
            self.assertIsNotNone(service.flush_recall())
            self.assertEqual(json.loads(path.read_text())['characters'][service.character_key],
                             {'flushed': 1, 'extra': 7})

    def test_cursor_read_io_failure_is_not_a_missing_file(self):
        with self.store() as service:
            path = service.root / 'flush.json'
            raw = path.read_bytes()
            before = self.snapshot(service)
            original = Path.read_text

            def fail_read(target, *args, **kwargs):
                if target == path:
                    raise PermissionError('PRIVATE_SYNTHETIC_IO')
                return original(target, *args, **kwargs)

            with patch.object(Path, 'read_text', fail_read):
                with self.assertRaises(PermissionError):
                    service.flush_recall()
            self.assertEqual(path.read_bytes(), raw)
            self.assertEqual(self.snapshot(service), before)


if __name__ == '__main__':
    unittest.main()
