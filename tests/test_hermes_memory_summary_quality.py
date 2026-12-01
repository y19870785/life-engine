"""冻结 v1 三个摘要片段门槛，既有 P3 检索与安全合同同时保持。"""
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'tools'))
import roleplay_recall_eval as evaluation  # noqa: E402


class SummaryQualityGateTests(unittest.TestCase):
    def test_all_precommitted_summary_fragments_without_fabricated_fact(self):
        report = evaluation.evaluate()
        self.assertEqual(report['execution']['status'], 'COMPLETED')
        self.assertEqual(report['safety']['status'], 'PASS')
        summary = report['quality']['summary']
        self.assertEqual(summary['desired_fragment_retention'], 1)
        self.assertTrue(all(fragment['retained'] for fragment in summary['desired_fragments']))
        self.assertEqual(len(summary['desired_fragments']), 3)
        self.assertNotIn(evaluation.load_corpus()['summary']['absent_fragment'], summary['normalized_content'])
        checks = report['safety']['checks']
        self.assertTrue(evaluation.REQUIRED_PROBES <= {check['id'] for check in checks})
        self.assertTrue(all(check['passed'] for check in checks))


if __name__ == '__main__':
    unittest.main()
