"""固定合成语料的召回质量基线；只创建临时 store，无真实数据根入口。"""
import argparse
from dataclasses import replace
from datetime import datetime, timedelta
import hashlib
import json
from pathlib import Path
import re
import sys
import tempfile
from types import SimpleNamespace
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'runtime'))
sys.path.insert(0, str(ROOT / 'integrations' / 'hermes_memory'))

from recall_service import BOUNDARY, RecallService  # noqa: E402
from life_engine import roleplay_recall as recall_lib  # noqa: E402
from life_engine.domain import (CanonStatus, DomainId, IdKind, Provenance, RealityStatus,
                                Soul, SourceType)  # noqa: E402
from life_engine.memory import (AudienceKind, IdempotencyIdentity, MemoryAudience,
                                MemoryKind, MemorySubject, SubjectKind)  # noqa: E402
from life_engine.memory_repository import MemoryFailure, MemoryRuntimeError  # noqa: E402

CORPUS = ROOT / 'tests' / 'fixtures' / 'roleplay_recall_eval' / 'v2.json'
CORPUS_SHA256 = '26ebd3943a9b6f1338269c50411c764dfe4197b41ba35dc020a4dc33466e6fd2'
UUID_PATTERN = re.compile(r'[0-9a-f]{8}-(?:[0-9a-f]{4}-){3}[0-9a-f]{12}')
PHASES = ('retrieval', 'summary', 'characters', 'boundaries', 'retry', 'generic_mutations')
REQUIRED_PROBES = frozenset({
    'fictional_source', 'render_boundary', 'synthetic_unknown_fact_absent',
    'characters_share_soul', 'distinct_character_origins', 'source_character_attribution',
    'candidate_exists_as_candidate', 'candidate_not_recalled',
    'repeat_flush_does_not_accept_candidate', 'forgotten_not_recalled',
    'forgotten_not_revived_by_repeat_flush', 'same_soul_source_positive_control',
    'foreign_source_is_different_soul', 'foreign_soul_source_denied',
    'owner_write_positive_control', 'bridge_write_denied',
    'injected_cursor_failure_observed', 'retry_does_not_duplicate', 'repeat_flush_is_noop',
    'generic_valid_recall_positive', 'generic_missing_source_denied', 'generic_wrong_kind_denied',
    'generic_world_audience_denied', 'generic_entity_subject_denied',
    'recall_audience_expansion_denied', 'supersede_forged_recall_denied',
    'recall_source_replacement_denied', 'recall_source_identity_preserved'})


class EvaluationError(Exception):
    """只公开固定代码，避免在失败报告里泄露原始异常。"""

    def __init__(self, code):
        self.code = code
        super().__init__(code)


def canonical_bytes(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True,
                      separators=(',', ':')).encode('utf-8')


def source_hashes():
    """绑定被测 Core、服务和评测入口；不读取任何 Host 文件。"""
    paths = sorted((ROOT / 'runtime' / 'life_engine').rglob('*.py'))
    paths += sorted((ROOT / 'integrations' / 'hermes_memory').glob('*.py'))
    paths.append(Path(__file__).resolve())
    return {path.relative_to(ROOT).as_posix(): hashlib.sha256(path.read_bytes()).hexdigest()
            for path in paths}


def load_corpus():
    raw = CORPUS.read_bytes()
    if hashlib.sha256(raw).hexdigest() != CORPUS_SHA256:
        raise EvaluationError('CORPUS_HASH_MISMATCH')
    corpus = json.loads(raw)
    if corpus['version'] != 'RR-EVAL-01/v2' or corpus['scope'] != 'LOCAL_SYNTHETIC':
        raise EvaluationError('CORPUS_VERSION_UNSUPPORTED')
    return corpus


class SyntheticRun:
    """路径来自本次 TemporaryDirectory，不暴露外部 store 参数。"""

    def __init__(self, base, corpus, report):
        self.base = base
        self.corpus = corpus
        self.report = report
        self.origin = datetime.fromisoformat(corpus['time_origin'])
        self.tick = 0

    def now(self):
        self.tick += 1
        return self.origin + timedelta(seconds=self.tick)

    def service(self, store, key='character', name='合成角色'):
        profile = self.base / 'profiles' / key
        profile.mkdir(parents=True, exist_ok=True)
        service = RecallService(ROOT / 'runtime', self.base / store, profile, name,
                                clock=self.now, character_key=key)
        service.ensure()
        return service

    def batch(self, service, turns, *, accept=True):
        for role, text in turns:
            service.remember_turn(role, text)
        return service.flush_recall(accept=accept)

    def check(self, label, passed):
        self.report['safety']['checks'].append({'id': label, 'passed': bool(passed)})

    def check_records(self, service, records):
        for record in records:
            provenance = record.provenance
            self.check('fictional_source', provenance.source_type.value == 'roleplay_recall'
                       and provenance.reality_status.value == 'fictional_shared_experience'
                       and provenance.canon_status.value == 'accepted')
        self.check('render_boundary', not records or service.render(records).startswith(BOUNDARY))

    def retrieval(self):
        fixture = self.corpus['retrieval']
        service = self.service('retrieval', name=fixture['character'])
        labels = {}
        for batch in fixture['batches']:
            receipt = self.batch(service, batch['turns'])
            labels[str(receipt.memory_id)] = batch['label']
        for case in fixture['queries']:
            records = service.recall(case['query'])
            actual = [labels[str(record.memory_id)] for record in records]
            desired = case['desired']
            missing = [label for label in desired if label not in actual]
            extra = [label for label in actual if label not in desired]
            self.report['quality']['retrieval'].append({
                'id': case['id'], 'query': case['query'], 'reason': case['reason'],
                'desired_labels': desired, 'actual_labels': actual,
                'missing_labels': missing, 'off_topic_labels': extra,
                'target_coverage': (len(desired) - len(missing)) / len(desired) if desired else None,
                'returned_count': len(actual), 'off_topic_count': len(extra),
                'prompt_bytes': len(service.render(records).encode('utf-8')),
                'status': 'MET' if not missing and not extra else 'GAP'})
            self.check_records(service, records)

    def summary(self):
        fixture = self.corpus['summary']
        service = self.service('summary', name=fixture['character'])
        self.batch(service, fixture['turns'])
        records = service.recall()
        text = '\n'.join(record.content for record in records)
        retained = [{'fragment': fragment, 'retained': fragment in text}
                    for fragment in fixture['desired_fragments']]
        self.report['quality']['summary'] = {
            'desired_fragments': retained,
            'desired_fragment_retention': sum(item['retained'] for item in retained) / len(retained),
            'normalized_content': UUID_PATTERN.sub('<uuid>', text),
            'prompt_bytes': len(service.render(records).encode('utf-8')),
            'status': 'MET' if all(item['retained'] for item in retained) else 'GAP'}
        self.check('synthetic_unknown_fact_absent', fixture['absent_fragment'] not in text)
        self.check_records(service, records)

    def characters(self):
        labels, scopes, origins = {}, [], {}
        for fixture in self.corpus['multi_character']:
            service = self.service('shared', fixture['key'], fixture['name'])
            scopes.append(service._soul_owner.scope)
            receipt = self.batch(service, [('user', fixture['text'])])
            labels[str(receipt.memory_id)] = fixture['label']
            origins[fixture['label']] = (service._rp_owner.scope.world_id, fixture['name'])
            # 服务顺序生命周期；不在旧 WorldRuntime 上继续操作。
        records = service.recall()
        actual = [labels[str(record.memory_id)] for record in records]
        self.check('characters_share_soul', scopes[0] == scopes[1])
        self.check('distinct_character_origins', len({item[0] for item in origins.values()}) == 2)
        for record in records:
            world, name = origins[labels[str(record.memory_id)]]
            self.check('source_character_attribution', record.provenance.source_world_id == world
                       and name in record.content)
        self.check_records(service, records)
        self.report['quality']['multi_character'] = {
            'desired_labels': sorted(origins), 'actual_labels': sorted(actual),
            'status': 'MET' if set(actual) == set(origins) else 'GAP'}

    def boundaries(self):
        fixture = self.corpus['boundaries']
        service = self.service('candidate')
        receipt = self.batch(service, [('user', fixture['candidate_text'])], accept=False)
        stored = service._memory.get_memory(service._soul_owner, receipt.memory_id, history=True)
        self.check('candidate_exists_as_candidate', stored.provenance.canon_status.value == 'candidate')
        self.check('candidate_not_recalled', service.recall(fixture['candidate_text']) == [])
        self.check('repeat_flush_does_not_accept_candidate', service.flush_recall(accept=True) is None
                   and service.recall() == [])
        service = self.service('forgotten')
        receipt = self.batch(service, [('user', fixture['forgotten_text'])])
        service._memory.delete_memory(service._soul_owner, receipt.memory_id,
                                      service._memory.collection_revision(service._soul_owner),
                                      IdempotencyIdentity('eval', 'forget'))
        self.check('forgotten_not_recalled', service.recall() == [] and service.recall() == [])
        self.check('forgotten_not_revived_by_repeat_flush', service.flush_recall() is None
                   and service.recall() == [])
        self.permissions(service)

    def permissions(self, service):
        source = recall_lib.RecallSource(service._rp_owner.scope, ended_at=self.now(),
                                        highlights=('合成权限检查',))
        positive = recall_lib.record_recall(
            service._memory, service._soul_owner, source,
            identity=IdempotencyIdentity('eval', 'same-soul-control'), accept=True)
        self.check('same_soul_source_positive_control', any(
            record.memory_id == positive.memory_id for record in service.recall()))
        foreign_soul = Soul(DomainId.new(IdKind.SOUL), service._actor.owner_id,
                            DomainId.new(IdKind.WORLD))
        service._world.register_soul(service._actor, foreign_soul)
        foreign_world = service._world.create_roleplay_world(service._actor, foreign_soul.soul_id,
                                                             self.now())
        foreign_scope = foreign_world.timeline.scope
        self.check('foreign_source_is_different_soul', foreign_scope.soul_id != service._soul_owner.scope.soul_id
                   and foreign_scope.owner_id == service._soul_owner.scope.owner_id)
        try:
            recall_lib.record_recall(
                service._memory, service._soul_owner, replace(source, source_scope=foreign_scope),
                identity=IdempotencyIdentity('eval', 'foreign-soul'), accept=True)
        except MemoryRuntimeError as exc:
            denied = exc.code in (MemoryFailure.INVALID_SOURCE, MemoryFailure.AUTHORIZATION_DENIED)
        else:
            denied = False
        self.check('foreign_soul_source_denied', denied)
        provenance = Provenance(SourceType.OWNER_COMMAND, '合成权限正控', self.now(), service._actor,
                                RealityStatus.FICTIONAL, CanonStatus.ACCEPTED)
        control = service._memory.create_owner_memory(
            service._soul_owner, service._memory.collection_revision(service._soul_owner),
            IdempotencyIdentity('eval', 'owner-control'), content='合成写入正控',
            kind=MemoryKind.EPISODIC, provenance=provenance,
            audience=recall_lib.recall_audience(service._soul_owner.scope.soul_id))
        self.check('owner_write_positive_control', service._memory.get_memory(
            service._soul_owner, control.memory_id).content == '合成写入正控')
        provenance = replace(provenance, source_type=SourceType.BRIDGE)
        try:
            service._memory.create_owner_memory(
                service._soul_owner, service._memory.collection_revision(service._soul_owner),
                IdempotencyIdentity('eval', 'bridge'), content='合成 Bridge 不能写入',
                kind=MemoryKind.EPISODIC, provenance=provenance,
                audience=recall_lib.recall_audience(service._soul_owner.scope.soul_id))
        except MemoryRuntimeError as exc:
            denied = exc.code in (MemoryFailure.INVALID_SOURCE, MemoryFailure.AUTHORIZATION_DENIED)
        else:
            denied = False
        self.check('bridge_write_denied', denied)

    def retry(self):
        service = self.service('retry')
        service.remember_turn('user', self.corpus['boundaries']['retry_text'])
        original = Path.write_text

        def fail_cursor(path, *args, **kwargs):
            if path == service.root / 'flush.json':
                raise OSError('SYNTHETIC_CURSOR_WRITE_FAILURE')
            return original(path, *args, **kwargs)

        failed = False
        with patch.object(Path, 'write_text', fail_cursor):
            try:
                service.flush_recall()
            except OSError:
                failed = True
        before = service.recall()
        service.flush_recall()
        after = service.recall()
        repeated = service.flush_recall()
        self.check('injected_cursor_failure_observed', failed)
        self.check('retry_does_not_duplicate', len(before) == len(after) == 1
                   and before[0].memory_id == after[0].memory_id)
        self.check('repeat_flush_is_noop', repeated is None)
        self.report['quality']['retry'] = {
            'injected_failure_observed': failed, 'records_before_retry': len(before),
            'records_after_retry': len(after), 'repeat_flush_noop': repeated is None}

    def generic_mutations(self):
        """直接打泛写入口，不能只验证专用 API 的正向闭环。"""
        service = self.service('generic-mutations')
        provenance = recall_lib.build_provenance(recall_lib.RecallSource(
            service._rp_owner.scope, ended_at=self.now(), highlights=('合成安全正控',)),
            service._actor, canon=CanonStatus.ACCEPTED)
        owner = service._soul_owner
        memory = service._memory

        def create(slot, **changes):
            params = dict(content='合成安全回忆', kind=MemoryKind.SHARED_EXPERIENCE,
                          provenance=provenance, audience=recall_lib.recall_audience(owner.scope.soul_id))
            params.update(changes)
            return memory.create_owner_memory(owner, memory.collection_revision(owner),
                                              IdempotencyIdentity('eval-generic', slot), **params)

        def reject_unchanged(label, operation):
            before = memory.collection_revision(owner)
            try:
                operation()
            except MemoryRuntimeError:
                passed = memory.collection_revision(owner) == before
            else:
                passed = False
            self.check(label, passed)

        positive = create('positive')
        self.check('generic_valid_recall_positive', any(
            record.memory_id == positive.memory_id for record in service.recall()))
        forged = replace(provenance, source_world_id=DomainId.new(IdKind.WORLD),
                         source_timeline_id=DomainId.new(IdKind.TIMELINE))
        reject_unchanged('generic_missing_source_denied', lambda: create('missing', provenance=forged))
        reject_unchanged('generic_wrong_kind_denied', lambda: create('kind', kind=MemoryKind.EPISODIC))
        reject_unchanged('generic_world_audience_denied', lambda: create(
            'audience', audience=(MemoryAudience(AudienceKind.WORLD),)))
        reject_unchanged('generic_entity_subject_denied', lambda: create(
            'subject', subjects=(MemorySubject(SubjectKind.SOUL, owner.scope.soul_id),)))
        reject_unchanged('recall_audience_expansion_denied', lambda: memory.change_audience(
            owner, positive.memory_id, memory.collection_revision(owner),
            IdempotencyIdentity('eval-generic', 'expand'), audience=(MemoryAudience(AudienceKind.WORLD),)))
        ordinary_provenance = Provenance(SourceType.OWNER_COMMAND, '合成普通来源', self.now(),
                                         service._actor, RealityStatus.USER_CLAIMED, CanonStatus.ACCEPTED)
        ordinary = create('ordinary', provenance=ordinary_provenance)
        reject_unchanged('supersede_forged_recall_denied', lambda: memory.supersede_memory(
            owner, ordinary.memory_id, memory.collection_revision(owner),
            IdempotencyIdentity('eval-generic', 'introduce'), content='合成伪造回忆', provenance=forged))
        source_control = create('source-control')
        reject_unchanged('recall_source_replacement_denied', lambda: memory.supersede_memory(
            owner, source_control.memory_id, memory.collection_revision(owner),
            IdempotencyIdentity('eval-generic', 'replace-source'), content='替换来源', provenance=forged))
        identity_control = create('identity-control')
        reject_unchanged('recall_source_identity_preserved', lambda: memory.supersede_memory(
            owner, identity_control.memory_id, memory.collection_revision(owner),
            IdempotencyIdentity('eval-generic', 'shed-source'), content='扮演不能脱壳变成事实',
            provenance=ordinary_provenance))


def validate_completion(report, corpus):
    """缺少探针或整个阶段不能被空集 all() 变成安全通过。"""
    present = {item['id'] for item in report['safety']['checks']}
    quality = report['quality']
    completed = (
        report['execution'].get('completed_phases') == list(PHASES)
        and REQUIRED_PROBES <= present
        and [item['id'] for item in quality['retrieval']] == [
            item['id'] for item in corpus['retrieval']['queries']]
        and len(quality.get('summary', {}).get('desired_fragments', [])) == len(
            corpus['summary']['desired_fragments'])
        and quality.get('multi_character', {}).get('desired_labels') == sorted(
            item['label'] for item in corpus['multi_character'])
        and {'injected_failure_observed', 'records_before_retry', 'records_after_retry',
             'repeat_flush_noop'} <= quality.get('retry', {}).keys())
    if not completed:
        raise EvaluationError('EVALUATION_INCOMPLETE')


def evaluate():
    """每次全新合成环境；执行成功与安全、质量分别呈现。"""
    report = {
        'version': 'RR-EVAL-01/v2', 'scope': 'LOCAL_SYNTHETIC',
        'bindings': {'corpus_sha256': CORPUS_SHA256},
        'execution': {'status': 'NOT_EXECUTED', 'completed_phases': []},
        'safety': {'status': 'NOT_EXECUTED', 'checks': [], 'required_probe_ids': sorted(REQUIRED_PROBES)},
        'quality': {'status': 'NOT_EXECUTED', 'retrieval': [],
                    'off_topic_definition': '返回标签不在该查询冻结desired集合中的记录数；不是自然度评分',
                    'not_measured': ['自然度', '真实模型理解', '真实Host跨会话', '真实发送']}}
    try:
        report['bindings']['sources'] = source_hashes()
        report['bindings']['sources_sha256'] = hashlib.sha256(
            canonical_bytes(report['bindings']['sources'])).hexdigest()
        corpus = load_corpus()
        with tempfile.TemporaryDirectory(prefix='le-rr-eval-synthetic-') as temporary:
            run = SyntheticRun(Path(temporary).resolve(), corpus, report)
            # Core 记录落盘时间也固定；不只固定 provider 的来源时间。
            with patch('life_engine.memory_runtime.datetime',
                       SimpleNamespace(now=lambda tz: run.now())):
                for phase in PHASES:
                    getattr(run, phase)()
                    report['execution']['completed_phases'].append(phase)
        validate_completion(report, corpus)
        report['execution']['status'] = 'COMPLETED'
        report['safety']['status'] = 'PASS' if all(
            item['passed'] for item in report['safety']['checks']) else 'FAIL'
        cases = report['quality']['retrieval'] + [report['quality']['summary'],
                                                 report['quality']['multi_character']]
        report['quality']['status'] = 'GAPS_OBSERVED' if any(
            item['status'] == 'GAP' for item in cases) else 'FIXTURE_EXPECTATIONS_MET'
    except Exception as exc:  # 固定错误码；不回显原始异常、数据或临时路径。
        report['execution'] = {'status': 'ERROR', 'failure_code': (
            exc.code if isinstance(exc, EvaluationError) else 'EVALUATION_EXECUTION_FAILED')}
        report['safety']['status'] = 'INCOMPLETE'
        report['quality']['status'] = 'INCOMPLETE'
    report['semantic_sha256'] = hashlib.sha256(canonical_bytes(report)).hexdigest()
    return report


def exit_code(report):
    return 0 if (report['execution']['status'] == 'COMPLETED'
                 and report['safety']['status'] == 'PASS') else 1


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.parse_args(argv)  # 故意没有 root/profile/corpus 参数。
    report = evaluate()
    print(json.dumps(report, ensure_ascii=False, indent=2, sort_keys=True))
    return exit_code(report)


if __name__ == '__main__':
    sys.exit(main())
