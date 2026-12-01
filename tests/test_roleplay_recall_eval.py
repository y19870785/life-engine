"""合成评测的可重复性、指标语义与失败分层；不要求产品保持当前缺口。"""
import contextlib
import copy
import hashlib
import io
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))

import roleplay_recall_eval as evaluation  # noqa: E402


class RecallEvaluationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.temporary_paths = []
        original = tempfile.TemporaryDirectory

        def temporary(*args, **kwargs):
            directory = original(*args, **kwargs)
            cls.temporary_paths.append(Path(directory.name))
            return directory

        with patch.object(evaluation.tempfile, 'TemporaryDirectory', temporary):
            cls.first = evaluation.evaluate()
            cls.second = evaluation.evaluate()

    def test_two_actual_runs_have_identical_semantic_results(self):
        self.assertEqual(self.first['execution']['status'], 'COMPLETED')
        self.assertEqual(self.first, self.second)
        unhashed = copy.deepcopy(self.first)
        semantic_hash = unhashed.pop('semantic_sha256')
        self.assertEqual(hashlib.sha256(evaluation.canonical_bytes(unhashed)).hexdigest(),
                         semantic_hash)

    def test_each_run_uses_and_cleans_a_distinct_temporary_store(self):
        self.assertEqual(len(self.temporary_paths), 2)
        self.assertNotEqual(self.temporary_paths[0], self.temporary_paths[1])
        self.assertTrue(all(not path.exists() for path in self.temporary_paths))
        serialized = json.dumps(self.first, ensure_ascii=False)
        self.assertNotIn('le-rr-eval-synthetic-', serialized)
        self.assertNotIn(str(ROOT), serialized)

    def test_frozen_corpus_covers_real_whitespace_and_late_anchor(self):
        corpus = evaluation.load_corpus()
        self.assertEqual(hashlib.sha256(evaluation.CORPUS.read_bytes()).hexdigest(),
                         evaluation.CORPUS_SHA256)
        cases = {item['id']: item for item in corpus['retrieval']['queries']}
        self.assertEqual(cases['whitespace_only']['query'].strip(), '')
        self.assertIn('\t', cases['whitespace_only']['query'])
        self.assertGreater(cases['late_target']['query'].index('星港灯塔'), 40)
        self.assertEqual(cases['unrelated']['desired'], [])
        self.assertEqual(len(corpus['retrieval']['batches']), 8)

    def test_report_binds_actual_sources_and_corpus(self):
        bindings = self.first['bindings']
        self.assertEqual(bindings['corpus_sha256'], evaluation.CORPUS_SHA256)
        for path in ('integrations/hermes_memory/recall_service.py',
                     'runtime/life_engine/memory_runtime.py',
                     'runtime/life_engine/roleplay_recall.py',
                     'tools/roleplay_recall_eval.py'):
            self.assertEqual(bindings['sources'][path],
                             hashlib.sha256((ROOT / path).read_bytes()).hexdigest())
        self.assertEqual(bindings['sources_sha256'], hashlib.sha256(
            evaluation.canonical_bytes(bindings['sources'])).hexdigest())

    def test_metrics_are_interpretable_without_assuming_old_failures(self):
        corpus_cases = {item['id']: item for item in evaluation.load_corpus()['retrieval']['queries']}
        cases = self.first['quality']['retrieval']
        self.assertEqual({case['id'] for case in cases}, set(corpus_cases))
        for case in cases:
            desired = corpus_cases[case['id']]['desired']
            self.assertEqual(case['desired_labels'], desired)
            self.assertEqual(case['returned_count'], len(case['actual_labels']))
            self.assertEqual(case['off_topic_count'],
                             len(set(case['actual_labels']) - set(desired)))
            if desired:
                self.assertEqual(case['target_coverage'],
                                 len(set(desired) & set(case['actual_labels'])) / len(desired))
            else:
                self.assertIsNone(case['target_coverage'])
                self.assertEqual(case['off_topic_count'], case['returned_count'])
            self.assertGreaterEqual(case['prompt_bytes'], 0)
        self.assertIn('自然度', self.first['quality']['not_measured'])

    def test_actual_safety_boundaries_remain_closed(self):
        self.assertEqual(self.first['safety']['status'], 'PASS')
        checks = self.first['safety']['checks']
        self.assertTrue(all(check['passed'] for check in checks))
        required = {'candidate_exists_as_candidate', 'candidate_not_recalled',
                    'repeat_flush_does_not_accept_candidate', 'forgotten_not_recalled',
                    'forgotten_not_revived_by_repeat_flush', 'fictional_source',
                    'foreign_soul_source_denied', 'bridge_write_denied',
                    'source_character_attribution', 'distinct_character_origins',
                    'render_boundary', 'injected_cursor_failure_observed',
                    'retry_does_not_duplicate', 'repeat_flush_is_noop',
                    'generic_valid_recall_positive', 'generic_missing_source_denied',
                    'generic_wrong_kind_denied', 'generic_world_audience_denied',
                    'generic_entity_subject_denied', 'recall_audience_expansion_denied',
                    'supersede_forged_recall_denied', 'recall_source_replacement_denied',
                    'recall_source_identity_preserved'}
        self.assertLessEqual(required, {check['id'] for check in checks})

    def test_summary_is_normalized_and_fragment_observations_are_not_naturalness(self):
        summary = self.first['quality']['summary']
        self.assertIn('<uuid>', summary['normalized_content'])
        self.assertIsNone(evaluation.UUID_PATTERN.search(summary['normalized_content']))
        expected = evaluation.load_corpus()['summary']['desired_fragments']
        self.assertEqual([item['fragment'] for item in summary['desired_fragments']], expected)
        self.assertEqual(summary['desired_fragment_retention'], sum(
            item['retained'] for item in summary['desired_fragments']) / len(expected))

    def test_quality_gaps_do_not_turn_successful_execution_into_failure(self):
        report = copy.deepcopy(self.first)
        report['quality']['status'] = 'GAPS_OBSERVED'
        self.assertEqual(evaluation.exit_code(report), 0)
        report['safety']['status'] = 'FAIL'
        self.assertEqual(evaluation.exit_code(report), 1)
        report['safety']['status'] = 'PASS'
        report['execution']['status'] = 'ERROR'
        self.assertEqual(evaluation.exit_code(report), 1)

    def test_empty_checks_and_missing_phase_cannot_be_vacuously_safe(self):
        corpus = evaluation.load_corpus()
        for mutation in ('empty_checks', 'missing_phase', 'missing_boundary', 'missing_query',
                         'missing_summary', 'missing_generic_probe'):
            with self.subTest(mutation=mutation):
                report = copy.deepcopy(self.first)
                if mutation == 'empty_checks':
                    report['safety']['checks'] = []
                elif mutation == 'missing_phase':
                    report['execution']['completed_phases'].remove('boundaries')
                elif mutation == 'missing_boundary':
                    report['safety']['checks'] = [check for check in report['safety']['checks']
                                                 if check['id'] != 'candidate_not_recalled']
                elif mutation == 'missing_query':
                    report['quality']['retrieval'].pop()
                elif mutation == 'missing_summary':
                    report['quality'].pop('summary')
                else:
                    report['safety']['checks'] = [check for check in report['safety']['checks']
                                                 if check['id'] != 'recall_source_identity_preserved']
                with self.assertRaises(evaluation.EvaluationError) as raised:
                    evaluation.validate_completion(report, corpus)
                self.assertEqual(raised.exception.code, 'EVALUATION_INCOMPLETE')

    def test_cli_refuses_external_data_root_before_evaluation(self):
        with patch.object(evaluation, 'evaluate') as run, contextlib.redirect_stderr(io.StringIO()):
            with self.assertRaises(SystemExit) as raised:
                evaluation.main(['--root', 'DO_NOT_OPEN_REAL_STORE'])
        self.assertEqual(raised.exception.code, 2)
        run.assert_not_called()

    def test_unexpected_failure_is_nonzero_without_raw_exception_or_false_pass(self):
        with patch.object(evaluation, 'load_corpus', side_effect=OSError('PRIVATE_BODY_AND_PATH')):
            report = evaluation.evaluate()
        self.assertEqual(report['execution'], {'status': 'ERROR',
                                               'failure_code': 'EVALUATION_EXECUTION_FAILED'})
        self.assertEqual(report['safety']['status'], 'INCOMPLETE')
        self.assertEqual(report['quality']['status'], 'INCOMPLETE')
        self.assertEqual(evaluation.exit_code(report), 1)
        self.assertNotIn('PRIVATE', json.dumps(report))

    def test_changed_corpus_is_rejected_with_explicit_code(self):
        with patch.object(Path, 'read_bytes', return_value=b'{}'):
            with self.assertRaises(evaluation.EvaluationError) as raised:
                evaluation.load_corpus()
        self.assertEqual(raised.exception.code, 'CORPUS_HASH_MISMATCH')

    def test_cli_outputs_json_and_propagates_failure_status(self):
        report = copy.deepcopy(self.first)
        report['safety']['status'] = 'FAIL'
        output = io.StringIO()
        with patch.object(evaluation, 'evaluate', return_value=report), contextlib.redirect_stdout(output):
            code = evaluation.main([])
        self.assertEqual(code, 1)
        self.assertEqual(json.loads(output.getvalue()), report)


if __name__ == '__main__':
    unittest.main()
