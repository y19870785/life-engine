# Hermes 静态导入与公开环境诊断卡

当前能力与实际结果见[STATUS](../STATUS.md)。本片只准备一次必要依赖定位，不重跑已消费loader、配置修正或业务记录阶段。

## 怎样核验

核私有rr-hermes-user-trial-01中的ENVIRONMENT-DIAGNOSTIC-MANIFEST及脚本SHA。主窗口经独审后最多启动一个20秒诊断进程，另2秒收尾观察，固定vendorpython -I-S-B-u和environment-diagnostic-payload.py的/mnt/c路径，stdin EOF。stdout接纳严格小于32768字节，stderr至多4096。接纳门及检查点不能证明阻塞调用的硬wall或全局内存上限。

诊断只分离一次sysconfig.get_paths和四次固定静态import，依次为hermes_cli.config、hermes_cli.plugin_isolation、plugins.memory、agent.memory_manager。不显式调用load_config、Provider/Manager构造、Core初始化或业务钩子，导入触发任何写入、SQLite连接、网络或子进程均拒绝。仅加入既有sysconfig purelib/platlib，不site/.pth、不下载、不安装，不读取旧角色或凭据文件。模块名只输出160字以内合法公开标识符及标准sysconfigdata构建名，其余OTHER加模块名摘要，不输出自由异常消息。

固定PID512在读取前后重核sameUID1001、已知vendor exe及hermes_cli.main标识。不能换PID或扫/proc。cmdline至多32768+1字节只在RAM匹配，不输出原argv。environ至多131072+1字节有界RAM读取，系统不提供按key内核投影。只提取PYTHONPATH、PYTHONHOME、VIRTUAL_ENV、_PYTHON_SYSCONFIGDATA_NAME、_PYTHON_PROJECT_BASE、HERMES_HOME。未选键值不保存、不输出、不派生哈希。公开值仅为有界绝对路径或构建模块名，异常为OTHER。所有输出路径累计最多8192字节。

## 能观察到什么

逐段记录IMPORTED或准确缺模块/策略拒绝。公开现用环境路径用于下一步明确依赖输入，不能自动沿这些路径读取或执行，也不把它记成切换环境路线。先前配置修正已经发生的回执意味着该次前置get_paths通过，本次不会把sysconfig候选假设写成原故障根因。

3项本地测试只验证模块名过滤、环境白名单及路径预算，未读取/proc或真实Host。builder只重构相同字节并compile。PID匹配是有界快照，不构成对抗同权限PID复用的永久证明。诊断成功也不能证明整个Hermes依赖、官方loader、模型或用户自然度通过。
