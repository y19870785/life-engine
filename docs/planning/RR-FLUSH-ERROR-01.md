# RR-FLUSH-ERROR-01：手动汇总的明确幂等冲突码

当前状态只见[STATUS](../STATUS.md)。用户2026-10-23进一步要求有额度继续推进，
本切片延续角色回忆录可靠性主线，不重启W1/M1或真实Host。

## 问题与最小范围

P4已验证旧策略提交Soul后游标写失败，升级重试可实际发生幂等冲突。
Core已明确拒绝，手动命令却把该错误压成`FLUSH_FAILED`，不便定位。
只修改`tools/hermes_memory_flush.py`的固定错误码映射，新增独立测试与试用卡。
不改Core、provider、摘要、检索、Schema/持久布局、旧测试或拒绝语义。

## 固定契约

- 既有`MemoryQueryIncomplete`、`MemoryHistoryNotAppendOnly`透传保持。
- 仅新增`MemoryFailure.IDEMPOTENCY_CONFLICT`的固定`MemoryIdempotencyConflict`值。
- 只接受精确`MemoryFailure`枚举类型及上述白名单，不序列化任意`exc.code`或异常正文。
- 其他Memory错误、World/存储错误、I/O及未知异常仍为`FLUSH_FAILED`；`CURSOR_INVALID`等既有前置错误保持。
- 失败仍为`ok=false`、退出码1，仅输出既有失败字段，无receipt、成功状态或`NO_PENDING_TURNS`。
- 错误码仅证明同一幂等身份对应不同请求内容，不能据此认定一定由版本升级导致。
- 不增加重试、旧策略回退、清游标、换identity、改旧回忆或自动恢复。

## 实施前验收

1. 参数化覆盖三种白名单值和所有未列出的MemoryFailure；未知/污染的code仍为泛码。
   任意异常正文含合成敏感哨兵时，stdout/stderr不泄露原文、路径、异常细节。
2. 临时store按真实旧最近六条策略提交不同摘要，再注入游标写失败；
   保留已有cursor，使用实际子进程CLI重试，观察固定冲突码/exit1/stderr空。
   比较Soul历史记录、实际collection_revision、完整memory_operations、state和原cursor字节保持。
   运行代次可能变化，不把此证据写成整个数据库零写入。
3. 当前策略同版本游标写失败后真实CLI重试仍复用回执、无重复，正常推进游标。
4. 现有手动flush、P4升级/重试和安全测试断言全部保持，新增测试先保留实际修前失败。

实现后源码绑定局部回归、独立有限反例/审核、试用卡；root统一运行一次必要全量。
之前844项结果只作历史基线，不能代替本片全量。所有操作只用临时合成store，不接Host/模型。
