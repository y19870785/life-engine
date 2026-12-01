# 已有候选的查看与接受试用卡

当前状态只见[STATUS](../STATUS.md)，行为及边界见[候选接受合同](../planning/RR-RECALL-ACCEPT-01.md)。
先运行临时合成验收，不要把下面命令指向真实 Profile/store：

```powershell
py -3.12 -X utf8 -B -m unittest discover -s tests -p 'test_hermes_memory_manage.py' -v
```

测试实际启动 CLI 子进程，演示默认 flush 产生候选后，明确查看、接受及重复接受同一个 ID。
原有 `flush --accept` 不会追认已经消费游标的旧候选；本工具使用独立管理操作身份。
手动试用已有合成 store 时，先退出共享 store 的所有会话，再显式指定三个目标参数：

```powershell
py -3.12 -X utf8 -B tools/hermes_memory_manage.py inspect --root <合成store> --profile-home <合成角色目录> --memory-id <明确的memory:UUID4>
py -3.12 -X utf8 -B tools/hermes_memory_manage.py accept --root <合成store> --profile-home <合成角色目录> --memory-id <原候选ID> --expected-revision <inspect显示的collection_revision>
```

`inspect` 仅输出固定元数据，不输出正文或路径；它不是完整内容审核。
`accept` 输出请求 ID、accepted 后继 ID 和回执 revision：原候选不是原地变为 accepted。
首次接受严格使用指定的 Soul 集合 revision，不自动刷新 CAS。
同一原候选和稳定操作身份成功重放复用回执，不增加第三条后继；Core 幂等 fingerprint 不含 revision，
因此成功后换成另一个合法 revision 也可能重放成功，不能理解为每次重放都重新比较 CAS。

同 Soul 的其他角色、未知/跨 Soul ID、非回忆录、隐藏候选、其他操作已替代/拒绝的目标均不能借此复活。
成功操作的结果若后来隐藏或遗忘，旧回执也不会假报现在接受成功。
源 RP 世界归档/删除后的既有回忆仍遵循 Core 生命周期契约，不新增源存在依赖。
接受不改 RP 轮次或 flush 游标，不重新生成摘要、不清游标、不绕过旧 flush 幂等冲突。

失败为单行 `ok=false` 和固定 failure_code，非零退出，不回显原始参数、正文、路径或异常。
查看时业务快照不变，但运行代次和 SQLite 协调可能变化，不能宣称数据库物理零写入。

**身份限制：** 现有布局只按 Profile 目录 basename 登记角色。不同完整路径若 basename 相同，
本工具仍会对应同一个已登记角色；这不是完整路径认证或跨用户认证。
Soul Owner 上下文是可信本地管理断言，不应开放给模型自行构造。

本工具不提供列表/全文导出、批量接受、forget/reject/hide 或自动恢复；
本地候选接受不等于真实模型记得、自然度达标、Host/渠道验收，也不保证单 store 并发原子性。
