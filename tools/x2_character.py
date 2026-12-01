"""角色定义：简易 JSON，或 Life Engine 导出的角色卡计划。

只做两件事：把角色正文压成有界的系统提示，以及按用户这句话挑几条世界书条目。
扮演边界不在这里——它由 x2_runtime 固定，卡片正文无法覆盖或关闭。
"""
import json
from pathlib import Path
import re

MAX_FILE_BYTES = 8 * 1024 * 1024
MAX_PROMPT_BYTES = 6000
MAX_ENTRY_BYTES = 1200
MAX_ENTRIES = 4
MAX_TOTAL_BYTES = 12000
MAX_NAME = 60

PLAN_FORMAT_PREFIX = 'life-engine-'


class CharacterError(Exception):
    def __init__(self, code):
        self.code = code
        super().__init__(code)


def _cut(text, maximum):
    encoded = text.encode('utf-8')
    if len(encoded) <= maximum:
        return text
    # 按字节截断后回退到合法字符边界，并标明被截断。
    return encoded[:maximum].decode('utf-8', 'ignore') + '…（已截断）'


def _clean(value):
    return value.strip() if type(value) is str else ''


class Character:
    """角色设定 + 世界书条目；selection 只看用户这句话里出现的键。"""

    def __init__(self, name, prompt, entries=()):
        self.name = _cut(_clean(name) or '角色', MAX_NAME)
        self.prompt = _cut(_clean(prompt), MAX_PROMPT_BYTES)
        if not self.prompt:
            raise CharacterError('CHARACTER_EMPTY')
        self.entries = tuple(entries)

    @classmethod
    def from_text(cls, text):
        return cls('角色', text)

    def _pick(self, user_text):
        text = _clean(user_text).lower()
        scored, always = [], []
        for keys, content in self.entries:
            if not content:
                continue
            if not keys:
                always.append(content)
                continue
            hits = sum(1 for key in keys if key and key.lower() in text)
            if hits:
                scored.append((hits, content))
        scored.sort(key=lambda item: -item[0])
        chosen = (always[:2] + [content for _, content in scored])[:MAX_ENTRIES]
        return tuple(_cut(content, MAX_ENTRY_BYTES) for content in chosen)

    def system(self, user_text=''):
        """角色正文 + 命中的设定；总字节有上限，超出时先丢条目。"""
        head = '你是「%s」。\n%s' % (self.name, self.prompt)
        block = head
        for content in self._pick(user_text):
            candidate = block + '\n\n【设定】\n' + content
            if len(candidate.encode('utf-8')) > MAX_TOTAL_BYTES:
                break
            block = candidate
        return block


def _entries_from_plan(raw):
    entries = []
    for item in raw:
        if not isinstance(item, dict) or item.get('enabled') is False:
            continue
        content = _clean(item.get('content'))
        if not content:
            continue
        keys = []
        for field in ('keys', 'secondary_keys'):
            value = item.get(field) or []
            if isinstance(value, list):
                keys.extend(_clean(key) for key in value if _clean(key))
        constant = item.get('constant') is True
        entries.append((() if constant else tuple(keys), content))
    return entries


def _prompt_from_card(card, entries):
    """人设正文；很多卡把设定全写在世界书里，所以要能回退。"""
    parts = []
    for field, label in (('description', ''), ('personality', '性格：'), ('scenario', '场景：')):
        value = _clean(card.get(field))
        if value:
            parts.append(label + value)
    if parts:
        return '\n'.join(parts)
    # 回退一：常驻条目通常就是人设（取最长两条）。
    constants = sorted((content for keys, content in entries if not keys),
                       key=lambda value: -len(value.encode('utf-8')))
    if constants:
        return '\n\n'.join(constants[:2])
    # 回退二：用开场白当语感样本。
    return _clean(card.get('first_mes'))


def load(path):
    """返回 Character；接受 {name, prompt} 或 Life Engine 角色卡计划。"""
    target = Path(path)
    try:
        if not target.is_file() or target.stat().st_size > MAX_FILE_BYTES:
            raise CharacterError('CHARACTER_FILE_INVALID')
        raw = target.read_bytes()
    except OSError:
        raise CharacterError('CHARACTER_FILE_INVALID') from None
    try:
        data = json.loads(raw.decode('utf-8'))
    except (ValueError, UnicodeDecodeError):
        raise CharacterError('CHARACTER_FILE_INVALID') from None
    if not isinstance(data, dict):
        raise CharacterError('CHARACTER_FILE_INVALID')

    fmt = _clean(data.get('format'))
    if fmt.startswith(PLAN_FORMAT_PREFIX):
        card = data.get('character')
        if not isinstance(card, dict):
            raise CharacterError('CHARACTER_FILE_INVALID')
        raw_entries = data.get('entries') or []
        if not isinstance(raw_entries, list):
            raise CharacterError('CHARACTER_FILE_INVALID')
        entries = _entries_from_plan(raw_entries)
        name = _clean(card.get('name'))
        prompt = _prompt_from_card(card, entries)
        if not prompt:
            raise CharacterError('CHARACTER_EMPTY')
        return Character(name, prompt, entries)

    if set(data) - {'name', 'prompt', 'entries'}:
        raise CharacterError('CHARACTER_FILE_INVALID')
    name, prompt = _clean(data.get('name')), _clean(data.get('prompt'))
    if not name or not prompt:
        raise CharacterError('CHARACTER_FILE_INVALID')
    # 简易 JSON 要求作者自己守住长度；卡计划才由 _cut 截断。
    if len(name) > MAX_NAME or len(prompt.encode('utf-8')) > MAX_PROMPT_BYTES:
        raise CharacterError('CHARACTER_FILE_INVALID')
    entries = data.get('entries') or []
    if not isinstance(entries, list):
        raise CharacterError('CHARACTER_FILE_INVALID')
    return Character(name, prompt, _entries_from_plan(entries))
