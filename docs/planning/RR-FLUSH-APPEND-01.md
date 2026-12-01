# RR-FLUSH-APPEND-01：授权审计顺序与保守追加历史校验

当前进度只见[STATUS](../STATUS.md)。本片依赖[损坏游标切片](RR-FLUSH-CURSOR-01.md)验收，
先收齐其全量终态，源码解除冻结后才实施；先于P3检索改进。

## 已复现问题与依据

只读合成审计rr-flush-order-audit-01：删除旧轮后新增轮，总数恢复旧count会静默漏记；
注入相同Core创建时间及较小新ID，按时间/ID重新排序会漏新轮、重复旧轮。
用户at倒序仅影响provenance，不直接改Core创建时间，不把它作为漏洞复现。
设计复核原件APPEND-ONLY-DESIGN-REVIEW.md认可使用既有memory_operations，不引入布局或迁移。

## 最小实施合同

- Owner完整扫描新增显式 `append_only=True` 模式，默认False的旧行为和旧query不变。
  参数严格bool；True仅允许query精确空串、history=False，不允许用过滤后的子集伪装追加全集。
- 沿用一个授权事务及四元Scope检查/guard，完整读取当前可见记录和同Scope既有memory_operations。
  Provider不直接读SQL；审计归属按已授权world/timeline绑定，禁止跨域记录参与证明。
- 追加模式先读取同Scope全部原始memory行建引用映射，包括candidate/hidden/tombstone，
  内部沿用load/validate，不向调用者返回不可见记录；默认False的SQL保持不变。
  这样合法非可见历史不被错判为审计悬空。全部raw行同样计预算。
- 审计按全局sequence递增，允许其他Scope造成的sequence间隔。Scope内revision须连续1..N；
  数量、重复revision、重复create ID、缺审计或跨Scope引用等不一致按存储损坏处理。
  合法hide/unhide等审计可重复memory_id，不当作损坏；未知action不伪装成合法历史。
- 最小出生关系校验：create为新ID且无前驱；accept/reject/supersede/audience_change为新ID，
  前驱已出现且与raw记录前驱一致；hide/unhide/delete的目标必须已出生。
  delete既有审计前驱为NULL可合法，不据此误判；不扩展为完整生命周期回放或防篡改协议。
- 只有完整证明全部是create、集合revision等于完整可见记录数、audit ID与records双向一一对应才成功。
  合法delete/hide/unhide/candidate/accept/supersede等非纯追加历史明确HISTORY_NOT_APPEND_ONLY失败。
  不过滤掉非create审计，不用回忆摘要推断已处理成员，也不重置游标。
- 返回记录按审计创建sequence排列，version绑定此模式与排序；Provider只有flush请求该模式，
  移除flush现有created_at二次排序。Soul recall继续普通完整扫描，其他来源/候选/遗忘语义保持。
- 审计fetch/处理也逐行受预算和协作deadline覆盖。与records共用max_rows/max_bytes总预算；
  因而N条纯追加记录约消耗2N行，默认10000原始行上限约容纳5000条。不得无界fetchall。
  不改预算常量。SQLite内部执行、排序/扫描与锁等待仍不是抢占式硬墙钟保证。
- CLI只安全透传固定新失败码；任何失败不新建Soul回忆、不推进flush游标。

不改DATA_SCHEMA/Signature/Template、持久表或cursor结构；新失败枚举不是Schema迁移。
标准库实现，不弱化旧安全断言，不接Host/模型/发送。失败分类细节若遇确实歧义先向root报告。

## 验收与证据

新增独立测试及试用卡：正常append/重试；同创建时间及ID逆序；唯一时间回退；删除旧轮再新增。
前两种时间重排应正常读取新轮，删除/隐藏/接受/替代等合法历史变动须明确拒绝且保持Soul/cursor。
测试Owner-only、Scope隔离/全局seq合法gap、mode=False不变、非法参数、history/query拒绝；
缺audit/重复或错revision/ID映射；元数据阶段行/UTF8字节/时间超预算无部分结果。
保留旧全部拒绝断言与固定v1语料，新增行为均测试；原复现、新局部、独审、冻结源和统一全量分别留证。

## 产品边界

此方案只支持可证明的纯追加RP历史。合法修改过历史的World会持续拒绝汇总，
“再试一次”不能恢复；本片不提供恢复、迁移或自动重放。
正常旧count仍表示先N次创建，但既有错漏摘要不自动修复，也不宣称重建任意旧历史。
不承诺扫描结束到Soul写入跨进程原子性；继续单store串行使用。
本证明基于正常受控Core操作及其既有审计，不把同权限可写日志当作防篡改或反恶意管理员证据。
这是避免静默漏记的保守边界，不是完整的历史编辑产品体验；该体验另立设计。
