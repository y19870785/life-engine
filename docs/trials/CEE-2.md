# 试用卡：CEE-2 反思闭环与情境注入

本片把模型接进 CEE：触发 → 提案 → 程序校验 → 落盘 → 下轮检索注入。
模型只经 `ModelPort`，离线可用文件模型验证全流程。

## 怎么亲手验（离线，不需要密钥）

```powershell
$root = "$env:TEMP\cee2-demo"
$model = "$env:TEMP\cee2-model.json"

py -3.12 -m cee.cli --root $root add-event --agent agent-a --content "不是的，我只是那天忙"

# 模型回复（也可以换成真实模型的输出）
@'
{"action":"create","scope":"user","context_tags":["忙","专注"],
 "claim":"用户忙的时候可能不想被打扰",
 "evidence":[{"event_id":"evt-000001","quote":"我只是那天忙"}],
 "reason":"明确纠正过一次","requested_status":"tentative"}
'@ | Set-Content $model -Encoding UTF8

py -3.12 -m cee.cli --root $root reflect --agent agent-a --fake $model
py -3.12 -m cee.cli --root $root state
py -3.12 -m cee.cli --root $root inject --query "我今天很忙"
```

输出应看到：

```
【她目前的认知（按情境使用，不要念出来）】
- [暂定][忙、专注] 用户忙的时候可能不想被打扰
```

## 能观察到什么

1. **门控生效**：只有 1 条普通事件时 `reflect` 返回 `skipped`，模型零调用；
2. **纠偏词触发**：`不是的…` 会触发反思；
3. **非法 JSON 丢弃**：模型返回非 JSON → `CEE_PROPOSAL_INVALID`，不落盘；
4. **否定句拒绝**：quote「希望你提醒我」对上「我不是每次都希望你提醒我」→ `CEE_EVIDENCE_QUOTE`；
5. **暂定标注**：注入文本带 `[暂定]`，不是"事实"；
6. **撤回后消失**：`retract` 后 `inject` 返回空；
7. **短标签命中**：标签「忙」能匹配「我今天很忙」。

## 接真实模型（可选，需密钥与预算）

```powershell
py -3.12 -m cee.cli --root $root reflect --agent agent-a --config $env:USERPROFILE\.life-engine-x2\model.json
```

走 `x2_model` 的受控出口与账本；本片没有跑真实模型，费用与效果未验证。

## 不能证明什么

- 真实模型提案的**质量**（会不会过度概括、会不会给 noop）；
- 注入对真实对话决策的影响（CEE-3 才做对照）；
- 长期使用中的认知漂移。

## 边界

不改 Schema、不发消息、不碰 Hermes 插件；`REAL_SEND = NO`。
