"""把书瑶本人模式的状态拼成一段系统提示。

只做纯逻辑：读她的 SOUL/聊天人设，读 self.json 的关系卡、规则簿、笔记，
拼成有上限的一段文字；不发送、不写状态、不依赖 Hermes。
"""
import json
import os
from pathlib import Path

MARKER = '<!-- life-engine-shuyao-self -->'
MAX_BLOCK_BYTES = 16384
ROOT_ENV = 'SHUYAO_SELF_ROOT'
# SOUL.md 由 Hermes 自己加载，这里只补它没有的聊天人设，避免重复注入。
PERSONA_FILES = ('shuyao-chat.md',)


def state_root():
    return Path(os.environ.get(ROOT_ENV) or (Path.home() / '.life-engine-x2'))


def read_text(path, limit=8000):
    try:
        if not path.is_file():
            return ''
        text = path.read_text(encoding='utf-8').strip()
    except (OSError, UnicodeError):
        return ''
    return text[:limit]


def build_block(root):
    """返回要注入的系统提示段；状态不可用时返回 None（不打断对话）。"""
    base = Path(root)
    persona = [text for text in (read_text(base / 'persona' / name) for name in PERSONA_FILES) if text]
    state_path = base / 'self' / 'shuyao' / 'self.json'
    if not state_path.is_file():
        return None
    try:
        state = json.loads(state_path.read_text(encoding='utf-8'))
    except (OSError, ValueError, UnicodeError):
        return None
    if not isinstance(state, dict):
        return None
    card = state.get('card') or {}
    notebook = state.get('notebook') or {}
    rulebook = state.get('rulebook') or {}
    rules = [rule for rule in (rulebook.get('rules') or [])
             if isinstance(rule, dict) and rule.get('status') != 'expired' and rule.get('text')]

    lines = ['【书瑶此刻的状态（自然使用，不要念、不要解释）】']
    if persona:
        lines.append('她自己的补充说明（别复述）：')
        lines.extend(persona)
    if card.get('address'):
        lines.append('称呼：' + str(card['address']))
    for key, title in (('recent', '我最近'), ('open_loops', '未了结')):
        items = [str(item) for item in (card.get(key) or []) if str(item).strip()]
        if items:
            lines.append(title + '：' + '；'.join(items[:5]))
    if rules:
        lines.append('相处规则（按情境用，不要念）：')
        for rule in rules[:8]:
            prefix = ('当' + str(rule.get('when')) + '：') if rule.get('when') else ''
            lines.append('- ' + prefix + str(rule['text']))
    entries = [str(item) for item in (notebook.get('entries') or []) if str(item).strip()]
    if entries or notebook.get('open_question'):
        lines.append('她自己的小事（' + str(notebook.get('topic') or '') + '）：')
        lines.extend('- ' + entry for entry in entries[-4:])
        if notebook.get('open_question'):
            lines.append('还没想通：' + str(notebook['open_question']))

    block = '\n'.join(lines)
    if len(block.encode('utf-8')) > MAX_BLOCK_BYTES:
        return None
    return block


def inject(request, block):
    """把状态段插到第一条 system 消息之后；已注入过就不重复。"""
    messages = request.get('messages') if isinstance(request, dict) else None
    if not block or not isinstance(messages, list):
        return request
    for message in messages:
        if (isinstance(message, dict) and message.get('role') == 'system'
                and isinstance(message.get('content'), str) and MARKER in message['content']):
            return request
    merged = list(messages)
    index = next((i for i, message in enumerate(merged)
                  if isinstance(message, dict) and message.get('role') == 'system'), -1)
    merged.insert(index + 1, {'role': 'system', 'content': MARKER + '\n' + block})
    result = dict(request)
    result['messages'] = merged
    return result
