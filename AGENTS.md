# AGENTS.md

给在本仓库工作的 AI Agent（Codex / DeepSeek Harness / 其他）的硬约束。
**这些是约束，不是建议。** 与 `docs/STATUS.md` 一起构成最小治理面。

## 项目与当前主线

Life Engine 是 Host-neutral 的长期 Personal Agent Runtime。
用户的原始目标是 **活人感**：长期相处后 Agent 记得共同经历、有延续的关系、
以及自己的世界。

**当前主线**：活人感 → 认知演化实验线（CEE）。角色扮演回忆录（ROLEPLAY-RECALL）
作为已交付能力保留，不再是当前主线。状态只以 `docs/STATUS.md` 为准。

三条线的状态（改状态只改 `docs/STATUS.md`，不要在这里复制）：

| 线 | 状态 |
|---|---|
| 书瑶活人感主线（SY-1~SY-6） | DELIVERED（本地 + Hermes 注入） |
| 认知演化 CEE-1~CEE-3 | CEE-3 小样 No-Go；v2 未启动 |
| 角色扮演回忆录 / 角色卡 W1 | DELIVERED / PAUSED（非主线） |
| Soul Continuity M1 写入路径 | PARKED |

## 铁律

1. **不得伪造状态。** 没跑过的测试不写 PASS；没有的 Host 证据不写 DONE。
   未完成就写 `NOT_EXECUTED` / `PENDING` / `NOT_PROVEN`。
2. **不得升级证据层级。** 本地合成 ≠ 真实 Host ≠ 真实发送。
   代码合并与 CI 绿都不代表真实 Host 验收。
3. **不得放宽既有安全测试。** 如果某项改动要求修改
   `test_story_bridge_and_audience_expansion_denied`、
   `test_memory_runtime` 的拒绝断言、或任何 `assertRaises` 的语义，
   **停下来问用户**，不要自己改。
4. **不得为通过测试而删除或弱化断言。**
5. **一次只开一条线。** 不要同时改多个未合并的子系统。
6. **每个功能切片带试用卡。** 交付必须包含"用户怎样亲手验、能观察到什么、
   已知不能证明什么"。没有试用卡的切片不算交付。
7. **单一状态源。** 当前状态只写在 `docs/STATUS.md`；其他文档用链接，不复制状态块。

## 数据与安全边界（不可绕过）

- `REAL_SEND = NO`：不得发送，不得建立定时任务，不得重启生产 Gateway。
- `DATA_SCHEMA = 8`、`Signature = SP-005A-living-runtime-v1`、
  `TEMPLATE_VERSION = SP-004K-prompt-v1`：本次工作不改这些常量。
- `SourceType.BRIDGE` 仍然不能写目标 Memory（Bridge 是 prompt-only）。
- 角色扮演内容是 `FICTIONAL` / `FICTIONAL_SHARED_EXPERIENCE`，
  永远不能升级为 `OBSERVED_REAL_WORLD_FACT`。
- 模型输出是候选数据，不是权威事实。

## 验证

正式解释器是 **Python 3.11+**；本仓库的 CI 矩阵是 3.11 / 3.12。
本机 Python 3.10 会因 `sqlite3.SQLITE_BUSY`、`hashlib.file_digest` 报错，
**不要用 3.10 的结果判断项目是否损坏**。

```powershell
# 单模块
py -3.12 -X utf8 -m unittest discover -s tests -p 'test_roleplay_recall.py' -v

# 全量（约 8–10 分钟，提交前必须跑）
$env:PYTHONUTF8='1'
py -3.12 -B -m unittest discover -s tests -q
```

提交标准：全量 `OK`，且新增/修改的每个行为都有对应测试。

## 代码风格

- 纯标准库，不引入第三方运行时依赖。
- 领域层（`domain*.py`）只依赖标准库与彼此；不引入存储或宿主 SDK。
- 不可变值对象用 `frozen=True`；失败用显式 failure code，不用裸 `Exception`。
- 注释与文档用中文，标识符用英文。
- 新增来源语义时优先**新增枚举值**，不要复用已有含义（例如不要拿 `BRIDGE`
  当回忆录用）。

## 何时必须停下来问用户

- 需要改 Schema 或迁移
- 需要放宽任何安全测试的语义
- 需要真实 Host、真实发送、真实模型调用
- 需要在产品真源（Soul World 数据）上做破坏性操作
- 发现既有文档状态与代码矛盾且无法判断哪边为准
