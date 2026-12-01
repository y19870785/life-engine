# 手动汇总的明确冲突码试用卡

当前状态只见[STATUS](../STATUS.md)，固定范围见[错误码切片合同](../planning/RR-FLUSH-ERROR-01.md)。
以下测试只创建临时合成 store，实际调用本地 CLI 子进程，不接真实 Host、模型或渠道。

```powershell
py -3.12 -X utf8 -B -m unittest discover -s tests -p 'test_hermes_memory_flush_errors.py' -v
```

可以观察到：已有 cursor 的旧策略批次已提交 Soul、但 cursor 写失败后，
新策略子进程重试返回退出码 1 及以下固定 JSON，不回显正文、路径或异常细节：

```json
{"ok": false, "failure_code": "MemoryIdempotencyConflict"}
```

失败没有成功状态或回执，不报告没有新轮次。Soul 历史记录、实际集合 revision、
全部 memory_operations、state 与原 cursor 字节保持不变。运行代次可能变化，
不能据此宣称整个数据库零写入。同版本提交成功但 cursor 写失败后，CLI 重试仍复用记录，
正常推进原游标；随后重复调用才正常返回 `NO_PENDING_TURNS`。

白名单仅包含精确 MemoryFailure 枚举的 `MemoryQueryIncomplete`、
`MemoryHistoryNotAppendOnly` 和新增冲突码；非枚举、未知/污染 code、其他 Memory 错误、
World/存储错误、I/O 和普通异常继续返回 `FLUSH_FAILED`。已有前置游标/布局错误保持原码。

该冲突码只说明同一幂等身份对应不同请求内容，不能单凭此码认定一定由升级造成。
本片不自动重试、清游标、换 identity、回退旧算法、改历史回忆或恢复数据；
也不证明真实体验、损坏诊断、跨进程原子性或 Host 验收。
