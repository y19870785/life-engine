"""书瑶本人模式：人设 + 关系卡 + 最近几轮，不走角色卡。

与 X2 的区别：X2 是扮演（角色卡、会话、候选回忆、接受），这里是**她本人**的日常对话。
人设来自她自己的 SOUL.md 与自述（本地配置，不进仓库），关系卡是 1KB 以内的旁路状态。
"""
import json
import time
from pathlib import Path

MAX_PERSONA_BYTES = 8000
MAX_CARD_BYTES = 1024
MAX_TURN_BYTES = 2000
MAX_REPLAY_TURNS = 6
MAX_HISTORY_RECORDS = 200

DEFAULT_HOME = Path.home() / '.life-engine-x2'
PERSONA_FILES = ('shuyao-soul.md', 'shuyao-self-statement.md')

SELF_RULES = (
    '【对话规则】\n'
    '1. 你是林书瑶本人，不是角色扮演，不要用角色卡。\n'
    '2. 不编经历：没发生的事不说成发生过；不确定就说不确定。\n'
    '3. 记忆只来自这段对话与上面的关系卡；不要声称记得卡里没有的事。\n'
    '4. 被问“你的日常是真的吗”：说明哪些是设定、哪些是真实做过的操作。\n'
    '5. 说话短、结论先给；不写“作为一个 AI”，不承诺做不到的事。'
)

CARD_FIELDS = ('address', 'recent', 'open_loops', 'rules')


class SelfError(Exception):
    def __init__(self, code, stage='self'):
        super().__init__(code)
        self.code, self.stage = code, stage


def _utf8(value):
    return value.encode('utf-8')


def _bounded(value, maximum, code):
    if type(value) is not str or not value.strip():
        raise SelfError(code)
    if len(_utf8(value.strip())) > maximum:
        raise SelfError(code)
    return value.strip()


class RelationshipCard:
    """称呼、我最近、未了结、相处规则；总量 1KB 以内。"""

    def __init__(self, values=None):
        values = values or {}
        if set(values) - set(CARD_FIELDS):
            raise SelfError('CARD_FIELD_UNKNOWN')
        self.address = str(values.get('address') or '')
        self.recent = [str(item) for item in (values.get('recent') or [])]
        self.open_loops = [str(item) for item in (values.get('open_loops') or [])]
        self.rules = [str(item) for item in (values.get('rules') or [])]
        self.validate()

    def validate(self):
        if len(_utf8(self.render())) > MAX_CARD_BYTES:
            raise SelfError('CARD_TOO_LARGE')

    def set(self, field, value):
        if field not in CARD_FIELDS:
            raise SelfError('CARD_FIELD_UNKNOWN')
        data = self.to_dict()
        if field == 'address':
            data['address'] = str(value or '').strip()
        else:
            items = value if isinstance(value, list) else [value]
            data[field] = [str(item).strip() for item in items if str(item).strip()]
        # 先构造候选并校验，通过后才替换：失败的修改不能留在对象上。
        candidate = RelationshipCard(data)
        self.address = candidate.address
        self.recent = candidate.recent
        self.open_loops = candidate.open_loops
        self.rules = candidate.rules

    def render(self):
        lines = ['【关系卡】']
        if self.address:
            lines.append('称呼：' + self.address)
        for title, items in (('我最近', self.recent), ('未了结', self.open_loops),
                             ('相处规则', self.rules)):
            if items:
                lines.append(title + '：')
                lines.extend('- ' + item for item in items)
        return '\n'.join(lines)

    def to_dict(self):
        return dict(address=self.address, recent=list(self.recent),
                    open_loops=list(self.open_loops), rules=list(self.rules))


class Persona:
    """她自己的文字：SOUL.md + 自述。缺一份也可用，两份都缺则拒绝。"""

    def __init__(self, directory):
        self.directory = Path(directory)
        parts = []
        for name in PERSONA_FILES:
            path = self.directory / name
            if not path.is_file():
                continue
            text = path.read_text(encoding='utf-8').strip()
            if len(_utf8(text)) > MAX_PERSONA_BYTES:
                raise SelfError('PERSONA_TOO_LARGE')
            if text:
                parts.append(text)
        if not parts:
            raise SelfError('PERSONA_MISSING')
        self.text = '\n\n'.join(parts)


class SelfRuntime:
    """本人模式的最小闭环：读人设、带关系卡、保持最近几轮。"""

    def __init__(self, model, *, identifier='shuyao', root=None, persona_dir=None):
        self.model = model
        self.identifier = identifier
        self.root = Path(root) if root else DEFAULT_HOME / 'self' / identifier
        self.root.mkdir(parents=True, exist_ok=True)
        self.persona = Persona(persona_dir or (DEFAULT_HOME / 'persona'))
        self._load()

    @property
    def state_path(self):
        return self.root / 'self.json'

    @property
    def turns_path(self):
        return self.root / 'turns.jsonl'

    def _load(self):
        state = {}
        if self.state_path.is_file():
            state = json.loads(self.state_path.read_text(encoding='utf-8'))
        self.card = RelationshipCard(state.get('card') or {})
        self.turns = self._read_turns()

    def _read_turns(self):
        turns = []
        if self.turns_path.is_file():
            for line in self.turns_path.read_text(encoding='utf-8').splitlines():
                line = line.strip()
                if not line:
                    continue
                try:
                    item = json.loads(line)
                except ValueError:
                    continue
                if isinstance(item, dict) and item.get('user') and item.get('assistant'):
                    turns.append(item)
        return turns[-MAX_HISTORY_RECORDS:]

    def save(self):
        payload = dict(version=1, card=self.card.to_dict(),
                       updated_at=time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime()))
        temporary = self.state_path.with_suffix('.tmp')
        temporary.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding='utf-8')
        temporary.replace(self.state_path)

    def set_card(self, field, value):
        self.card.set(field, value)
        self.save()

    def messages(self, text):
        system = [self.persona.text, '', self.card.render(), '', SELF_RULES]
        messages = [{'role': 'system', 'content': '\n'.join(system)}]
        for turn in self.turns[-MAX_REPLAY_TURNS:]:
            messages.append({'role': 'user', 'content': turn['user']})
            messages.append({'role': 'assistant', 'content': turn['assistant']})
        messages.append({'role': 'user', 'content': text})
        return messages

    def say(self, text):
        text = _bounded(text, MAX_TURN_BYTES, 'TEXT_INVALID')
        messages = self.messages(text)
        reply = self.model.reply(messages)
        record = dict(user=text, assistant=reply,
                      at=time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime()))
        with self.turns_path.open('a', encoding='utf-8') as handle:
            handle.write(json.dumps(record, ensure_ascii=False) + '\n')
        self.turns.append(record)
        self.turns = self.turns[-MAX_HISTORY_RECORDS:]
        return reply

    def view(self):
        return dict(identifier=self.identifier, card=self.card.to_dict(),
                    card_text=self.card.render(), turns=len(self.turns),
                    recent=[dict(user=t['user'], assistant=t['assistant'], at=t['at'])
                            for t in self.turns[-3:]])
