# STATUS — 单一当前状态入口

更新：2026-12-02。**本页是唯一状态源**；其他文档链接到本页，不复制状态块。
逐切片的历史证据流水见 `docs/history/SLICES.md`（待迁）与各 `planning/`、`trials/` 原件。

## 一句话

项目最高目标是 Agent 的**活人感**：长期记得共同经历、有延续的关系、有自己的世界。
当前第一个可亲手体验的完整闭环是 **X2**：退出扮演后仍记得那段经历，说清它的来源，
并明确知道那是扮演；可以关掉进程再重开。

## 已合入 main

| 提交 | 内容 |
|---|---|
| `7ef9ebd` | LE-RESET-01 审计、体验优先路线与能力证据矩阵（#64） |
| `9fd861d` | X2-A 离线隔离聊天与跨进程回忆闭环（#65）：`tools/experience_x2.py` + Web 入口；CI 四矩阵 SUCCESS |
| `5e0b0ae` | X2-B 真实模型接入（#68）：单一受控出口、三重硬预算、模型失败不写半轮；CI 四矩阵 SUCCESS |
| 本提交 | 回忆录 Core 与 Hermes 记忆 provider 加固：写入安全门、Owner 完整有界扫描、游标/追加证明、检索与摘要质量、flush/manage/eval 工具；全量 923 项 OK（skipped=4） |
| `3fa3bd6` | CI 修复：冻结语料固定为 LF（Windows 检出曾把它转成 CRLF，导致 `CORPUS_HASH_MISMATCH`） |
| 本次合并 | CI 修复：Windows 8.3 短路径（`RUNNER~1`）下测试比较改为两侧 `resolve()`，断言语义不变 |

接手规划见 [LEAD-PLAN-2026-12-02](planning/LEAD-PLAN-2026-12-02.md)。

## 当前裁定

| 项目 | 状态 |
|---|---|
| X2-A 离线 L1 | `MERGED / USER_TRIAL_PENDING`。试用卡：[X2-A](trials/X2-A.md) |
| 回忆录 Core | `MERGED`：写入安全门、完整有界扫描（超预算 `QUERY_INCOMPLETE`）、游标与追加证明；923 项测试覆盖 |
| Hermes 记忆 provider | 代码已在本仓库（`integrations/hermes_memory/`）；安装与真实模型体验仍未在 main 上验收 |
| X2-B 真实模型 | `MERGED`：单一受控模型出口，只有已接受回忆进入提示；模型失败不写半轮。试用卡：[X2-B](trials/X2-B.md) |
| 连续使用（归档存储） | `MERGED`：`--name` 同名即同一段关系，重开 `resumed: true`；工具演进不作废记忆，runtime 变更仍需显式升级 |
| 自备角色卡 | `MERGED`：`--character` 接受简易 JSON 或已安装的角色卡计划；按词面选世界书、有字节上限；卡的 `system_prompt`/`post_history_instructions` 不进入提示 |
| 页面提示 | `MERGED`：每个阶段显示下一步与"不点会怎样"；标题/说明按真实模式显示 |
| 她自己的世界 | `MERGED`：由日期与角色名派生的稳定日程（时段/地点/活动），页面显示且进入模型提示 |
| 换说法的检索 | `MERGED`：#73。词面未命中且是明确的回忆提问时，给最近的事并标注"未必相关"（`RECENT_FALLBACK`）；其余情况保持空结果，不假装命中 |
| 撤回一条记忆 | `MERGED`：#74。召回项可"不想记得这条"，撤回后不再被召回（`hide`，数据保留、可审计、重复撤回幂等）|
| 代码更新后的升级 | `MERGED`：#75。`--upgrade` 走 `durable.upgrade`（备份、装新发布、探针、必要时迁移），失败保持旧存储可用 |
| 回想链 | 扮演 → 候选 → 显式接受 → 新进程召回；来源 `roleplay_recall`，现实性 `fictional_shared_experience` |
| 检索 | 词面命中（CJK n-gram）；同义改写仍是 `GAP`，不宣称语义能力 |
| 真实模型 | 已接入 X2 体验闭环（端点/模型/凭据引用全部来自固定配置，出网只在单次请求窗口内）|
| 预算 | 请求数 / 输入 / 输出 token 三重硬上限，账本在 fixture 之外持久化；输入按 UTF-8 字节下界保守记账，**不宣称费用已封顶** |
| 真实 Host / 渠道 / 发送 | `NOT_EXECUTED`；`REAL_SEND = NO` |
| W1 角色卡 Host 路线 | 历史 `T1_FAILED / HOST_DEPENDENCY_GAP`，本轮未重测 |
| Hermes memory provider | 代码已在 main（`integrations/hermes_memory/`）；本机安装版本与真实模型体验仍未验收 |
| 正式 Soul Continuity | M1/M1.x 门禁不变；X2 不冒充 continuation proof |
| 固定常量 | `DATA_SCHEMA = 8`、`SP-005A-living-runtime-v1`、`SP-004K-prompt-v1`，全部不改 |

## 授权与边界

2026-12-02 用户明确授权：由 lead 自主推进开发，中间环节自行决策，直到用户可亲手测试；
每日 10:00 汇报。合流既有绿色成果属于该授权范围。

该授权**不**放宽以下边界：真实发送、Schema/迁移、生产 Gateway 重启、
把扮演经历升级为现实事实、放宽既有安全拒绝断言。真实模型调用仅限本地体验闭环，
且必须有硬预算；不向任何真实渠道发送。

## 下一阶段

X2 的六个切片已完成并合入（真实模型、归档存储、自备卡、下一步提示、自己的世界、换说法兜底、撤回、升级）。
2026-12-02 外部审核发现的实测缺陷已在 #76 修复：真实模型出口的 TLS 调用、无写入 pending 的恢复、
跨进程账本互斥、空故事退出、角色身份绑定、前端明确拒绝后的重放、归档容量，以及 Windows 测试环境污染。

仍待取得证据的两项：

1. **真实模型的成功回复**：传输已用真实标准库客户端对 `api.deepseek.com` 验证（401），
   但成功回复需要用户密钥，目前没有。
2. **跨进程预算的真实并发**：已有两进程共享账本、合计不超上限的测试，未做更高并发压测。

之后再按 [体验差距](reviews/LE-RESET-01-USER-EXPERIENCE-GAP.md) 的十个场景逐条记录人工验收，
机械项与体验项分开计，未观察的写 `未观察`。
