# 完整读取或明确失败：本地合成试用卡

当前状态只见 [STATUS](../STATUS.md)，实现范围见[任务书](../planning/RR-QUERY-COMPLETE-01.md)。

## 怎样亲手验

在仓库根目录用 Python 3.12 运行；所有案例自行创建并清理临时合成 store，不读取真实 Profile：

```powershell
py -3.12 -B -X utf8 -m unittest discover -s tests -p test_memory_owner_scan.py -v
py -3.12 -B -X utf8 -m unittest discover -s tests -p test_hermes_memory_complete_scan.py -v
```

## 能观察到什么

- 旧 `query` 默认仍返回至多20条，显式上限100不变；Owner 完整扫描能读完102条。
- Provider 第一批25条、后续第26条及累计102条都能汇总，游标只在完整扫描成功后推进。
- Soul 回忆中位于随机 ID 排序第102位的目标也能参与原有召回排序。
- 空集、恰好行预算且到 EOF 能成功；多一行、UTF-8字节超限、时间截止明确失败。
- 被屏蔽或资格过滤掉的 SQL 候选同样计入资源预算；失败不返回部分结果。
- 扫描预算不足时 `MemoryFailure.QUERY_INCOMPLETE` 的值为 `MemoryQueryIncomplete`；
  手动 flush CLI 退出1并报告此码，不声称 `NO_PENDING_TURNS`。
- 失败前后的 Soul 回忆记录和现有 `flush.json` 字节保持一致。

## 已知不能证明什么

扫描硬上限10000个 SQL 候选原始行、16MiB原始行文本/blob、10秒协作式时间预算；
参数只可降低。时间检查在执行、fetch与行处理边界发生，不抢占 SQLite 内部执行或锁等待；
原始行字节预算也不是整个 Python 进程的内存峰值保证。

本切片只修完整读取，未优化摘要或相关性；全问句、同义问题、无关问题仍可能表现不好。
扫描结束至写 Soul 的过程仍要求单 store 串行使用，不承诺跨进程原子性；
游标遇到迟到记录或删除、重排的可靠性另行处理。本试用不证明真实 Host、模型或发送。
