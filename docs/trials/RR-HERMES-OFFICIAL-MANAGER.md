# Hermes 官方 MemoryManager 试用卡

当前能力与进展见 [STATUS](../STATUS.md)。本卡用于复核本次隔离验收原件。

## 怎样亲手验

打开本机目录 `C:/Users/hechao/.codex/visualizations/2026/11/09/rr-hermes-user-trial-01`，查看 `MISSING-DOTENV-V2-LOADER-ACTUAL.terminal.json` 及对应 stdout 原件。此工具的单次 marker 已消费，先收取已有结果。

核对 stdout 的 SHA256 为 `3ddcdba38508cd101785196a558631074947435a51d443ace652ca96be474bd0`。结合 `MISSING-DOTENV-V2-LOADER-MANIFEST.json`、独立审核件和实际执行回执，可复核固定候选与本次结果的对应关系。

## 能观察到什么

原件记录官方配置加载、插件发现、真实 MemoryProvider 身份与字符串名称契约，以及 MemoryManager 的添加、初始化、预取和关闭阶段。既有业务记录前后保持一致，RP 轮次、Soul 记录、canonical 回忆和汇总游标依次为 `2 / 1 / 1 / 2`。

自然问句预取返回第三层与角色扮演边界，上下文为 409 字节，摘要为 `eafa98dabeb85c3fec12149a9395019f64ad17cf8662ec8af1d80c0b57767f26`。模型与额外 Core 导入探针均为 0。

`missing_dotenv` 记录两个可选输入确实缺失，凭据内容读取计数为 0。固定 Profile 的 `.env`、`.op.env` 只有在父目录身份一致且实际返回 `ENOENT` 时才转为正常缺失异常，存在的文件与链接仍然拒绝。配置前后保持同一摘要。

## 证据边界

本次验收支持隔离候选的真实 SDK 生命周期及官方 loader、MemoryManager 链路。CLI 交互、模型回答、自然度、完整环境 ABI 与发送能力须另行验收。Core 正常运行元数据可在同一隔离目录写入，本次没有请求新增业务轮次、汇总或 flush。
