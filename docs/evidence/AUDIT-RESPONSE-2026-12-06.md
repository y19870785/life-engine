# 对外部审计（Gemini，2026-12-06）的逐条回应

> 审计原文：`comprehensive_audit_report_20261206.md`（外部，未入库）
> 处理原则：先复现、再修复、不能复现的不照单修改。

## 1. 已复现并修复

| 审计项 | 复现 | 修复 | 测试 |
|---|---|---|---|
| P1-1 英文双/单引号引语逃逸 | ✅ `evidence_ok('你该找个女朋友了', '我妈说"…"')` 返回 True | `_inside_quotes` 按出现顺序两两配对；SY-2 与 CEE 同步 | `test_english_quotes_are_rejected`（两边） |
| P1-1 逗号条件句逃逸 | ✅ `'如果下雨，我就带伞'` 的结论被接受 | 条件守卫提升到整句级：整句以如果/要是…开头且含就/那/才 → 该句不采信 | `test_comma_conditional_is_rejected`（两边） |
| P1-1 EXTRACT_PROMPT 双反斜杠 | ✅ 字符串里是字面 `\n` | 改为真实换行 | `PROMPT_HAS_LITERAL` 检查 + 既有 33 项 |
| P1-2 supersedes 写成 CREATE | ✅ 旧认知仍 tentative，`superseded_by` 为空 | `validate_proposal` 返回 `payload['action']`；`reflect`/`CLI submit`/`_seed` 使用它；`reduce_ops` 把 SUPERSEDE 分支提前到 current 检查之前 | `test_supersede_retires_old_cognition` |
| P2-1 V5 未拒绝 | ✅ `reality_status=USER_CLAIMED` 被接受 | 显式拒绝为 `CEE_REALITY_DENIED` | `test_non_inferred_reality_is_rejected` |
| P2-1 过期认知仍召回 | ✅ `expires_at=2020` 仍被召回 | `retrieve(..., now=)` 过滤 `expires_at <= now`；`build_context` 透传 | `test_expired_record_is_excluded` |
| P2-1 `_today_creates` 忽略 clock | ✅ 硬读系统时间 | 透传 `ClockPort` | 由 reflect 测试覆盖 |
| P2-1 缺 confirm/contest/expire 入口 | ✅ 只有归约、无 CLI | 新增 `cee transition --action confirm|contest|expire`，confirm 要求 ≥2 个不同 event_id | `test_confirm_needs_two_distinct_events`、`test_transition_state_guard` |

## 2. 复现但本轮不修（记录为已知限制）

| 审计项 | 状态 | 原因 |
|---|---|---|
| P1-3 A 与 A+ 同构 | 确认 | 属实验设计缺陷，需 v2 重构夹具；本轮只加 `context_len` 记录便于诊断 |
| P1-3 B/C 3/4 题上下文为空、`changed_when_masked` 假信号 | 确认 | 已改为：空上下文时 `changed_when_masked=None` 并计入 `not_applicable`；探题与检索匹配需 v2 |
| P1-3 未验证 reflect 闭环 | 部分 | CEE-3 用的是夹具提案；CEE-2 有独立闭环测试，但实验未接 reflect |
| P2-1 锁外读-改-写竞态 | 确认 | `next_event_id`/`next_op_seq` 仍是跨调用两步；单进程 CLI 不受影响，多进程需重构为"append 时分配" |
| P2-2 文档转义污染 | 已修复主要位置 | STATUS 字面 `\n`、CEE-0 §14 fences/路径、PROJECT PLAN 与 HERMES provider 残词、试用卡反引号、报告死链；审计提到的 `\r`/`\t` 残词已扫除 |

## 3. 审计结论采纳情况

- **维持 CEE-3 No-Go**：同意，且其"实验设计与评分器失真，不能证明有效也不能证明无效"的判断更准确；
- **CEE-4 不启动**：同意；
- **先收口修复再谈 v2**：已按 P0 执行（代码 + 文档），v2 需重新冻结夹具与预算。

## 4. 更正审计中的一处

审计称"原报告只发现假阴性、漏掉 A/A+ 假阳性"——属实；原报告 §3.1 只讨论了 `no_contact` 的假阴性。
本轮已在报告中补充记录，但**不修改原始实验数据**（results.json 保持原样），以免事后篡改证据。

## 5. 证据

- 修复提交与本文件同 PR；
- 全量测试结果见 PR CI；
- 原始审计文件不在仓库内，本回应只记录可复核的代码与测试位置。
