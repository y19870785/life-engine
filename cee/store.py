"""CEE 存储：只追加的 JSONL + 确定性归约 + 进程间文件锁。

不依赖 Life Engine 核心；损坏日志抛 CEE_CORRUPT，由调用方停用对应判断。
"""
import json
import os
import time
from contextlib import contextmanager
from pathlib import Path

from .domain import (CeeError, CognitionRecord, CognitionStatus, EvolutionOp,
                     ExperienceEvent, OpAction)

LOCK_TIMEOUT_SECONDS = 5.0
STALE_LOCK_SECONDS = 30.0


def _ensure_dir(root):
    path = Path(root)
    path.mkdir(parents=True, exist_ok=True)
    return path


def _read_jsonl(path):
    if not path.is_file():
        return []
    rows = []
    for line in path.read_text(encoding='utf-8').splitlines():
        line = line.strip()
        if not line:
            continue
        try:
            rows.append(json.loads(line))
        except ValueError as exc:
            raise CeeError('CEE_CORRUPT', str(path)) from exc
    return rows


def _write_json_atomic(path, data):
    temporary = path.with_suffix(path.suffix + '.tmp')
    temporary.write_text(json.dumps(data, ensure_ascii=False, indent=2, sort_keys=True),
                         encoding='utf-8')
    os.replace(temporary, path)


class Store:
    """一个 agent 一个目录；所有写操作走同一把文件锁。"""

    def __init__(self, root):
        self.root = _ensure_dir(root)
        self.events_path = self.root / 'events.jsonl'
        self.ops_path = self.root / 'evolution_log.jsonl'
        self.state_path = self.root / 'state.json'
        self.lock_path = self.root / 'store.lock'

    @contextmanager
    def _locked(self):
        deadline = time.monotonic() + LOCK_TIMEOUT_SECONDS
        handle = None
        while handle is None:
            try:
                handle = os.open(str(self.lock_path), os.O_CREAT | os.O_EXCL | os.O_WRONLY)
            except FileExistsError:
                try:
                    age = time.time() - self.lock_path.stat().st_mtime
                except OSError:
                    age = 0.0
                if age > STALE_LOCK_SECONDS:
                    try:
                        self.lock_path.unlink()
                    except OSError:
                        pass
                    continue
                if time.monotonic() > deadline:
                    raise CeeError('CEE_LOCKED')
                time.sleep(0.02)
        try:
            yield
        finally:
            os.close(handle)
            try:
                self.lock_path.unlink()
            except OSError:
                pass

    def _append(self, path, data):
        line = json.dumps(data, ensure_ascii=False, sort_keys=True) + '\n'
        with self._locked():
            with path.open('a', encoding='utf-8') as handle:
                handle.write(line)

    def append_event(self, event):
        self._append(self.events_path, event.to_dict())
        return event

    def append_op(self, op):
        self._append(self.ops_path, op.to_dict())
        return op

    def events(self):
        return [ExperienceEvent.from_dict(row) for row in _read_jsonl(self.events_path)]

    def ops(self):
        return [EvolutionOp.from_dict(row) for row in _read_jsonl(self.ops_path)]

    def next_event_id(self):
        return 'evt-%06d' % (len(self.events()) + 1)

    def next_op_seq(self):
        ops = self.ops()
        return (max((op.op_seq for op in ops), default=0) + 1)

    def state(self, up_to=None):
        return reduce_ops(self.ops(), up_to=up_to)

    def replay(self, up_to=None):
        state = self.state(up_to=up_to)
        _write_json_atomic(self.state_path, {
            'cognitions': {key: record.to_dict() for key, record in state.items()},
            'count': len(state)})
        return state

    def load_state(self):
        if not self.state_path.is_file():
            return self.state()
        try:
            data = json.loads(self.state_path.read_text(encoding='utf-8'))
            return {key: CognitionRecord.from_dict(value)
                    for key, value in (data.get('cognitions') or {}).items()}
        except (ValueError, CeeError):
            raise CeeError('CEE_CORRUPT', str(self.state_path))


def reduce_ops(ops, up_to=None):
    """把演化日志归约成当前认知视图；重放必须幂等。"""
    state = {}
    for op in sorted(ops, key=lambda item: item.op_seq):
        if up_to is not None and op.op_seq > up_to:
            break
        if op.action is OpAction.CREATE:
            record = CognitionRecord.from_dict(op.record)
            if op.target != record.cognition_id:
                raise CeeError('CEE_CORRUPT', 'op target mismatch')
            if op.target in state and state[op.target].status.value not in ('superseded', 'retracted'):
                raise CeeError('CEE_CORRUPT', 'duplicate create')
            state[op.target] = record
            continue
        current = state.get(op.target)
        if op.action is OpAction.SUPERSEDE:
            record = CognitionRecord.from_dict(op.record)
            if record.cognition_id != op.target:
                raise CeeError('CEE_CORRUPT', 'supersede target mismatch')
            old = state.get(record.supersedes)
            if old is None:
                raise CeeError('CEE_CORRUPT', 'supersede unknown')
            state[old.cognition_id] = old.with_status(CognitionStatus.SUPERSEDED,
                                                      superseded_by=record.cognition_id)
            state[record.cognition_id] = record
            continue
        if current is None:
            raise CeeError('CEE_CORRUPT', 'op before create')
        if op.action is OpAction.CONFIRM:
            state[op.target] = current.with_status(CognitionStatus.CONFIRMED)
        elif op.action is OpAction.CONTEST:
            state[op.target] = current.with_status(CognitionStatus.CONTESTED)
        elif op.action is OpAction.RETRACT:
            state[op.target] = current.with_status(CognitionStatus.RETRACTED)
        elif op.action is OpAction.EXPIRE:
            state[op.target] = current.with_status(CognitionStatus.EXPIRED)
    return state
