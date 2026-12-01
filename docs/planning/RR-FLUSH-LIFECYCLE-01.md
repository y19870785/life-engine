# RR-FLUSH-LIFECYCLE-01：失败重试尊重回忆可见性

当前状态只见[STATUS](../STATUS.md)。依据用户持续本地开发授权，前一切片全量已通过。
反例原件：私有`rr-next-local-assessment-01/B-MANAGE-OBSERVATIONS.json`。

## 问题与策略

flush已写candidate但cursor保存失败后，Owner隐藏该candidate，再以accept重试，
现有record_recall会重放create回执并接受隐藏candidate，产生LIVE后继。
这是可信Owner调用的重试策略不一致，不声称跨用户权限绕过；Core允许Owner显式接受隐藏项的契约不改。
本调用方选择与候选管理工具一致：汇总重试不恢复隐藏内容，不把历史成功回执当作当前可见成功。

## 唯一实现范围

- 修改`runtime/life_engine/roleplay_recall.py`的record_recall调用方可见性检查；必要时增加局部辅助函数。
- 新增`tests/test_roleplay_recall_lifecycle.py`及试用卡`docs/trials/RR-FLUSH-LIFECYCLE.md`。
- 不改MemoryRuntime、存储、provider摘要/检索、来源、幂等身份、Schema/迁移或既有测试。
- 参数泄漏/空root、provider坏配置、Unicode特征另候选任务，本片不混入。

## 行为合同

1. 创建/重放后先由Owner以history=True读原目标：accept=False只允许未封锁且可取的LIVE CANDIDATE回执作为成功。
   这里不调用默认可见读来取candidate；candidate仍不进入正常召回。
   隐藏、拒绝、被其他操作替代或不可用目标失败；不重新create、不自动跟随后继。
2. accept=True：HIDDEN目标在accept_memory之前拒绝。LIVE CANDIDATE按原身份接受；
   SUPERSEDED CANDIDATE只可尝试原稳定accept身份的合法重放，不刷新身份或绕开Core拒绝。
3. accept回执后用正常可见读取验证其结果：必须为LIVE ACCEPTED回忆及原候选的直接后继，
   保持源、现实层级、kind、Soul受众及scope。不能报告其他操作后继或隐藏/删除后的旧回执为当前成功。
4. 失败使用已有显式MemoryRuntimeError/MemoryFailure.NOT_AVAILABLE，不新增任意异常文本或泄漏。
   flush现有固定通用失败码可保留；调用方失败不写游标，不做补偿删除或清source控制。
5. 正常首次candidate/accepted、同策略cursor写失败后重试、跨进程幂等不得回退。
   若之前accepted而本次请求candidate，不能把旧superseded候选报告为当前LIVE候选。
6. 只承诺单store串行操作；不借此声称跨进程并发原子性。保护已有拒绝断言，不弱化任何安全测试。

## 实施前冻结验收

- 保留真实修前反例与新增测试红结果；hide原candidate后accept拒绝且accept未被调用，无新后继/修订/operation/cursor变化。
- cursor失败后candidate正常重试与accepted正常重试复用同ID/回执，无重复写。
- accepted后继随后hidden/deleted/被其他Owner合法supersede，旧flush重试失败且不跟随链/推进cursor。
- 原candidate被其他操作accept/reject/supersede不能被汇总身份借用为成功。
- candidate模式重试遇隐藏/已替代原项明确失败；RP新轮次保留，失败业务快照与cursor不变。
- 核对虚构来源、精确Soul受众、直接前后继及原ID稳定身份，源World归档/删除不增加源存在依赖。
  源World不可用兼容只针对已有receipt重放/接受；首次新create仍须通过Core源存在检查。
- 旧roleplay_recall/flush/manage/安全测试原断言通过；必要局部、独立复审、同源全量与试用卡后交付。

所有验证只用临时合成数据，无真实Host/模型/发送；旧冻结包不重写，本片通过前不视其为新候选。
