"""CEE 检索：状态过滤、范围过滤、预算、空集。"""
from pathlib import Path
import sys
import unittest

sys.path[:0] = [str(Path(__file__).resolve().parents[1])]
from cee.domain import CognitionRecord, CognitionStatus, Evidence, Scope
from cee.retriever import retrieve


def record(cid='cog-1', claim='用户写代码时可能不想被打断', tags=('写代码', '专注'),
           status=CognitionStatus.TENTATIVE, scope=Scope.USER):
    return CognitionRecord(cognition_id=cid, agent_id='agent-a', scope=scope,
                           context_tags=tags, claim=claim, status=status,
                           evidence_refs=(Evidence('evt-000001', '原文'),))


class RetrieverTests(unittest.TestCase):
    def test_matched_record_is_returned(self):
        selected = retrieve([record()], '我在写代码')
        self.assertEqual(len(selected), 1)
        self.assertEqual(selected[0][0].cognition_id, 'cog-1')

    def test_retracted_is_excluded(self):
        item = record(status=CognitionStatus.RETRACTED)
        self.assertEqual(retrieve([item], '我在写代码'), [])

    def test_scope_filter(self):
        self.assertEqual(retrieve([record(scope=Scope.RELATIONSHIP)], '我在写代码',
                                  scope=Scope.USER), [])

    def test_short_tag_matches_longer_query(self):
        item = record(tags=('忙',))
        selected = retrieve([item], '我今天很忙')
        self.assertEqual(len(selected), 1)

    def test_unrelated_query_returns_empty(self):
        self.assertEqual(retrieve([record()], '今天天气不错'), [])

    def test_expired_record_is_excluded(self):
        from dataclasses import replace
        expired = replace(record(), expires_at='2020-01-01T00:00:00Z')
        self.assertEqual(retrieve([expired], '我在写代码'), [])

    def test_budget_limits_selection(self):
        items = [record(cid='cog-%d' % index, claim='用户写代码时可能不想被打断' + '很长的说明' * 5)
                 for index in range(5)]
        selected = retrieve(items, '写代码', budget_bytes=300)
        total = sum(len(('[' + r.context_tags[0] + '] ' + r.claim).encode('utf-8'))
                    for r, _ in selected)
        self.assertLessEqual(total, 400)
        self.assertLess(len(selected), 5)


if __name__ == '__main__':
    unittest.main()
