# Hermes 隔离启动链：只读 URI 与闲退时序兼容

本片继续原[用户试用任务](RR-HERMES-USER-TRIAL-01.md)，当前能力只见 [STATUS](../STATUS.md)。

## 原因与范围

V58 原件定位官方 `_kanban_busy` 第118行构造 `file:{path}?mode=ro`，被原 SQLite URI 策略拒绝。只在 fresh 固定源码、精确函数/父帧/行、所属 ready runner、固定参数及 BASE 内真实规范 `kanban.db` 路径全部符合时，把它等价规范化为 `file:///...?...` 后调用原连接器。原 audit、validate_connection、inside 和既有拒绝断言保持；其余上下文原样转交。

修复后官方10秒闲退可能早于已经观察到约16秒的 CLI 首次连接。本片只将同一隔离 Profile 的官方 `gateway.unmanaged_idle_exit_seconds` 从10改为60。原120秒 ready、180秒 CLI/闲退观察、600秒外层预算保持，catalog关闭、all工具禁用及其他配置逐字保留。不是所有180秒冷启动都获保证。

## 串行执行门

1. 复用 V53 配置更新锁/备份及 V58 原异常证据；vendor 临时数据库验证规范化同库、只读拒写、原策略组合及反例。
2. 新配置候选绑定已验197字节/9d81233c及实际文件身份；独立审核完整 prepare→配置阶段及 caller，冻结后 root 独占一次更新。收实际配置新身份并独立审核。
3. 将兼容器接回完整正常 Gateway+CLI hook 链；所有活跃配置身份、诊断和控制器后验按新回执重绑。兼容器预算64次、恢复原绑定且无失败/不合规/诊断异常；CLI不得安装。
4. 独立组合审核、冻结、root单次正常链验收。必须真实 CLI 输入就绪、ACK、受控 quit、CLI0、Gateway自然0、完整业务后验及联合计数；owned cleanup不算正常退出。
5. 正常链通过后继续原授权内模型前置门与测试，不扩大模型、渠道或发送范围。

REAL_SEND=NO、无生产Gateway/产品数据改动、无Schema/安全常量变更。失败保留原件与消耗标记，不重放旧nonce。
