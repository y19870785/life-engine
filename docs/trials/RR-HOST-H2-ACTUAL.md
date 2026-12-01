# H2实际观察回执试用卡

当前状态只见[STATUS](../STATUS.md)，范围见[H2任务书](../planning/RR-HOST-H2-METADATA-01.md)。

## 怎样亲手核验

打开本机私有目录`C:/Users/hechao/.codex/visualizations/2026/10/31/rr-host-h2-metadata-01`。
对照`H2-AUTHORIZATION.json`、`H2-ACTUAL-COMMANDS/OBSERVATION/STARTED.json`与`TERMINAL.json`，确认stdin为已审完整payload SHA `24bd2d9e4a857976f2bf5dd905857965e6a2cf5ec702e45010359b7c7b7b93fb`，进程退出0且stderr为空。
查看`stdout.bin`或`H2-ACTUAL-OBSERVATION.json`，应看到`python3 → python3.14`、regular、size_bytes为115747328；目录7、候选2、readlink1、接受文本10字节、final_checks2、binary_bytes0。
原始stdout为577字节，SHA256 `cdd9e9ef148d3dc2489112c731a59a2ab94975f0bc2f427860cbcc93bc3c48d3`。
这是回执查验，不是再次执行；本次单次Host授权已消费，不能照卡重跑WSL或payload。

## 能观察到什么

受限链的regular类型、精确大小及本次末尾身份核验。115747328字节约110.39MiB，大于原H1的64MiB摘要预算。
文件内容未打开、读取或计算摘要；未运行managed解释器、Hermes或模型。

## 不能证明什么

不证明文件内容、Python版本、ABI/import、依赖齐全、Host启动隔离、凭据/工具/MCP关闭、实际API硬上限或角色体验自然度。
元数据快照不能保证未来文件不变化；原H1预算和失败原件保留，新的摘要读取需另立范围并授权。
