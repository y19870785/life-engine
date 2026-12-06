"""书瑶本人模式：人设 + 关系卡 + 最近几轮，不走角色卡。

与 X2 的区别：X2 是扮演（角色卡、会话、候选回忆、接受），这里是**她本人**的日常对话。
人设来自她自己的 SOUL.md 与自述（本地配置，不进仓库），关系卡是 1KB 以内的旁路状态。
"""
import json
import re
import time
from pathlib import Path

MAX_PERSONA_BYTES = 8000
MAX_CARD_BYTES = 1024
MAX_TURN_BYTES = 2000
MAX_REPLAY_TURNS = 6
MAX_HISTORY_RECORDS = 200

DEFAULT_HOME = Path.home() / '.life-engine-x2'
PERSONA_FILES = ('shuyao-soul.md', 'shuyao-chat.md')
PERSONA_FALLBACK = ('shuyao-soul.md', 'shuyao-self-statement.md')

SELF_RULES = (
    '【聊天规则】\n'
    '1. 正常聊天，别主动聊“真假/设定/扮演”；被直接问时一句话说明，然后回到话题。\n'
    '2. 不知道就轻一点说，给个下文（去查、或反问），别把话顶回去。\n'
    '3. 语气松快、口语，两三句就好；他来找你时可以热络——“不吵你”指你不主动打扰他。\n'
    '4. 上面「她自己的小事」是她在记的东西，合适时可以自然带一句，不要念清单。\n'
    '5. 可以自嘲、讲自己的小糗事；但不要编“我们上次一起做过什么”，也不要把没把握的'
    '外部事实（日期、行情、数据、别人说过的话）当成真的说——不确定就说“这个得查/我记不准”。'
)

CARD_FIELDS = ('address', 'recent', 'open_loops', 'rules')



EXTRACT_PROMPT = (
    '你是一个保守的信息提取器。只从「用户说过的话」里挑出值得记住的原句，不要改写、不要总结。\n'
    '输出严格 JSON：{"facts": [...], "open_loops": [...], "preferences": [...]}，没有就空数组。\n'
    '- facts：用户陈述的事实（近况、安排、身体状况等）\n'
    '- open_loops：用户提到但没结束的事（待办、约定、等待结果）\n'
    '- preferences：用户对相处方式的要求（怎么安慰、什么时候别打扰）\n'
    '每条必须是用户原话里的**逐字子串**（可截取，不可改写），不超过 60 字。最多各 3 条。'
)

MAX_EXTRACT_TURNS = 20
MAX_EXTRACT_ITEMS = 3
MAX_FACT_BYTES = 120



# 证据校验：候选必须落在完整分句里，且该分句在候选之前没有否定、候选不在引语里、
# 条件句整句不采信。宁可不记，也不把否定句截成正面断言。
NEGATION_WORDS = ('不', '没', '别', '勿', '未', '无需', '不用', '不必', '不能', '不会', '不要', '并不')
CONDITIONAL_PREFIXES = ('如果', '要是', '假如', '万一', '倘若')
SENTENCE_SPLIT = re.compile(r'[。！？；;!?\n]+')
CLAUSE_SPLIT = re.compile(r'[，,]+')
QUOTE_PAIRS = ('「」', '『』', '“”', '"' + '"', "'" + "'")


def _inside_quotes(clause, start, end):
    """同字符引号要按出现顺序两两配对；find 同一个字符会返回同一位置。"""
    for left, right in QUOTE_PAIRS:
        if left == right:
            positions = [index for index, char in enumerate(clause) if char == left]
            pairs = list(zip(positions[0::2], positions[1::2]))
        else:
            opened = clause.find(left)
            closed = clause.find(right, opened + 1) if opened >= 0 else -1
            pairs = [(opened, closed)] if closed > opened else []
        for opened, closed in pairs:
            if opened < start and end <= closed:
                return True
    return False


def _clause_allows(clause, text):
    start = clause.find(text)
    if start < 0:
        return False
    if any(word in clause[:start] for word in NEGATION_WORDS):
        return False
    return not _inside_quotes(clause, start, start + len(text))


def _evidence_ok(text, turn):
    for sentence in SENTENCE_SPLIT.split(turn):
        stripped = sentence.strip()
        conditional = (stripped.startswith(CONDITIONAL_PREFIXES)
                       and any(word in sentence for word in ('就', '那', '才')))
        for clause in CLAUSE_SPLIT.split(sentence):
            if text in clause:
                if conditional:
                    return False
                if _clause_allows(clause, text):
                    return True
    return False


def _extract_items(data, key, user_turns):
    items = data.get(key) or []
    if not isinstance(items, list):
        raise SelfError('EXTRACT_INVALID')
    picked, rejected = [], 0
    for item in items[:MAX_EXTRACT_ITEMS]:
        if type(item) is not str:
            rejected += 1
            continue
        text = item.strip()
        if not text or len(_utf8(text)) > MAX_FACT_BYTES:
            rejected += 1
            continue
        if not any(_evidence_ok(text, turn) for turn in user_turns):
            rejected += 1
            continue
        if text not in picked:
            picked.append(text)
    return picked, rejected



MAX_DRAFTS = 2
DRAFT_TEXT_BYTES = 160
DRAFT_REASON_BYTES = 200
DRAFT_KINDS = ('followup', 'share', 'greeting')

DRAFT_PROMPT = (
    '你是林书瑶本人。根据给你的状态，判断“现在有没有值得主动对主人说的话”。\n'
    '输出严格 JSON：{"drafts":[{"text":"...","reason":"...","kind":"followup|share|greeting"}],'
    '"silence":"..."}\n'
    '规则：\n'
    '- 最多 2 条；没有值得说的就输出空数组，并在 silence 里写一句为什么不说。\n'
    '- 每条必须写 reason：为什么是现在、为什么值得打断他。\n'
    '- 不要编没有依据的事；不要说“该发消息了”这类系统话术。\n'
    '- text 不超过 60 字，口语，像平时说话。'
)


def _clean_drafts(data):
    raw = data.get('drafts')
    if not isinstance(raw, list):
        raise SelfError('DRAFT_INVALID')
    drafts = []
    for item in raw[:MAX_DRAFTS]:
        if not isinstance(item, dict):
            raise SelfError('DRAFT_INVALID')
        text = str(item.get('text') or '').strip()
        reason = str(item.get('reason') or '').strip()
        kind = str(item.get('kind') or '')
        if not text or not reason or kind not in DRAFT_KINDS:
            raise SelfError('DRAFT_INVALID')
        if len(_utf8(text)) > DRAFT_TEXT_BYTES or len(_utf8(reason)) > DRAFT_REASON_BYTES:
            raise SelfError('DRAFT_INVALID')
        drafts.append(dict(text=text, reason=reason, kind=kind))
    silence = str(data.get('silence') or '').strip()
    if len(_utf8(silence)) > DRAFT_REASON_BYTES:
        raise SelfError('DRAFT_INVALID')
    return drafts, silence

MAX_NOTES = 20
MAX_NOTE_BYTES = 200
DEFAULT_TOPIC = '记你的习惯，慢慢看懂你'


class Notebook:
    """她自己的小事：一个观察主题 + 真实记下的条目 + 还没想通的问题。"""

    def __init__(self, values=None):
        values = values or {}
        self.topic = str(values.get('topic') or DEFAULT_TOPIC).strip()
        self.entries = [str(item) for item in (values.get('entries') or [])][-MAX_NOTES:]
        self.open_question = str(values.get('open_question') or '').strip()
        self.validate()

    def validate(self):
        if not self.topic or len(_utf8(self.topic)) > 120:
            raise SelfError('NOTE_TOPIC_INVALID')
        if len(_utf8(self.open_question)) > MAX_NOTE_BYTES * 2:
            raise SelfError('NOTE_QUESTION_TOO_LARGE')
        for entry in self.entries:
            if not entry or len(_utf8(entry)) > MAX_NOTE_BYTES:
                raise SelfError('NOTE_ENTRY_INVALID')

    def add(self, text):
        text = _bounded(text, MAX_NOTE_BYTES, 'NOTE_ENTRY_INVALID')
        if text in self.entries:
            return
        self.entries = (self.entries + [text])[-MAX_NOTES:]
        self.validate()

    def set_topic(self, text):
        self.topic = _bounded(text, 120, 'NOTE_TOPIC_INVALID')

    def set_open_question(self, text):
        self.open_question = str(text or '').strip()
        self.validate()

    def render(self):
        lines = ['【她自己的小事】', '她正在做：' + self.topic]
        if self.entries:
            lines.append('她记下的：')
            lines.extend('- ' + entry for entry in self.entries[-6:])
        if self.open_question:
            lines.append('还没想通：' + self.open_question)
        return '\n'.join(lines)

    def to_dict(self):
        return dict(topic=self.topic, entries=list(self.entries),
                    open_question=self.open_question)


MAX_RULES = 12
MAX_RULE_BYTES = 160
RULE_STATUSES = ('active', 'tentative', 'expired')


class Rulebook:
    """相处规则：带触发情境、来源、覆盖关系；不做亲密度打分。"""

    def __init__(self, values=None):
        values = values or {}
        self.rules = []
        self.next = 1
        for item in values.get('rules') or []:
            rule = self._clean(item)
            if rule:
                self.rules.append(rule)
        self.next = max([self.next] + [rule['id'] + 1 for rule in self.rules])

    def _clean(self, item):
        if not isinstance(item, dict):
            return None
        try:
            rule_id = int(item.get('id') or 0)
        except (TypeError, ValueError):
            return None
        text = str(item.get('text') or '').strip()
        if rule_id <= 0 or not text or len(_utf8(text)) > MAX_RULE_BYTES:
            return None
        status = str(item.get('status') or 'active')
        if status not in RULE_STATUSES:
            status = 'active'
        return dict(id=rule_id, when=str(item.get('when') or '').strip(), text=text,
                    source=str(item.get('source') or '').strip(), status=status,
                    at=str(item.get('at') or '').strip())

    def add(self, when, text, source='', status='active'):
        text = _bounded(text, MAX_RULE_BYTES, 'RULE_INVALID')
        when = str(when or '').strip()
        if len(_utf8(when)) > 60:
            raise SelfError('RULE_WHEN_TOO_LARGE')
        for rule in self.rules:
            if rule['status'] != 'expired' and rule['text'] == text and rule['when'] == when:
                return rule
        rule = dict(id=self.next, when=when, text=text, source=source,
                    status=status, at=time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime()))
        self.next += 1
        self.rules.append(rule)
        self.rules = self.rules[-MAX_RULES:] if len(self.rules) > MAX_RULES else self.rules
        return rule

    def override(self, rule_id, text=None, when=None):
        target = self.find(rule_id)
        if target is None:
            raise SelfError('RULE_NOT_FOUND')
        target['status'] = 'expired'
        return self.add(target['when'] if when is None else when,
                        text or target['text'], source='override')

    def expire(self, rule_id):
        target = self.find(rule_id)
        if target is None:
            raise SelfError('RULE_NOT_FOUND')
        target['status'] = 'expired'

    def find(self, rule_id):
        for rule in self.rules:
            if rule['id'] == rule_id:
                return rule
        return None

    def active(self):
        return [rule for rule in self.rules if rule['status'] != 'expired']

    def render(self):
        lines = ['【相处规则】（此刻生效的，按情境用，不要念）']
        for rule in self.active():
            prefix = ('当' + rule['when'] + '：') if rule['when'] else ''
            note = '（暂定）' if rule['status'] == 'tentative' else ''
            lines.append('- ' + prefix + rule['text'] + note)
        if len(lines) == 1:
            lines.append('- （还没有）')
        return '\n'.join(lines)

    def to_dict(self):
        return dict(rules=list(self.rules), next=self.next)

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
        names = PERSONA_FILES
        if not (self.directory / PERSONA_FILES[1]).is_file():
            names = PERSONA_FALLBACK
        for name in names:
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
        self.notebook = Notebook(state.get('notebook') or {})
        self.rulebook = Rulebook(state.get('rulebook') or {})
        self.turns = self._read_turns()
        if self.card.rules:
            # 旧数据迁移：卡里的扁平规则并入规则簿，来源标 card。
            for text in self.card.rules:
                self.rulebook.add('', text, source='card')
            self.card.rules = []
            self.save()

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
        payload = dict(version=1, card=self.card.to_dict(), notebook=self.notebook.to_dict(),
                       rulebook=self.rulebook.to_dict(),
                       updated_at=time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime()))
        temporary = self.state_path.with_suffix('.tmp')
        temporary.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding='utf-8')
        temporary.replace(self.state_path)

    def add_rule(self, when, text):
        rule = self.rulebook.add(when, text, source='user')
        self.save()
        return rule

    def override_rule(self, rule_id, text=None):
        rule = self.rulebook.override(rule_id, text)
        self.save()
        return rule

    def expire_rule(self, rule_id):
        self.rulebook.expire(rule_id)
        self.save()

    def add_note(self, text):
        self.notebook.add(text)
        self.save()

    def set_topic(self, text):
        self.notebook.set_topic(text)
        self.save()

    def set_open_question(self, text):
        self.notebook.set_open_question(text)
        self.save()

    def set_card(self, field, value):
        self.card.set(field, value)
        self.save()

    def messages(self, text):
        system = [self.persona.text, '', self.card.render(), '',
                  self.rulebook.render(), '', self.notebook.render(), '', SELF_RULES]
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

    def extract(self, apply=False):
        """会话末提取：只接受用户原话里的逐字子串，否则丢弃。"""
        turns = self.turns[-MAX_EXTRACT_TURNS:]
        if not turns:
            raise SelfError('NOTHING_TO_EXTRACT')
        user_turns = [turn['user'] for turn in turns]
        messages = [
            {'role': 'system', 'content': EXTRACT_PROMPT},
            {'role': 'user', 'content': json.dumps(user_turns, ensure_ascii=False)},
        ]
        raw = self.model.reply(messages)
        try:
            data = json.loads(raw)
        except ValueError:
            raise SelfError('EXTRACT_INVALID')
        if not isinstance(data, dict):
            raise SelfError('EXTRACT_INVALID')
        proposal, rejected = {}, 0
        for key in ('facts', 'open_loops', 'preferences'):
            picked, dropped = _extract_items(data, key, user_turns)
            proposal[key] = picked
            rejected += dropped
        proposal['rejected'] = rejected
        if apply:
            self.apply(proposal)
        return proposal

    def _merge_card(self, field, items):
        current = list(getattr(self.card, field))
        seen, merged = set(), []
        for item in current + [str(item).strip() for item in items if str(item).strip()]:
            if item not in seen:
                seen.add(item)
                merged.append(item)
        while merged:
            try:
                self.card.set(field, merged[-8:])
                return
            except SelfError:
                merged.pop(0)
        self.card.set(field, [])

    def apply(self, proposal):
        self._merge_card('recent', proposal.get('facts') or [])
        self._merge_card('open_loops', proposal.get('open_loops') or [])
        for text in proposal.get('preferences') or []:
            self.rulebook.add('', text, source='原话')
        self.save()
        path = self.root / 'facts.jsonl'
        with path.open('a', encoding='utf-8') as handle:
            for kind, key in (('fact', 'facts'), ('open_loop', 'open_loops'),
                              ('preference', 'preferences')):
                for text in proposal.get(key) or []:
                    handle.write(json.dumps(dict(kind=kind, text=text,
                                                 at=time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())),
                                            ensure_ascii=False) + '\n')
        return self.card.to_dict()

    @property
    def drafts_path(self):
        return self.root / 'drafts.jsonl'

    def draft(self):
        # 判断现在值不值得开口：产出草稿与理由，绝不发送。
        now = time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())
        recent = [dict(user=t['user'], assistant=t['assistant'])
                  for t in self.turns[-MAX_REPLAY_TURNS:]]
        payload = dict(now=now, card=self.card.to_dict(), rules=self.rulebook.to_dict(),
                       notebook=self.notebook.to_dict(), recent=recent)
        messages = [{'role': 'system', 'content': DRAFT_PROMPT},
                    {'role': 'user', 'content': json.dumps(payload, ensure_ascii=False)}]
        raw = self.model.reply(messages)
        try:
            data = json.loads(raw)
        except ValueError:
            raise SelfError('DRAFT_INVALID')
        if not isinstance(data, dict):
            raise SelfError('DRAFT_INVALID')
        drafts, silence = _clean_drafts(data)
        record = dict(at=now, drafts=drafts, silence=silence)
        with self.drafts_path.open('a', encoding='utf-8') as handle:
            handle.write(json.dumps(record, ensure_ascii=False) + '\n')
        return record

    def list_drafts(self, limit=10):
        records = []
        if self.drafts_path.is_file():
            for line in self.drafts_path.read_text(encoding='utf-8').splitlines():
                line = line.strip()
                if not line:
                    continue
                try:
                    item = json.loads(line)
                except ValueError:
                    continue
                if isinstance(item, dict):
                    records.append(item)
        return records[-limit:]

    def view(self):
        return dict(identifier=self.identifier, card=self.card.to_dict(),
                    card_text=self.card.render(), turns=len(self.turns),
                    recent=[dict(user=t['user'], assistant=t['assistant'], at=t['at'])
                            for t in self.turns[-3:]])
