# RR-QUERY-COMPLETE-01：Provider 查询完整性

任务依据是[后续规划及用户自主实施授权](ROLEPLAY-RECALL-NEXT-PLAN-2026-10-22.md)。
当前进度只见 [STATUS](../STATUS.md)。安全写门全量未结束前不改本任务源码。

## 问题与证据

2026-10-22 在P0冻结快照和临时合成数据中，25条轮次经默认query只返回20条，
Provider将游标记为20；后续新增第26条也没有新汇总。证据见私有基线审核
`rr-p0-01/BASELINE-REVIEW/`。Soul recall同样先拿随机memory_id的前20条再排序。

目标是“完整读取或明确失败”，不是只把默认limit调大。

## 最小实施方案

新增精确Owner上下文专用的 `scan_owner_memory`，旧 `query` 默认20、MAX_LIMIT=100、
既有会话查询和安全拒绝语义保持。只在一个现有repository.transaction内：

1. 按原锁顺序authorize(owner=True)及tx.guard，用四元Scope SQL限定查询。
2. 逐行扫描，沿用解码、validate_record、blocked、available/lineage资格检查。
3. 在资格过滤前统计每个SQL候选原始行和原始文本/字节值的UTF-8字节量。
4. 真正读到SQL末尾才返回完整结果，复用不可变MemoryQueryResult即可。
5. 达到预算且仍有下一行、字节超限或协作式时间截止，明确QUERY_INCOMPLETE并丢弃部分结果。

初始硬上限：10000个原始候选行、16MiB原始文本/字节、10秒协作式扫描预算。
参数只可调低，拒绝bool、非整值和越界；执行/fetch/行处理前后检查时间。
锁等待及SQLite内部执行不是抢占式硬墙钟保证；字节量也不代表整个Python对象内存峰值。
其他解码/损坏/控制/授权错误保留其原有失败语义，不归并成无数据或预算错误。

Provider的flush与recall共同使用新完整读取入口。失败时不得写部分Soul回忆录或推进
flush.json；CLI不得报告NO_PENDING_TURNS。保留可诊断的失败码，不输出原始聊天。
成功后沿用现有排序与批次语义，不在此任务里修改摘要或召回质量策略。

单事务完整读取减少了跨页栅栏复杂度，本任务不建立HMAC分页token协议。
仍须遵守现有单store串行使用：扫描关闭到写Soul之间不是多进程原子事务。
超过预算明确不完整，不宣称支持无限历史。持久计数游标迟到/删除问题另立任务，不隐式迁移。

审核补充的证据边界：失败不写入指已初始化store上的Soul回忆及flush游标；
ensure仍可能更新运行代次，不承诺全部数据库元数据零写入。
现有Hermes宿主封装会隔离异常并返回空串，本切片未更改该接口；
底层scan和手动CLI明确失败，宿主未注入回忆不能作为完整查询成功或确实无记忆的证据。

## 验收与交付

- 25/26条、超过100条以及末尾目标均可被完整处理，不再受默认20限制。
- 空集、恰好预算行数后EOF、预算+1行分别验证，不能用返回数猜完整性。
- 被blocked/lineage过滤的候选也消耗扫描预算。
- 候选、历史、遗忘、坏行、控制状态、Owner/Scope边界与旧query拒绝集保持。
- 行数/字节/时间预算失败时，Soul记忆与flush游标字节保持不变；不把错误当空结果。
- 每个新增行为有合成正反测试；独立审核、实际试用卡、提交前全量。

不改DATA_SCHEMA、Signature、Template或持久布局，不接真实Host/模型/发送。
