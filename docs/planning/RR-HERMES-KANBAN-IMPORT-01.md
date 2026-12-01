# Hermes 闲退依赖导入诊断

当前能力见[STATUS](../STATUS.md)。V54的同帧观察收窄到`_kanban_busy/UNWIND`，精确拒绝操作尚未知。已读源码显示`list_boards`来自`kanban_db_boards`重导出；读列表本身没有建库或写调用，导入依赖路径仍待查。

本次仅在既有独立目标、当前197字节配置和全部既有依赖/SITE/native/环境守卫下，静止归属检查、业务/config before后，具名单次`import hermes_cli.kanban_db`，再核after。禁止正常main、Gateway、CLI、busy或列表查询、工具、发送、定时和模型。全部socket及两种Python线程启动audit操作拒绝；实际import窗口额外拒写、SQLite连接及BASE内非程序/本配置读取。新增禁止尝试一律在拒绝前计数，保留首个安全公开栈；即使SDK吞异常，终态总attempt非0仍拒绝。profile可能因抛拒绝被解释器禁用，持久audit门仍不得依赖其持续工作。诊断可能比V54更早或以不同模块缓存状态拒绝，不能倒签历史根因。

入口使用原managed venv的VENDOR解释器，`env -i`只传原五项HOME、HERMES_HOME、PATH、LANG、MALLOC_ARENA_MAX，不沿用生产环境或工具根解释器身份。`wsl --cd`固定本次子进程CWD为BASE，hook在自身runtime precheck前再次拒绝错误CWD。此约束须由caller fixture与独审核验，未通过不消费marker。

使用新独占nonce与冻结工具；正反合成验证和独审后仅root执行一次。限90秒、外层100秒、stdout64KiB/stderr16KiB；原拒绝和安全断言保持。原异常优先保留，after失败另记，原始流与终态独占保存。成功只证明此受控导入，不证明空看板、Gateway自然退出或模型就绪。试用方法见[诊断卡](../trials/RR-HERMES-KANBAN-IMPORT.md)。
