# RR-FLUSH-ARGUMENT-01：显式目标与安全参数错误

后续合同，当前切片完成后串行实施。状态只见[STATUS](../STATUS.md)。
实际反例在私有rr-next-local-assessment-01/B-MANAGE-OBSERVATIONS.json：
空root在已有store当前目录被当作`.`并真实汇总；未知参数通过argparse stderr回显输入。

## 唯一范围与行为

只改`tools/hermes_memory_flush.py`的参数/固定错误处理，新增独立参数测试与试用卡。
不改existing_service布局、provider/Core、游标/接受/摘要/检索、旧测试或Schema。

- root/profile-home仍显式必填，精确空或全空白在路径展开/调用existing_service前拒绝。
  不默认目标；显式`.`和合法相对路径仍可使用，不把本片扩大成路径认证。
- argparse关闭长参数缩写，解析错误与缺参/未知项统一单行JSON：
  `{"ok": false, "failure_code": "ARGUMENT_INVALID"}`，退出1，无stderr/原输入/usage泄漏。
  静态`--help`仍正常帮助、退出0。
- 解析放入main受控错误路径；只捕获普通Exception，不吞帮助的SystemExit。
- FlushError.code须精确str且只允许既有固定布局错误码与ARGUMENT_INVALID，其余映射FLUSH_FAILED，
  不透出任意异常.code/异常文本。保留精确MemoryFailure枚举诊断及旧安全/生命周期拒绝。
- 成功请求、默认candidate、显式accept及NO_PENDING_TURNS语义不变。

## 预先验收

新测试包含main依赖spy与真实CLI子进程：

1. 缺参、未知参数/缩写、空/空白root或profile，固定JSON/非零，无敏感哨兵或stderr。
   existing_service零调用；真实子进程cwd为临时已有store时空root仍不写业务/cursor。
2. 有效显式绝对/相对目标可汇总；help静态帮助且无业务打开。
3. 非白名单FlushError不泄漏，对既有布局错误/MemoryFailure白名单保留正例。
4. 不改旧断言；必要局部、独立复审、源码绑定全量与试用卡后交付。

只使用合成store/临时Profile，不访问真实Home/Host/模型；没有隐式迁移或恢复。
