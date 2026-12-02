# X2-B · 真实模型接入试用卡

当前裁定只见 [STATUS](../STATUS.md)。本片把 X2 的固定离线回放换成**一个受控的真实模型出口**，
其余链路（候选、显式接受、来源、跨进程召回）保持不变。

## 它比 X2-A 多了什么

| 项 | X2-A | X2-B |
|---|---|---|
| 角色回复 | 固定回放文本 | 真实模型，按角色设定与已接受回忆生成 |
| 回忆进提示 | 不涉及 | **只有已接受、可见、来源为扮演的回忆**才进入提示词 |
| 出网 | 一律拒绝 | 只允许 `x2_model` 在单次请求窗口内出网 |
| 预算 | 不涉及 | 请求数/输入/输出 token 硬上限，账本在 fixture 之外持久化 |
| 失败 | — | 模型失败**不写半轮**、不留恢复日志，可直接重试 |

## 1. 准备配置（一次性）

```powershell
py -3.12 -I -S -B -X utf8 tools/experience_x2.py template
```

把输出存成 `~/.life-engine-x2/model.json`，改三个字段：

```json
{
  "authorization_id": "X2-B-L1-01",
  "endpoint": "https://api.deepseek.com/v1/chat/completions",
  "model": "deepseek-chat",
  "credential_ref": "env:X2_MODEL_API_KEY",
  "max_requests_total": 60,
  "max_input_tokens_total": 200000,
  "max_output_tokens_total": 30000,
  "max_output_tokens_per_request": 256,
  "max_body_bytes": 16384,
  "timeout_seconds": 60,
  "temperature": 0.8
}
```

- `endpoint` 必须 `https://`，不能带用户名/query/fragment
- `credential_ref` 只支持 `env:变量名`，**不读任何 Hermes 配置或凭据文件**
- 上限只能写小，不能超过代码里的硬顶（240 请求 / 80 万输入 token / 12 万输出 token）

然后在本会话设置密钥（只进环境变量，不写盘）：

```powershell
$env:X2_MODEL_API_KEY = "<你的 key>"
```

## 2. 启动

```powershell
py -3.12 -I -S -B -X utf8 tools/experience_x2.py start --new --model ~/.life-engine-x2/model.json
```

终端输出 `X2-B-L1.1`、fixture ID、`http://127.0.0.1:<端口>/#<口令>` 和 `mode=MODEL_CONNECTED`。
复制**整个地址**到浏览器。

## 3. 观察顺序（第一轮建议 10 分钟）

页面顶部会直接告诉你**下一步该点哪个按钮**，以及不点会怎样，例如：

- 还在扮演：提示"关掉之前点『生成候选回忆』，否则这一段不会被记住"
- 上次没收尾：提示"上次的扮演没有收尾——点『生成候选回忆』把它变成记忆"
- 有候选：提示"点『明确接受』，它才会进入跨会话记忆"
- 已接受：提示"点『结束扮演』，之后可以再开一段"

按钮之外的信息：`角色`、`归档存储（会记住）` 或 `临时存储`、当前阶段与故事数。

1. **新建扮演** → 输入合成情节：`我们在蓝灯书店找到地图，约定明天去灯塔。`
2. **记录一轮** → 角色回复应来自真实模型，且带着你刚说的细节，不是固定回放文本。
3. **生成候选回忆** → 审阅正文、来源、`fictional_shared_experience`；此时查询"蓝灯书店"应显示 `NO_ACCEPTED_RECALL`。
4. **明确接受** → **结束扮演** → 停止服务。
5. 重开（同 fixture，仍带 `--model`）→ 查询"蓝灯书店"：应看到已接受回忆。
6. **新建扮演** → 说一句自然的话，例如"还记得那家书店吗"：
   - 若模型自然提起书店，且**没有说成现实里发生的事** —— 这就是本项目的核心目标第一次可用
   - 若它硬塞细节或编造，记录到反馈里，这是 X2-C 的输入

## 4. 怎么判断"是模型在起作用"

- 回复**不是**那句固定的 `OFFLINE_REPLAY：已记录合成情节……`
- 每轮回复与上一轮语境相关，且不是模板
- 页面 `mode` 是 `MODEL_CONNECTED`

## 5. 失败时会看到什么

| 码 | 含义 | 下一步 |
|---|---|---|
| `MODEL_CREDENTIAL_MISSING` | 环境变量没设 | 重设 `$env:X2_MODEL_API_KEY` 后重启 |
| `MODEL_CONFIG_MISSING` / `MODEL_CONFIG_INVALID` | 配置文件缺失或字段不合规 | 用 `template` 重新生成 |
| `MODEL_BUDGET_EXHAUSTED` | 触到请求或 token 上限 | 账本在 `~/.life-engine-x2/ledger/`，换 `authorization_id` 才能重新计数；不要改大上限绕过 |
| `MODEL_FAILED` | 网络/HTTP/响应不可用 | 本轮**没有写入**，直接再发一次即可 |
| `NETWORK_DENIED` | 离线模式或窗口外的连接 | 检查是否漏了 `--model` |

## 6. 连续使用：同一个角色，反复打开

一条命令入口默认使用**归档存储**：

```powershell
py -3.12 -I -S -B -X utf8 tools\x2_trial.py --name 墨墨
```

- 存储位置：`~/.life-engine-x2/companion/<id>`（id 由名字派生，同名即同一段关系）
- 第二次用同样的 `--name` 启动：输出里 `resumed: true`，并提示"接着上次的记录
  （已有 N 段扮演、M 条已接受回忆）"
- 想换一段关系：换 `--name`；想把旧关系留档后重来：`--new`（旧存储改名成
  `<id>.bak-时间戳`，**不删除**）
- 页面里的 `storage` 显示 `COMPANION`（归档）或 `FIXTURE`（临时合成）

**边界**：

- 工具代码（`tools/`）演进不会作废归档存储；但 **runtime（`runtime/life_engine/`）
  变了**时，打开会报 `PACKAGE_MISMATCH`——此时需要一次显式的版本升级
  （`durable.upgrade` 已存在，尚未接到入口），不要手工改存储里的清单。
- 归档存储跳过"同一份代码"校验，只保留数据完整性校验（控制文件、安装注册表、
  路径围栏）。它证明"记忆连续"，**不证明**"同代码复现"。
- 仍然是单用户、单进程、无渠道；不做后台调度，不联网（除模型请求窗口）。

## 7. 用你自己的角色卡

`--character` 接受两种文件：

1. **简易 JSON**：`{"name": "...", "prompt": "...", "entries": [{"keys": [...], "content": "..."}]}`
2. **Life Engine 角色卡计划**（`format` 以 `life-engine-` 开头）。已装好的卡计划就在
   对应 Profile 里，例如：

   ```powershell
   py -3.12 -I -S -B -X utf8 tools\x2_trial.py --name 墨墨 `
     --character "$env:USERPROFILE\.hermes\profiles\momo\plugins\life-engine-character-card\card.json"
   ```

规则（都是硬上限，超出按此裁剪）：

- 人设正文：优先 `description` / `personality` / `scenario`；它们为空时回退到
  **常驻世界书条目**，再回退到**开场白**作为语感样本
- 世界书：按"用户这句话里出现的键"选择；常驻条目最多 2 条；合计最多 4 条、
  单条 1200 字节、整块 12000 字节；超出截断并标注"已截断"
- **卡片不能改写扮演边界**：`system_prompt`、`post_history_instructions` 一律不进入提示，
  边界文本由代码固定并在角色设定之后追加
- 卡的脚本与变量（`<UpdateVariable>` 之类）不执行，只当普通文本处理

## 8. 她自己的世界

角色不再只是"一个设定"，而是**有自己的一天**：

- 由日期 + 角色名派生的稳定日程：`上午/中午/下午/晚上/深夜`，各有时段内的位置与活动
  （例如"晚上 · 在塔顶平台，在日志上写今天的风"）
- 同一天同一时段内**稳定**：不会每说一句话就换一次场景；换时段才换
- 页面顶部显示「眼下：…」；同一行也会进入模型提示，让她能自然提起"我刚在做什么"
- 纯本地派生，不联网、不读外部日历；换角色名就换一套日程

## 9. 换种说法时会发生什么

检索是**词面**的：原词、引号里的片段、编号会命中。换成语完全不同的说法时有两种结果，
页面都会说清楚：

| 情况 | 页面显示 | 进入模型的内容 |
|---|---|---|
| 有词面命中 | `RECALL_MATCH` | 命中的回忆 |
| 没有词面命中，但这句话是**明确的回忆提问**（含"还记得 / 上次 / 之前 / 那天 / 以前"等） | `RECENT_FALLBACK` | **最近发生过的事**，前缀"（以下只是最近发生过的事，未必与这句话相关）" |
| 没有命中，也不是回忆提问 | `NO_LEXICAL_MATCH` | 什么都不放，避免编造 |
| 还没有已接受的回忆 | `NO_ACCEPTED_RECALL` | 什么都不放 |

兜底只在"用户明显在问过去"时触发，并且**标注为未必相关**——它不是同义理解，
也不改变"检索是词面"这个事实。

## 10. 撤回一条记忆

召回列表里每条回忆下方有「不想记得这条」：

- 点击后二次确认，然后这条回忆**不再被召回**（`hide`，不是物理删除）
- 数据保留、可审计：撤回有回执，重复撤回不报错也不会复活
- 只对"已接受的回忆"生效；某一轮的原话不是回忆，会返回 `NOT_A_RECALL`
- 撤回后页面诊断变成 `NO_ACCEPTED_RECALL`（没有可见回忆）

这是体验场景 U10 的**可见性撤回**，不是"局部遗忘"：如果以后要继续从同一来源记录，
仍按既有来源语义处理，本片不改变它。

## 11. 代码更新后仍能打开旧记忆

归档存储会跳过"工具与当前代码一致"的检查，但 **runtime 变了**时打开会报
`PACKAGE_MISMATCH`——这是有意的：不能让新代码直接读旧数据而不留痕。

升级方式（显式、会备份、失败保持旧存储可用）：

```powershell
py -3.12 -I -S -B -X utf8 tools\x2_trial.py --name 墨墨 --upgrade
```

- 内部走 `durable.upgrade`：备份实例 → 安装新发布 → 导入探针 → 必要时迁移 Schema
  → 一次性切换 registry
- 成功后用原命令正常启动即可，记忆仍在
- 失败返回 `UPGRADE_FAILED`，旧存储保持可用；不会自动重试或覆盖

## 12. 本片**不能**证明什么

- 不能证明回复"有活人感"。这只证明**回忆进入了提示并影响了生成**；自然度必须由你人工判断。
- 不能证明计费准确。输入 token 无法离线精确计数，账本按 UTF-8 字节下界保守记账，
  **不宣称费用已封顶**；真实账单以 provider 为准。
- 不涉及真实 Host、渠道、发送、Schema 或迁移；`REAL_SEND = NO` 不变。
- 不使用你的真实 Soul 数据；fixture 全部是合成或你本人在本片输入的内容。
