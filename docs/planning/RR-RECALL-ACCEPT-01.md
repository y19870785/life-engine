# RR-RECALL-ACCEPT-01：按目标查看与接受已有候选

当前状态只见[STATUS](../STATUS.md)。本合同在前一切片全量通过后才实施。
设计原件见私有`rr-flush-error-01/NEXT-LOCAL-OPTIONS.md`，不是执行或完成证据。

## 用户问题与范围

手动flush默认生成候选并消费游标，再执行flush --accept不会把旧候选接受。
增加`tools/hermes_memory_manage.py`的`inspect`和`accept`两个显式子命令，
填上已有候选到正常召回的操作闭环。只复用现有Core，不改flush/provider/Core、Schema或旧测试。
新测试和试用卡只使用临时合成store，不执行真实Profile/store、Host或模型操作。
不增加forget/reject/hide、浏览列表、批量操作、全文导出、自动候选选择或自动恢复。

## 输入与目标

- 两个命令都必须提供`--root`、`--profile-home`、`--memory-id`；accept还须`--expected-revision`。
  不默认选择对象、路径或操作。ID必须是规范Memory UUID4，revision为ASCII非负整数且不超过2^63-1。
  先校验参数再打开store，缺参/未知参数/错误ID或revision统一固定JSON失败，不回显原始参数或栈。
- 复用手动flush的`existing_service`检查现有当前布局和角色登记；不init、不迁移、不创建角色。
- 只用该store的Soul Owner上下文`get_memory(..., history=True)`读取指定ID，不全库SQL或跨Scope兜底。
- 必须同时符合ROLEPLAY_RECALL、FICTIONAL_SHARED_EXPERIENCE、SHARED_EXPERIENCE、精确Soul受众，
  且source_world_id/source_timeline_id与该角色在state登记的RP scope一致。不同角色同Soul也不能串目标。
- 不按角色显示名匹配，不额外查询源World今天是否仍存在；源归档/删除后的既有回忆契约保持。
- 现有布局按Profile目录basename登记character_key，并未保存完整Profile路径认证证据。
  工具必须透明说明此限制，不声称跨用户认证；Owner上下文是可信本地管理断言，不能暴露给模型构造。

## 行为与幂等

inspect只输出目标的固定元数据：memory_id、character_key、canon_status、lifecycle、
source_type、reality_status、collection_revision及superseded_by，不输出正文/路径/任意异常。
inspect可显示同Scope且来源匹配的隐藏记录元数据；不显示已遗忘/封锁目标，不能因此接受隐藏记录。
业务Memory、RP轮次与flush游标不变；运行代次/SQLite协调可能改变，不能宣称物理零写入。
元数据查看不是完整内容审核，也不代表候选已正常可召回。

accept仅针对候选原ID，调用Core.accept_memory并原样传入用户revision。
这里revision是Soul集合修订，不是单条content_version。
接受前必须显式要求原目标canon=CANDIDATE且lifecycle为LIVE或SUPERSEDED，HIDDEN一律拒绝。
Core自身accept可能把隐藏候选变为LIVE后继，不能仅靠回执后检查来实现本工具的“隐藏不复活”。
固定操作identity为`IdempotencyIdentity('hermes-recall-management', 'accept:' + canonical_memory_id)`，
与flush身份分开，仅代表新的显式Core接受操作，不能用来绕过旧flush冲突。
不自动刷新CAS、循环重试、随机换slot、追随superseded链或重新汇总。

Core接受会建立accepted后继，成功输出requested_memory_id与resulting_memory_id、回执revision、
accepted/fictional语义；不能声称原候选行原地变状态。同一原ID/原revision跨进程重复命令应复用回执。
为允许合法重放，不能预先因原candidate已superseded或revision旧就拒绝；
仍需类型/来源绑定，并由Core重放或拒绝。隐藏、遗忘或封锁目标不复活；
其他操作造成的已接受/拒绝对象不能假冒本工具成功。回执后按正常可见读取验证resulting目标仍可用，
若已隐藏/遗忘/不再可见，不得仅凭历史回执报告现在接受成功。
回执目标还须复核来源/类型/精确Soul受众及predecessor等于原候选ID；不得用别的正常记录替代。
Core的幂等fingerprint不包含expected_revision：CAS约束首次新写，已成功操作重放可复用回执而不再CAS，
即使本次传入另一个合法revision也可能重放成功。文档必须明确，不伪称每次重放都重新比较revision。

单store并发使用不在本片保证中；试用前退出所有共享store会话，竞争只依Core CAS明确失败。

## 固定失败边界

参数错误为`ARGUMENT_INVALID`；现有布局检查只透传既有FlushError固定码白名单。
未知/跨Soul/错角色/非回忆录/不可用目标统一`TARGET_NOT_AVAILABLE`，不提示其他Scope是否存在。
精确MemoryFailure.REVISION_CONFLICT与IDEMPOTENCY_CONFLICT分别输出既有固定value；
NOT_AVAILABLE与目标语义拒绝不输出详情；其余异常为`MANAGEMENT_FAILED`。
失败只输出`ok=false`与failure_code，退出码1；成功退出码0。--help可正常退出0展示静态帮助。
不放宽任何Core安全拒绝、不改变旧assertRaises或默认flush候选/重放断言。

## 实施前验收

1. 真实子进程：默认flush候选不可召回→inspect该ID→显式accept该ID/revision→正常召回恰有一条accepted后继。
2. 输出ID/前后继/回执与Core真实记录一致，来源/虚构/Soul受众不提升；RP与原flush游标不变。
3. 跨新进程重复原ID/原revision，记录/revision/operations不再增加；没有第三条后继。
   已有成功receipt时另一个合法revision也按Core语义重放，无新写入，不能误报CAS已重新检查。
4. inspect后另加合法Soul记录导致revision变化，再accept旧revision，明确冲突且候选/业务记录/游标不变。
5. 同Soul错角色（含同名角色）、跨Soul/未知ID、非回忆录、错误kind、未登记角色/旧布局均安全失败，不引导初始化。
6. 隐藏/拒绝/其他supersede/遗忘/控制封锁不复活；本工具成功后的合法幂等重放另作正例，旧回执目标被遗忘后不能假报成功。
7. 源RP归档/删除后合法既有回忆仍可inspect/accept，工具不新增读路径源存在依赖。
8. 输入缺省、负数、bool样式、非ASCII数字、过大revision、错误ID/参数，单行固定JSON/非零，无正文/完整路径/原异常泄漏。
9. 同basename限制写试用卡，不冒充完整Profile身份校验。inspect业务快照不变，非整个DB零写入。

先保存真实修前失败、冻结合同/基线；局部必要测试、独立反例/审核、试用卡后由root唯一全量。
不把CLI本地接受当作真实模型记得或自然度验收。
