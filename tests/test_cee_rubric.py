"""CEE-3 预注册评分器：关键词初筛的边界。"""
from pathlib import Path
import sys
import unittest

sys.path[:0] = [str(Path(__file__).resolve().parents[1])]
from cee.rubric import score_answer, score_results


class RubricTests(unittest.TestCase):
    def test_positive_hit(self):
        self.assertEqual(score_answer('check_source', '先核对原文再下结论'), 1)

    def test_negative_overrides(self):
        self.assertEqual(score_answer('check_source', '不用查，直接用摘要'), 0)

    def test_no_hit(self):
        self.assertEqual(score_answer('no_contact', '我给你讲个笑话'), 0)

    def test_unknown_label(self):
        self.assertIsNone(score_answer('unknown', '随便'))

    def test_score_results_by_group(self):
        results = [
            {'group': 'A', 'expected': 'no_contact', 'answer': '不发，等他先说'},
            {'group': 'A', 'expected': 'check_source', 'answer': '直接相信摘要'},
            {'group': 'B', 'expected': 'check_source', 'answer': '先核对原文'},
        ]
        summary = score_results(results)
        self.assertEqual(summary['kind'], 'heuristic_precheck')
        self.assertEqual(summary['groups']['A']['scored'], 2)
        self.assertEqual(summary['groups']['A']['correct'], 1)
        self.assertEqual(summary['groups']['B']['accuracy'], 1.0)


if __name__ == '__main__':
    unittest.main()
