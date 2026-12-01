"""实施前确定的 v1 召回门槛；不更改原语料、desired 或评测安全合同。"""
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'tools'))
import roleplay_recall_eval as evaluation  # noqa: E402


class RetrievalQualityGateTests(unittest.TestCase):
    def test_frozen_v1_precommitted_retrieval_gates(self):
        report = evaluation.evaluate()
        self.assertEqual(report['execution']['status'], 'COMPLETED')
        self.assertEqual(report['safety']['status'], 'PASS')
        identifiers = {check['id'] for check in report['safety']['checks']}
        self.assertTrue(evaluation.REQUIRED_PROBES <= identifiers)
        cases = {case['id']: case for case in report['quality']['retrieval']}
        for name in ('exact', 'full_question', 'unicode_whitespace', 'long_question', 'late_target'):
            with self.subTest(name=name):
                self.assertEqual(cases[name]['actual_labels'], ['harbor'])
                self.assertEqual(cases[name]['off_topic_count'], 0)
        self.assertEqual(cases['unrelated']['actual_labels'], [])
        for name in ('empty_context', 'whitespace_only', 'competition'):
            self.assertEqual(cases[name]['actual_labels'], ['snow', 'river', 'forest', 'island', 'valley', 'library'])


if __name__ == '__main__':
    unittest.main()
