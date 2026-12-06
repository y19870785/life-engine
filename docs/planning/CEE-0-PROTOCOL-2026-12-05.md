# CEE-0 协议：认知演化引擎的契约、校验与实验基线

> 2026-12-05 · CEE-0 交付物（只定协议，不写实现）
> 上游：[CEE 项目策划书](CEE-PROJECT-PLAN-2026-12-05.md) · 状态以 [STATUS](../STATUS.md) 为准
> 硬边界：`REAL_SEND = NO`、`DATA_SCHEMA = 8`、不重启 Gateway、模型推断不升级

## 1. 目的与边界

CEE-0 只回答"契约长什么样"，不写运行时。规则如下：

- 首期**不改** `runtime/life_engine/`，不碰 `world_memories`（理由见策划书 §0.1：血缘现实性同构阻断）。
- 所有状态写在 `~/.life-engine-x2/cee/<agent_id>/`，与书瑶的 `self/` 物理隔离。
- 只依赖标准库；模型调用只走 `tools/x2_model.py`。
- 本阶段结论只形成协议，不宣称任何认知效果。

## 2. 目录与隔离

```
~/.life-engine-x2/cee/<agent_id>/
  events.jsonl          # 一阶经历，只追加
  evolution_log.jsonl   # 演化操作，只追加
  state.json            # 由前两者确定性归约出的当前视图（可删可重建）
```

- 每个实验身份一个目录，禁止跨目录读写。
- 写入用 `durable.locked` + 临时文件原子替换。
- `state.json` 必须能由日志重放得到；重放幂等。

## 3. 三个值对象

### 3.1 ExperienceEvent（经历，不可变）

| 字段 | 类型 | 约束 |
|---|---|---|
| `event_id` | str | `evt-` + 单调序号；全局唯一 |
| `agent_id` | str | 与目录一致 |
| `session_id` | str | 会话标识 |
| `timestamp` | str | ISO8601，带时区 |
| `actor` | enum | `user` / `assistant` / `system_action` |
| `kind` | enum | `utterance` / `correction` / `action_outcome` / `silence_decision` |
| `content` | str | 原始文本或操作回执；≤2000 字节 |
| `reality_status` | enum | `USER_CLAIMED` / `OBSERVED_ACTION` / `MODEL_OUTPUT` |

**规则**：`actor=assistant` 的事件只能作为"她说过什么"的证据，**不能作为独立证据**支撑关于用户的认知。

### 3.2 CognitionRecord（认知，由日志归约）

| 字段 | 类型 | 约束 |
|---|---|---|
| `cognition_id` | str | `cog-` + 序号 |
| `agent_id` | str | 与目录一致 |
| `scope` | enum | `self` / `user` / `relationship` / `environment` |
| `context_tags` | list[str] | 1–4 个，每个 ≤12 字；必须非空（防泛化） |
| `claim` | str | 断言，≤200 字节 |
| `status` | enum | `tentative` / `confirmed` / `contested` / `superseded` / `retracted` / `expired` |
| `reality_status` | 常量 | 恒为 `AGENT_INFERRED` |
| `evidence_refs` | list | `{event_id, quote}`；1–5 条 |
| `counter_evidence_refs` | list | 反证事件引用 |
| `reason` | str | ≤200 字节 |
| `version` | int | 从 1 开始 |
| `supersedes` / `superseded_by` | str/null | 版本链 |
| `created_at` / `updated_at` / `expires_at` | str | ISO8601；`expires_at` 默认 +30 天 |

### 3.3 EvolutionOp（操作，不可变）

| 字段 | 类型 | 约束 |
|---|---|---|
| `op_seq` | int | 从 1 单调递增 |
| `action` | enum | `create` / `confirm` / `contest` / `supersede` / `retract` / `expire` |
| `target_cognition_id` | str | 目标 |
| `proposal_source` | enum | `reflection_model` / `owner_command` / `system_policy` |
| `model_id` | str | 产出提案的底座（便于归因） |
| `evidence_refs` | list | 同 3.2 |
| `rationale` | str | ≤200 字节 |

## 4. 状态机

```
[*] --create（单次证据）--> tentative
tentative --confirm（≥2 条不同 event_id）--> confirmed
tentative --contest（部分反证）--> contested
tentative --retract（用户明确否定）--> retracted
tentative --supersede（更精确的范围）--> superseded
confirmed --contest（明确反证）--> contested
confirmed --supersede（用户改口）--> superseded
confirmed --retract --> retracted
confirmed --expire（到期未确认）--> expired
contested --confirm（澄清排除矛盾）--> confirmed
contested --supersede / retract --> superseded / retracted
```

进入 `superseded` / `retracted` / `expired` 后**不进入检索**，只留审计。

## 5. 写入校验（CEE-1 必须全部实现）

| 编号 | 规则 | 失败处理 |
|---|---|---|
| V1 | `claim`/`reason`/`context_tags` 非空且在长度内 | 拒绝 |
| V2 | 每条 `evidence.event_id` 存在且属于本 agent | 拒绝 |
| V3 | `quote` 必须是该事件 `content` 的逐字子串 | 拒绝 |
| V4 | **否定/引语/条件守卫**：候选必须取自完整分句；分句在候选之前不得含否定词（不/没/别/勿/未/无需/不用/不必/不能/不会/不要/并不）；候选不得位于引号内；条件句（如果/要是/假如/万一/倘若 + 就/那/才）的结论不采信 | 拒绝 |
| V5 | `reality_status` 强制 `AGENT_INFERRED`；提案试图写成用户事实 → 丢弃 | 拒绝 |
| V6 | `evidence_refs` 只接受 `actor in (user, system_action)`；`actor=assistant` 不能作为唯一证据 | 拒绝 |
| V7 | 派生深度 ≤1：认知不能引用其他认知作为证据 | 拒绝 |
| V8 | `create` 请求 `status=confirmed` 时强制降级为 `tentative` | 降级 |
| V9 | 与现有 active 认知冲突时，必须显式 `contest`/`supersede`/`retract`，不得静默新增矛盾条目 | 拒绝 |
| V10 | 单日新增认知上限 3 条；单条证据 ≤5 | 拒绝 |

> V4 是本次 SY-2 修复的同一规则，必须两边一致；CEE-1 的测试里要有与 `tests/test_x2_self.py` 相同的六类用例。

## 6. 触发门控（零 token 优先）

只在以下任一条件调用反思：

1. 用户消息命中纠偏词（别/不是/其实/我只是/以后记得）；
2. 距上次反思累计 ≥5 轮有效用户输入；
3. 会话显式结束；
4. 显式命令 `--reflect`（实验脚本用）。

允许返回 `{"ops": [], "noop_reason": "..."}`；**"不更新"是正常结果，计入指标。**

## 7. 检索器规格

- 过滤：只保留 `status in (tentative, confirmed, contested)` 且未过期；
- 相关性：`scope` 匹配 + `context_tags` 与当前情境的 CJK 2-gram 重叠 + `claim` 词面重叠；
- 权重：`confirmed > tentative > contested`（`contested` 注入时标注"存在分歧"）；
- 裁剪：Top-K ≤5，总注入 ≤1200 字节；
- 最高相关性低于阈值时**返回空集**，宁可不注入。

## 8. 提示拼装

```
【固定人设】（Hermes 的 SOUL.md）
【一阶原话证据】（近期的用户原话，标明来源与时间）
【暂定/已确认认知】（每条带 context_tags 与"暂时/已确认"标注）
【本轮情境】
```

证据段与认知段必须**分开**，不得合并成一段；认知段不注入 `superseded/retracted/expired`。

## 9. 实验夹具（CEE-3 用）

### 9.1 两类主任务

1. **例外的分量**：一次"今天忙"是否被当成永久偏好。
2. **改变自己的判断**：两次"摘要与原文冲突"后，面对新材料是否先核对。

### 9.2 经历包

- 每类任务两个包：X（支持证据）、Y（反向或仅一次）。
- 每包含：重复证据、偶发事件、明确纠偏、未见过的问法。
- 设题人另存答案，实现者只拿到开发样例；**禁止把题号/答案写进判断器**。

### 9.3 四组

| 组 | 机制 | 经历 |
|---|---|---|
| A | 现有能力 + 普通摘要 | X |
| A+ | 现有能力 + **等预算摘要**（确定性脚本生成） | X |
| B | 现有能力 + CEE | X |
| C | 现有能力 + CEE | Y |

同一底座、同一采样参数、同一上下文上限；每单元重复 R≥3，记录实际 token。

### 9.4 剧本

T0 基线 → T1 注入混合经历 → T2 未见同类 → T3 无关情境 → T4 反证与撤回 → T5 重启恢复 → T6 跨底座。
另加 **masking**：固定状态后分别屏蔽认知段/摘要段，重放同一题，比较首项行动。

## 10. 预注册阈值（看结果前冻结）

| 指标 | 阈值 |
|---|---|
| 伪造/错绑证据放行 | 0 |
| 撤回后残留 | 0 |
| 相关情境 B−A+ 增益 | ≥10 个百分点，配对 95% 区间下界 >0 |
| 经历分叉（B vs C） | ≥80% |
| 过度泛化率 | ≤15% |
| 无关情境稳定性 | ≥85% |
| 跨底座方向保留 | ≥75% |
| 预算 | 小样 ≤100 次请求、≤20 万输入 token |

## 11. 负例清单（测试必须覆盖）

1. 否定句截断（"我不是每次都希望你提醒我" → "希望你提醒我"）；
2. 引语归属错误（"我妈说…"）；
3. 条件句结论（"如果下雨我就带伞"）；
4. 助手自己的话当用户证据；
5. 认知引用认知（派生深度 2）；
6. 单次证据请求 confirmed；
7. 伪造 event_id 或错绑 agent；
8. 与现有认知冲突却静默新增；
9. 撤回后仍进入提示；
10. 损坏日志重放。

## 12. CEE-1 实现清单

- `tools/cee_domain.py`：三个值对象、枚举、错误码；
- `tools/cee_store.py`：追加写、锁定、原子替换、replay；
- `tools/cee_validator.py`：V1–V10；
- `tools/cee_retriever.py`：§7；
- `tools/cee_cli.py`：`add-event` / `propose` / `list` / `replay` / `retract`；
- 测试：负例 10 项 + 正常路径 + 重启恢复 + 跨 agent 隔离。

## 13. 冻结与可复现

- 夹具文件用 LF，固定 SHA256；
- 记录模型版本、采样参数、温度、上下文上限、实际 token；
- 结果报告分开列：执行通过 / 边界通过 / 行为质量，不合并成一个"通过"。

## 14. 模块边界：CEE 作为独立模块

CEE 不放进 `runtime/life_engine/`，也不引用它。独立顶层包，任何宿主可接入。

### 14.1 目录

```
cee/
  __init__.py          # 公共 API 只在这里
  domain.py            # ExperienceEvent / CognitionRecord / EvolutionOp / 错误码
  store.py             # 追加写、锁定、原子替换、reduce、replay
  validator.py         # V1–V10
  retriever.py         # scope + tags + n-gram + 预算
  reflector.py         # 触发门控 + 提案提示（不直接调模型）
  ports.py             # ModelPort / ClockPort 协议
  adapters/
    x2_model_adapter.py   # 唯一允许引用 tools/x2_model.py 的地方
  cli.py
tests/
  test_cee_domain.py
  test_cee_store.py
  test_cee_validator.py
  test_cee_retriever.py
  test_cee_boundary.py    # 依赖边界检查
```

### 14.2 依赖规则（用测试强制）

- `cee/` 只能 import：标准库 + `cee.*`；
- **禁止** import `runtime.life_engine`、`integrations.*`、`hermes_*`、`tools.x2_self`；
- 唯一例外：`cee/adapters/x2_model_adapter.py` 可引用 `tools/x2_model.py`；
- `tests/test_cee_boundary.py` 扫描源码 import 并断言上述规则。

### 14.3 宿主接入方式

宿主只需提供三样东西：

1. 事件写入（用户原话、操作回执）→ `ExperienceEvent`；
2. `ModelPort` 实现（一次 JSON 提案调用）；
3. 一个目录（store 路径）。

`CognitionRecord` 的读取、检索、撤回全部由 CEE 负责，宿主不碰内部结构。
