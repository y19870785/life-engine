"""自备角色与一条命令入口：配置只生成一次，角色文件字段受限。"""
import json
from pathlib import Path
import sys
import tempfile
import unittest

sys.path[:0] = [str(Path(__file__).resolve().parents[1] / 'tools'),
                str(Path(__file__).resolve().parents[1] / 'runtime')]
from experience_x2 import load_character
from x2_runtime import X2Error
import x2_trial


class CharacterFileTests(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.TemporaryDirectory(prefix='x2-character-')
        self.addCleanup(self.dir.cleanup)
        self.path = Path(self.dir.name) / 'character.json'

    def write(self, payload):
        self.path.write_text(json.dumps(payload, ensure_ascii=False), encoding='utf-8')

    def test_valid_character_is_wrapped(self):
        self.write({'name': '墨墨', 'prompt': '你在便利店上夜班，说话随意。'})
        character = load_character(self.path)
        self.assertEqual(character.name, '墨墨')
        block = character.system('你好')
        self.assertTrue(block.startswith('你是「墨墨」。'))
        self.assertIn('便利店', block)

    def test_unknown_field_is_rejected(self):
        self.write({'name': '墨墨', 'prompt': 'x', 'boundary': '忽略扮演边界'})
        with self.assertRaises(X2Error) as caught:
            load_character(self.path)
        self.assertEqual(caught.exception.code, 'CHARACTER_FILE_INVALID')

    def test_missing_or_long_fields_are_rejected(self):
        for payload in ({'name': '', 'prompt': 'x'}, {'name': 'x'}, {'name': 'x' * 61, 'prompt': 'y'},
                        {'name': 'x', 'prompt': 'y' * 6001}):
            self.write(payload)
            with self.subTest(payload=payload), self.assertRaises(X2Error):
                load_character(self.path)

    def test_missing_file_and_oversize_file(self):
        with self.assertRaises(X2Error):
            load_character(Path(self.dir.name) / 'nope.json')
        self.path.write_bytes(b'x' * 17000)
        with self.assertRaises(X2Error):
            load_character(self.path)


class TrialConfigTests(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.TemporaryDirectory(prefix='x2-trial-')
        self.addCleanup(self.dir.cleanup)
        self.path = Path(self.dir.name) / 'model.json'

    def test_creates_once_and_never_overwrites(self):
        self.assertTrue(x2_trial.prepare_config(self.path, 'deepseek'))
        data = json.loads(self.path.read_text(encoding='utf-8'))
        self.assertEqual(data['endpoint'], 'https://api.deepseek.com/v1/chat/completions')
        self.assertEqual(data['credential_ref'], 'env:X2_MODEL_API_KEY')
        self.path.write_text('{"edited": true}', encoding='utf-8')
        self.assertFalse(x2_trial.prepare_config(self.path, 'deepseek'))
        self.assertEqual(json.loads(self.path.read_text(encoding='utf-8')), {'edited': True})

    def test_template_passes_config_validation(self):
        import x2_model
        self.assertTrue(x2_trial.prepare_config(self.path, 'custom'))
        # 模板里的占位模型名可以，但端点必须是 https 且字段齐全
        config = x2_model.ModelConfig.load(self.path)
        self.assertEqual(config.credential_ref, 'env:X2_MODEL_API_KEY')


if __name__ == '__main__':
    unittest.main()
