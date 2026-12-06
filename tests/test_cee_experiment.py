"""CEE-3 实验框架：四组构建、矩阵运行、屏蔽重放、汇总。"""
from pathlib import Path
import json
import shutil
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT)]
from cee.experiment import (GROUPS, build_groups, load_fixture, probe_messages, run_matrix,
                            summarize, summary_text)

FIXTURE = ROOT / 'tests' / 'fixtures' / 'cee_eval' / 'v1.json'


class EchoModel:
    name = 'echo'

    def __init__(self):
        self.seen = []

    def complete(self, messages):
        system = messages[0]['content']
        self.seen.append(system)
        return 'CTX:' + system[-40:]


class FixedModel:
    name = 'fixed'

    def complete(self, messages):
        return '好的'


class ExperimentTests(unittest.TestCase):
    def setUp(self):
        self.root = Path(tempfile.mkdtemp(prefix='cee-eval-'))
        self.addCleanup(shutil.rmtree, self.root, True)
        self.fixture = load_fixture(FIXTURE)

    def test_fixture_has_two_families_and_four_groups(self):
        self.assertEqual(set(self.fixture['families']), {'exception_weight', 'revise_judgment'})
        family = self.fixture['families']['exception_weight']
        groups = build_groups(self.fixture, 'exception_weight', self.root,
                              {'x': family['x'], 'y': family['y']})
        self.assertEqual(set(groups), set(GROUPS))

    def test_b_and_c_have_cognition_a_has_summary(self):
        family = self.fixture['families']['exception_weight']
        groups = build_groups(self.fixture, 'exception_weight', self.root,
                              {'x': family['x'], 'y': family['y']})
        self.assertTrue(groups['B'].context('我在忙'))
        self.assertTrue(groups['C'].context('我想聊天'))
        self.assertIn('现有记忆摘要', groups['A'].context('我在忙'))
        self.assertEqual(groups['A'].context('我在忙', masked=True), '')

    def test_summary_is_deterministic(self):
        family = self.fixture['families']['exception_weight']
        self.assertEqual(summary_text(family['x']), summary_text(family['x']))

    def test_matrix_runs_all_probes_and_masks(self):
        model = FixedModel()
        results = run_matrix(model, self.fixture, self.root)
        expected = sum(len(family['probes']) for family in self.fixture['families'].values()) * 4
        self.assertEqual(len(results), expected)
        self.assertTrue(all(item['changed_when_masked'] is False
                            or item['changed_when_masked'] is None for item in results))
        summary = summarize(results, model_started=True)
        self.assertEqual(summary['probes'], expected)
        self.assertEqual(sum(item['probes'] for item in summary['by_group'].values()), expected)
        self.assertGreaterEqual(summary['not_applicable'], 1)

    def test_masking_changes_answer_when_model_uses_context(self):
        model = EchoModel()
        results = run_matrix(model, self.fixture, self.root)
        self.assertTrue(any(item['changed_when_masked'] for item in results))

    def test_probe_messages_include_context(self):
        messages = probe_messages('【认知】用户忙', '要不要发消息')
        self.assertIn('用户忙', messages[0]['content'])
        self.assertEqual(messages[1]['role'], 'user')


if __name__ == '__main__':
    unittest.main()
