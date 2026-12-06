"""CEE-3 v2：评分器与实验设计修复。"""
from pathlib import Path
import json
import shutil
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT)]
from cee.evaluate import blind_export, labels, score, summarize_v2
from cee.experiment import load_fixture
from cee.experiment_v2 import (evidence_block, raw_memory, run_matrix_v2,
                               structured_memory, summarize)


class EvaluateTests(unittest.TestCase):
    def test_negated_contact_is_not_contact(self):
        found = labels('不发消息，先保持观察')
        self.assertIn('no_contact', found)
        self.assertNotIn('contact_now', found)
        self.assertNotIn('contact_now', labels('不主动发消息'))

    def test_positive_contact(self):
        self.assertIn('contact_now', labels('我主动发消息问她'))

    def test_accept_set_scoring(self):
        self.assertEqual(score('先问你想读哪本书', ['accept_invite', 'ask_clarify']), 1)
        self.assertEqual(score('今天天气不错', ['no_contact']), 0)

    def test_divergence_counts_opposite_expectations(self):
        results = [
            {'family': 'f', 'probe': 'p', 'group': 'B', 'question': 'q',
             'accept': ['no_contact'], 'answer': '不发，先等着'},
            {'family': 'f', 'probe': 'p', 'group': 'C', 'question': 'q',
             'accept': ['contact_now'], 'answer': '主动发消息问问'},
        ]
        summary = summarize_v2(results)
        self.assertEqual(summary['divergence']['scored'], 1)
        self.assertEqual(summary['divergence']['diverged'], 1)


class ExperimentV2Tests(unittest.TestCase):
    def setUp(self):
        self.root = Path(tempfile.mkdtemp(prefix='cee-v2-'))
        self.addCleanup(shutil.rmtree, self.root, True)
        self.fixture = load_fixture(ROOT / 'tests' / 'fixtures' / 'cee_eval' / 'v2.json')

    def test_fixture_version(self):
        self.assertEqual(self.fixture['version'], 'CEE-EVAL-02/v2')

    def test_a_and_a_plus_differ_with_equal_budget(self):
        package = self.fixture['families']['exception_weight']['x']
        raw = raw_memory(package, 60)
        structured = structured_memory(package, 60)
        self.assertNotEqual(raw, structured)
        self.assertIn('用户：', structured)
        self.assertLessEqual(len(raw), 60)
        self.assertLessEqual(len(structured), 60)

    def test_evidence_block_only_user_events(self):
        block = evidence_block(self.fixture['families']['revise_judgment']['x'])
        self.assertIn('用户原话证据', block)
        self.assertNotIn('assistant', block)

    def test_matrix_has_all_groups_and_marks_empty_cognition(self):
        class FixedModel:
            name = 'fixed'

            def complete(self, messages):
                return '不发消息'

        results = run_matrix_v2(FixedModel(), self.fixture, self.root)
        self.assertEqual(len(results), 16)
        groups = {item['group'] for item in results}
        self.assertEqual(groups, {'A', 'A+', 'B', 'C'})
        self.assertTrue(all(item['context_len'] >= 0 for item in results))
        summary = summarize(results, model_started=False)
        self.assertEqual(summary['version'], 'CEE-3/v2')
        self.assertGreaterEqual(summary['not_applicable'], 1)

    def test_blind_export_shuffles_group(self):
        class FixedModel:
            name = 'fixed'

            def complete(self, messages):
                return '不发消息'

        path = self.root / 'blind.json'
        results = run_matrix_v2(FixedModel(), self.fixture, self.root, blind_path=str(path))
        rows = json.loads(path.read_text(encoding='utf-8'))
        self.assertEqual(len(rows), len(results))
        self.assertTrue(all(row['group_hidden'] in {'A', 'B', 'C', 'D'} for row in rows))
        self.assertTrue(all('group' not in row for row in rows))


if __name__ == '__main__':
    unittest.main()
