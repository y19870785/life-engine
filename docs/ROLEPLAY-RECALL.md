# 角色扮演回忆录（ROLEPLAY_RECALL）

当前状态见 [STATUS](STATUS.md)。本文描述本地 Core 契约与试用边界。
`REAL_SEND = NO`。本文件描述数据契约与试用方法，不构成 Host 执行授权。

## 它解决什么问题

Agent 可以进入角色扮演（cosplay），用角色卡体验世界书、开场白和不同角色；
**退出或切换之后，Soul 仍然记得这段经历，并且明确知道那是扮演。**

三件事必须同时成立：

1. **记得** —— 退出后在新会话里能读出这段经历
2. **知道是扮演** —— 标记为虚构共同经历，不会被当成真实发生过的事
3. **不串味** —— 只把有界摘录登记为虚构扮演回忆，不把整批对话复制进 Soul 或升级为现实事实

## 数据契约

一条回忆录就是 Soul World 里的一条普通记忆，额外带三项语义：

| 字段 | 值 | 含义 |
|---|---|---|
| `provenance.source_type` | `roleplay_recall` | 来源就是一次角色扮演 |
| `provenance.reality_status` | `fictional_shared_experience` | 虚构的共同经历 |
| `provenance.source_world_id` | 扮演世界的 id | 记得"来自哪个扮演世界" |
| `memory.kind` | `shared_experience` | 共同经历 |
| `audience` | `SOUL` | 只有 Soul 自己看得到 |
| `canon_status` | `candidate` → `accepted` | 默认候选，显式接受后才进入正常检索 |

正文格式（确定性，相同输入相同文本）：

```text
[角色扮演回忆]
我在角色扮演中扮演了「<角色名>」。
扮演世界：<world id>
时间：<start> → <end>
交互轮次：<n>
期间记得的事：
- <主题片段>（至多 8 条，每条至多 200 字节）
这是一次角色扮演经历，不是真实发生过的事实。
```

上限：正文 4,000 UTF-8 字节；来源引用 512 字节；主题片段 8 × 200 字节。

## 允许与禁止

**允许**

- Owner 把一次 RP 会话的派生摘要登记进 **该 Soul 自己的 Soul World**
- 源世界必须是同一 Owner / 同一 Soul 下的 **ROLEPLAY** 世界
- 记录至多 8 条**短主题片段**，用于说明"经历了什么"

**禁止（均有测试锁定）**

- 把回忆录写进 RP World（目标必须是 Soul World）
- 源世界是 Soul World 或其他非 ROLEPLAY 世界
- 把 `reality_status` 改成 `observed_real_world_fact` 或 `user_claimed_fact`
  （领域层与 Memory 层**双重拒绝**）
- 携带 `source_session_id`（首版不支持，避免读路径跨世界查表）
- 无界复制 RP 对话：只能保留受限主题片段；provider 可直接抽取原句的一部分，不保证脱敏或不含原文
- 复用 `SourceType.BRIDGE` 绕过 —— Bridge 仍然**不能**写目标 Memory

## 关键设计：读路径不回查源世界

`validate_record` 对回忆录只做**结构校验**，不查源世界是否存在。
原因：如果读路径回查，那么源 RP World 一旦归档或删除，既有回忆录就会在读取时被判为损坏
（`STORAGE_CORRUPT`），Soul 会"忘记"自己演过什么。源世界的真实性在**写入时**校验一次。

副作用是好的：**删掉 RP 世界的数据，Soul 依然保留这段回忆**。

## 遗忘与删除

`forget` 删除的是 **Soul 侧的回忆录**，不会删除 RP 世界里的原始对话。
两者是不同真源：回忆录是 Soul 的总结，RP 数据是扮演现场。
如需彻底删除扮演现场，要用 RP 世界自己的删除路径（当前未在本次实现范围）。

遗忘还有来源封锁边界：provider同角色多批次使用相同来源引用，Core删除会封锁该来源的新写入。
因此不能把“已删除这一条”理解成“之后该角色仍能照常汇总”。本地合成观察中另一批既有回忆仍可读，
新轮次保留但后续汇总明确拒绝、不推进游标。不能自动换source或identity绕过；
面向单段经历的来源粒度与恢复需独立设计，当前范围见[STATUS](STATUS.md)。

## 不违反冻结的架构

`SP-006S0` 要求"显式 grant、有界投影、来源语义不提升"：

- **显式**：写入需要 Owner 上下文；候选还要显式 accept
- **有界**：8 条 / 4,000 字节 / 单条 200 字节
- **来源语义不提升**：`fictional_shared_experience` 是域内终值，两层校验都不允许改

`DATA_SCHEMA = 8` **未变**：`provenance` 是单列 JSON，新增来源语义不需要迁移。

## 试用卡

### 怎么跑

在仓库根目录，Windows PowerShell，Python 3.12：

```powershell
py -3.12 -X utf8 examples/cosplay_recall_trial.py init
```

记下输出里的 `sandbox` 路径，设为 `$s`（只替换引号内容）：

```powershell
$s = '把 init 输出的 sandbox 路径粘贴到这里'
py -3.12 -X utf8 examples/cosplay_recall_trial.py play --sandbox $s
```

`play` 会在角色扮演世界里写入 3 句合成对话。想换个角色名可以加 `--character '名字'`（在 `init` 时给）。

**关掉这个 PowerShell 窗口，重新打开一个**（这一步就是为了证明跨进程）：

```powershell
$s = '同一个 sandbox 路径'
py -3.12 -X utf8 examples/cosplay_recall_trial.py exit-cosplay --accept --sandbox $s
py -3.12 -X utf8 examples/cosplay_recall_trial.py recall --sandbox $s
```

`recall` 会开一个**新的 Soul 会话**，打印 Soul 现在记得的东西。

### 你应该看到

- `soul_memories[0].content` 里是那段扮演摘要，末尾有
  `这是一次角色扮演经历，不是真实发生过的事实。`
- `reality` 是 `fictional_shared_experience`
- `source_type` 是 `roleplay_recall`
- `from_world` 指向刚才那个扮演世界

### 反例也要试

```powershell
py -3.12 -X utf8 examples/cosplay_recall_trial.py forget --sandbox $s
py -3.12 -X utf8 examples/cosplay_recall_trial.py recall --sandbox $s
```

遗忘后 `soul_memories` 应为空，且再次召不回。

再试候选路径（不带 `--accept`），使用新建的独立试用实例，避免复用已接受或已遗忘对象的幂等状态：

```powershell
py -3.12 -X utf8 examples/cosplay_recall_trial.py init
$candidateSandbox = '把这次 init 输出的新 sandbox 路径粘贴到这里'
py -3.12 -X utf8 examples/cosplay_recall_trial.py play --sandbox $candidateSandbox
py -3.12 -X utf8 examples/cosplay_recall_trial.py exit-cosplay --sandbox $candidateSandbox
py -3.12 -X utf8 examples/cosplay_recall_trial.py recall --sandbox $candidateSandbox
```

此时 `soul_memories` 应为空（候选不进正常检索），再接受并读取：

```powershell
py -3.12 -X utf8 examples/cosplay_recall_trial.py accept --sandbox $candidateSandbox
py -3.12 -X utf8 examples/cosplay_recall_trial.py recall --sandbox $candidateSandbox
```

### 清理

```powershell
py -3.12 -X utf8 examples/cosplay_recall_trial.py reset --sandbox $s
py -3.12 -X utf8 examples/cosplay_recall_trial.py reset --sandbox $candidateSandbox
```

`reset` 只接受带试用标记、且位于系统临时目录内的实例。

### 明确不能证明什么

- **不是真实对话**：输出固定 `MODEL_NOT_CONNECTED`，没有模型参与，不能据此判断"像不像她"
- **不是 Host 验收**：没有插件加载、没有真实发送
- **不是长期记忆**：只有你显式 `exit-cosplay` 时生成一条；没有自动提取
- **不是完整酒馆兼容**：世界书/宏的兼容子集在角色卡那条线，本次不涉及

## 验收标准

| 编号 | 检查 | 方式 |
|---|---|---|
| R1 | 回忆录只能写进 Soul World | `test_recall_rejects_roleplay_target_instead_of_soul` |
| R2 | 源世界必须是 ROLEPLAY | `test_recall_rejects_non_roleplay_source_world` |
| R3 | 来源语义不可提升 | `test_recall_rejects_reality_upgrade_attempt` |
| R4 | 不接受源会话引用 | `test_recall_rejects_source_session_reference` |
| R5 | 源时间线必须匹配 | `test_recall_rejects_timeline_mismatch` |
| R6 | 候选不进正常检索 | `test_recall_is_candidate_until_accepted` |
| R7 | 保持虚构共同经历 | `test_recall_keeps_fictional_shared_experience_and_source_world` |
| R8 | 正文声明扮演边界 | `test_recall_body_states_the_roleplay_boundary` |
| R9 | Core 使用调用方提供的有界片段，不自动复制源世界整段对话 | `test_rp_memory_text_is_not_copied_into_soul` |
| R10 | 遗忘后不复活 | `test_forgotten_recall_stays_forgotten` |
| R11 | 退出扮演后仍可读 | `test_recall_readable_after_leaving_cosplay` |
| R12 | Bridge 边界不变 | `test_bridge_source_still_denied` |
| R13 | 回忆录时间取经历而非写入时刻 | `test_provenance_time_is_the_experience_not_the_wall_clock` |
| R14 | 重复退出不产生重复回忆录 | `test_repeat_exit_does_not_duplicate_the_recall` |
| R15 | Prompt 控制段标注扮演边界 | `test_control_marks_roleplay_recall` |
| R16 | 回忆录在 Prompt 里有独立 item kind | `test_recall_item_uses_its_own_kind` |
| R17 | 正文确定性且有界 | `test_digest_is_deterministic_and_bounded` |

对应测试入口为 `tests/test_roleplay_recall.py`；数量以实际运行输出为准。
`R15`–`R16` 覆盖 `runtime/life_engine/prompt_runtime.py` 的改动；
其余覆盖 `runtime/life_engine/roleplay_recall.py` 与 `memory_runtime.validate_record`。

## 后续（未实现）

- 会话边界汇总：Core试用工具使用手动 `exit-cosplay`；provider提供会话结束时的确定性汇总钩子，
  并非模型语义提取。历史安装验证与本轮源码部署范围见[STATUS](STATUS.md)，接入方法见
  [Hermes 记忆 provider](HERMES-MEMORY-PROVIDER.md)。
- 长时检索：当前只有"显式生成的回忆录"，没有跨世界的时间衰减检索
- 关系演进：属于 M3，未开始
