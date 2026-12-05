# 试用卡：CEE-1 离线认知内核

本片交付 **零真实模型调用** 的认知内核：事件、认知、演化操作、校验、检索、撤回、重放。
独立包 `cee/`，不依赖 Life Engine 核心或任何宿主。

## 它是什么

- 三个值对象：`ExperienceEvent` / `CognitionRecord` / `EvolutionOp`
- 写入校验 V1–V10（含否定句/引语/条件句守卫）
- 只追加 JSONL + 确定性归约 + `replay(up_to)` 回滚
- 情境检索：scope + 标签 + 词面 + 1200 字节预算
- 公共 API 只在 `cee/__init__.py` 导出

## 怎么亲手验（离线，不需要密钥）

```powershell
$root = "$env:TEMP\cee-demo"
py -3.12 -m cee.cli --root $root add-event --agent agent-a --content "我写代码的时候别弹消息"
# 写一个提案文件 proposal.json（示例见下）
py -3.12 -m cee.cli --root $root submit --agent agent-a --proposal proposal.json
py -3.12 -m cee.cli --root $root state
py -3.12 -m cee.cli --root $root retrieve --query "我在写代码"
py -3.12 -m cee.cli --root $root retract --id cog-000001 --reason "用户改口"
py -3.12 -m cee.cli --root $root state
py -3.12 -m cee.cli --root $root replay --up-to 1
```

`proposal.json` 示例：

```json
{
  "action": "create",
  "scope": "user",
  "context_tags": ["写代码", "专注"],
  "claim": "用户写代码时可能不想被打断",
  "evidence": [{"event_id": "evt-000001", "quote": "别弹消息"}],
  "reason": "明确说过",
  "requested_status": "tentative"
}
```

## 能观察到什么

1. **否定句被拒**：事件写「我不是每次都希望你提醒我」，提案 quote 写「希望你提醒我」→ `CEE_EVIDENCE_QUOTE`；
2. **引语被拒**：「我妈说…」里的句子不能当用户原话；
3. **助手的话不算证据**：只有 assistant 事件时 → `CEE_EVIDENCE_ASSISTANT_ONLY`；
4. **单次只能 tentative**：提案请求 confirmed 会被降级；
5. **撤回后检索不到**：`retract` 后 `retrieve` 不再返回；
6. **重放可回滚**：`replay --up-to 1` 能看到撤回前的状态；
7. **重启保留**：换进程再 `state` 结果一致；
8. **独立**：`tests/test_cee_boundary.py` 保证 `cee/` 不 import 核心、宿主或第三方库。

## 不能证明什么

- 模型提案的**质量**（本片不调模型，提案由人写或模拟）；
- 真实对话中的检索命中率（词面检索对同义表达有缺口）；
- 任何认知增益（CEE-3 才做对照实验）；
- 跨底座、长期人格稳定性。

## 边界

不改 Schema、不发消息、不建定时任务、不碰 `self.json` 与 Hermes 插件；`REAL_SEND = NO`。
