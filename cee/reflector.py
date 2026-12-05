"""CEE 反思：触发门控、提案提示、JSON 解析。

本模块不直接调用模型；调用方注入 ModelPort。解析失败即丢弃，不猜、不重试。
"""
import json

from .domain import CeeError

TURNS_BEFORE_REFLECT = 5
CORRECTION_WORDS = ('别这样', '不是的', '其实我', '我只是', '以后记得', '别再', '不对', '不用了')

PROPOSAL_PROMPT = (
    '你是认知提案器。只根据给出的用户事件，提出一条可检验的暂定理解，或返回 noop。\n'
    '输出严格 JSON，二选一：\n'
    '{"action":"create","scope":"self|user|relationship|environment",'
    '"context_tags":["情境标签1","情境标签2"],"claim":"一句可修正的理解",'
    '"evidence":[{"event_id":"evt-...","quote":"必须逐字来自该事件"}],'
    '"reason":"为什么这样理解","requested_status":"tentative","supersedes":""}\n'
    '{"action":"noop","noop_reason":"证据不足"}\n'
    '硬规则：证据只能来自用户事件；quote 必须逐字；不确定就 noop；不要改写用户原话。'
)


def should_reflect(new_events, session_ended=False, explicit=False):
    """零 token 门控：纠偏词、累计轮次、会话结束、显式命令。"""
    if explicit:
        return True
    if session_ended:
        return True
    if len(new_events) >= TURNS_BEFORE_REFLECT:
        return True
    for event in new_events:
        if event.kind.value == 'correction':
            return True
        content = event.content
        if event.actor.value == 'user' and any(word in content for word in CORRECTION_WORDS):
            return True
    return False


def build_messages(new_events, records):
    payload = {
        'events': [event.to_dict() for event in new_events],
        'existing': [{'cognition_id': record.cognition_id, 'scope': record.scope.value,
                      'claim': record.claim, 'status': record.status.value,
                      'tags': list(record.context_tags)}
                     for record in records.values()],
    }
    return [{'role': 'system', 'content': PROPOSAL_PROMPT},
            {'role': 'user', 'content': json.dumps(payload, ensure_ascii=False)}]


def parse_proposal(text):
    try:
        data = json.loads(text)
    except (TypeError, ValueError) as exc:
        raise CeeError('CEE_PROPOSAL_INVALID') from exc
    if not isinstance(data, dict):
        raise CeeError('CEE_PROPOSAL_INVALID')
    return data
