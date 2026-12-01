# 追加历史与汇总顺序试用卡

当前开发状态只见[STATUS](../STATUS.md)，设计合同见[追加历史切片](../planning/RR-FLUSH-APPEND-01.md)。
以下测试均创建并清理临时合成 store，不读真实用户数据，不连接 Hermes、模型或渠道。

```powershell
py -3.12 -X utf8 -B -m unittest discover -s tests -p 'test_memory_owner_append_scan.py' -v
py -3.12 -X utf8 -B -m unittest discover -s tests -p 'test_hermes_memory_flush_append.py' -v
```

可以观察到：即使新轮次的 Core 创建时间与旧轮相同、时间倒退或随机 ID 更小，
第二批摘要仍只包含新轮次，重复调用没有新摘要。顺序来自授权 Scope 的既有审计创建顺序，
不会以角色时间线或墙钟推断先后。

已处理轮次删除后再新增、隐藏再恢复、候选接受/拒绝、替代或受众编辑等合法历史，
将明确拒绝汇总。服务错误为 `MemoryFailure.HISTORY_NOT_APPEND_ONLY`，手动 CLI 输出
`ok=false`、`failure_code=MemoryHistoryNotAppendOnly` 并非零退出。拒绝前不新建 Soul 回忆，
不改变 flush 游标字节。损坏审计则保留存储损坏错误，不伪装合法编辑或没有新轮次。

完整记录扫描和审计扫描共用预算；原始行、文本/blob 字节和协作式时间上限不足时，
报 `MemoryQueryIncomplete`，不使用部分数据。每条纯追加记录通常消耗一条记录加一条审计，
默认 10000 行预算通常最多容纳约 5000 条纯追加记录；其他预算可能更早触发。
时间检查不抢占 SQLite 内部执行或锁等待，字节预算也不是 Python 内存峰值承诺。

**已编辑历史会持续拒绝汇总，重试不能恢复。** 本片没有自动恢复、重置、迁移或重放，
也不修正此前已产生的错漏摘要。当前仅支持单 store 串行使用；不证明扫描到 Soul 写入
之间的跨进程原子性、真实 Host 体验、自然召回或用户最终感受。
