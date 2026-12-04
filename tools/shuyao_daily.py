"""书瑶本人模式的命令行入口：聊两句、看/改关系卡、清空重来。

用法：
  py -3.12 -I -S -B -X utf8 tools\\shuyao_daily.py --say "我下周三面试"
  py -3.12 -I -S -B -X utf8 tools\\shuyao_daily.py --card-show
  py -3.12 -I -S -B -X utf8 tools\\shuyao_daily.py --card-set rules '["我抱怨的时候先听一会儿"]'
  py -3.12 -I -S -B -X utf8 tools\\shuyao_daily.py            # 交互
"""
import argparse
import json
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import x2_model
from experience_x2 import DEFAULT_CONFIG, DEFAULT_HOME
from x2_self import SelfError, SelfRuntime


def ensure_credential(credential_ref):
    """密钥只放进程环境；终端里交互时提示粘贴，不落盘、不回显。"""
    name = credential_ref.split(':', 1)[1] if ':' in credential_ref else ''
    if not name or os.environ.get(name):
        return
    if not sys.stdin.isatty():
        return
    import getpass
    key = getpass.getpass('粘贴 API Key（输入不显示）: ').strip()
    if key:
        os.environ[name] = key


def build_model(config_path):
    config = x2_model.ModelConfig.load(config_path)
    ensure_credential(config.credential_ref)
    ledger = x2_model.Ledger(DEFAULT_HOME / 'ledger' / (config.authorization_id + '.json'), config)
    return x2_model.ModelClient(config, ledger)


def main(argv=None):
    parser = argparse.ArgumentParser(description='书瑶本人模式（人设 + 关系卡，不走角色卡）')
    parser.add_argument('--name', default='shuyao', help='本地对话档案名；同名即同一段相处')
    parser.add_argument('--persona', default=str(DEFAULT_HOME / 'persona'), help='人设目录（SOUL.md + 自述）')
    parser.add_argument('--config', default=str(DEFAULT_CONFIG), help='模型配置（含端点/预算/凭据引用）')
    parser.add_argument('--say', help='说一句就退出')
    parser.add_argument('--card-show', action='store_true', help='显示关系卡')
    parser.add_argument('--card-set', nargs=2, metavar=('FIELD', 'JSON'), help='改关系卡字段')
    parser.add_argument('--reset', action='store_true', help='清空对话历史（关系卡保留）')
    parser.add_argument('--extract', action='store_true', help='提取候选记忆（只显示，不写入）')
    parser.add_argument('--note', help='记一条观察（她自己的小事）')
    parser.add_argument('--note-topic', help='改她的观察主题')
    parser.add_argument('--note-question', help='记下她还没想通的问题')
    parser.add_argument('--note-show', action='store_true', help='显示她自己的小事')
    parser.add_argument('--rule', help='加一条相处规则（可配 --rule-when）')
    parser.add_argument('--rule-when', default='', help='规则的触发情境，例如「我抱怨时」')
    parser.add_argument('--rules', action='store_true', help='列出相处规则')
    parser.add_argument('--rule-expire', type=int, help='停用一条规则（按 id）')
    parser.add_argument('--draft', action='store_true', help='判断现在值不值得开口（只出草稿，不发送）')
    parser.add_argument('--drafts', action='store_true', help='看历史草稿与静默理由')
    parser.add_argument('--extract-apply', action='store_true', help='提取并写入关系卡（逐字校验，伪造的丢弃）')
    args = parser.parse_args(argv)

    needs_model = not (args.card_show or args.card_set or args.reset
                        or args.note_show or args.note or args.note_topic or args.note_question is not None
                        or args.rules or args.rule or args.rule_expire is not None
                        or args.drafts)
    try:
        runtime = SelfRuntime(build_model(args.config) if needs_model else None,
                              identifier=args.name, persona_dir=args.persona)
    except SelfError as error:
        print(json.dumps(dict(ok=False, code=error.code), ensure_ascii=False))
        return 1
    except Exception as error:  # 配置缺失等
        print(json.dumps(dict(ok=False, code=type(error).__name__, detail=str(error)[:200]),
                        ensure_ascii=False))
        return 1

    if args.card_show:
        print(runtime.card.render())
        return 0
    if args.card_set:
        field, raw = args.card_set
        # 允许三种写法：JSON、[a, b] 形式的裸数组、裸字符串（PowerShell 会吃掉引号）。
        try:
            value = json.loads(raw)
        except ValueError:
            text = raw.strip()
            if text.startswith('[') and text.endswith(']'):
                value = [part.strip().strip('"\'') for part in text[1:-1].split(',') if part.strip()]
            else:
                value = text
        try:
            runtime.set_card(field, value)
        except SelfError as error:
            print(json.dumps(dict(ok=False, code=error.code), ensure_ascii=False))
            return 1
        print(json.dumps(dict(ok=True, card=runtime.card.to_dict()), ensure_ascii=False))
        return 0
    if args.reset:
        runtime.turns = []
        runtime.turns_path.write_text('', encoding='utf-8')
        print(json.dumps(dict(ok=True, code='HISTORY_CLEARED'), ensure_ascii=False))
        return 0

    if args.drafts:
        for record in runtime.list_drafts():
            print(json.dumps(record, ensure_ascii=False))
        return 0
    if args.draft:
        try:
            record = runtime.draft()
        except SelfError as error:
            print(json.dumps(dict(ok=False, code=error.code), ensure_ascii=False))
            return 1
        except x2_model.ModelError as error:
            print(json.dumps(dict(ok=False, code=error.code,
                                        stage=getattr(error, 'stage', '')), ensure_ascii=False))
            return 1
        print(json.dumps(dict(ok=True, **record), ensure_ascii=False))
        return 0

    if args.rules:
        print(runtime.rulebook.render())
        for rule in runtime.rulebook.rules:
            print('#{id} [{status}] {when} | {text} | 来源: {source}'.format(**rule))
        return 0
    if args.rule:
        try:
            rule = runtime.add_rule(args.rule_when, args.rule)
        except SelfError as error:
            print(json.dumps(dict(ok=False, code=error.code), ensure_ascii=False))
            return 1
        print(json.dumps(dict(ok=True, rule=rule), ensure_ascii=False))
        return 0
    if args.rule_expire is not None:
        try:
            runtime.expire_rule(args.rule_expire)
        except SelfError as error:
            print(json.dumps(dict(ok=False, code=error.code), ensure_ascii=False))
            return 1
        print(json.dumps(dict(ok=True, expired=args.rule_expire), ensure_ascii=False))
        return 0

    if args.note_show:
        print(runtime.notebook.render())
        return 0
    if args.note_topic:
        try:
            runtime.set_topic(args.note_topic)
        except SelfError as error:
            print(json.dumps(dict(ok=False, code=error.code), ensure_ascii=False))
            return 1
        print(json.dumps(dict(ok=True, topic=runtime.notebook.topic), ensure_ascii=False))
        return 0
    if args.note:
        try:
            runtime.add_note(args.note)
        except SelfError as error:
            print(json.dumps(dict(ok=False, code=error.code), ensure_ascii=False))
            return 1
        print(json.dumps(dict(ok=True, entries=len(runtime.notebook.entries)), ensure_ascii=False))
        return 0
    if args.note_question is not None:
        runtime.set_open_question(args.note_question)
        print(json.dumps(dict(ok=True, open_question=runtime.notebook.open_question), ensure_ascii=False))
        return 0

    if args.extract or args.extract_apply:
        try:
            proposal = runtime.extract(apply=args.extract_apply)
        except SelfError as error:
            print(json.dumps(dict(ok=False, code=error.code), ensure_ascii=False))
            return 1
        except x2_model.ModelError as error:
            print(json.dumps(dict(ok=False, code=error.code,
                                        stage=getattr(error, 'stage', '')), ensure_ascii=False))
            return 1
        print(json.dumps(dict(ok=True, applied=args.extract_apply, **proposal), ensure_ascii=False))
        return 0

    if args.say:
        try:
            reply = runtime.say(args.say)
        except SelfError as error:
            print(json.dumps(dict(ok=False, code=error.code), ensure_ascii=False))
            return 1
        except x2_model.ModelError as error:
            print(json.dumps(dict(ok=False, code=error.code,
                                        stage=getattr(error, 'stage', '')), ensure_ascii=False))
            return 1
        print(reply)
        return 0

    print('直接回车退出。')
    while True:
        try:
            text = input('你：').strip()
        except (EOFError, KeyboardInterrupt):
            break
        if not text:
            break
        try:
            print('书瑶：' + runtime.say(text))
        except (SelfError, x2_model.ModelError) as error:
            code = getattr(error, 'code', type(error).__name__)
            print('（失败：%s）' % code)
            if code in ('MODEL_BUDGET_EXHAUSTED', 'MODEL_CREDENTIAL_MISSING'):
                break
    return 0


if __name__ == '__main__':
    sys.exit(main())
