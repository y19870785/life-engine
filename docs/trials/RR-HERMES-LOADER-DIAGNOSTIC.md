# Hermes 官方加载诊断试用卡

当前能力与验收结论见 [STATUS](../STATUS.md)，本卡记录复核方法。

## 怎样亲手核对

审核后的单次工具位于本机私有目录 `C:/Users/hechao/.codex/visualizations/2026/11/09/rr-hermes-user-trial-01`。执行前核对 `DIAGNOSTIC-LOADER-V2-MANIFEST.json` 与独立审核件，确认新 `DIAGNOSTIC-LOADER-V2-ACTUAL.started` 尚不存在。由执行窗口调用一次 `py -3.12 -B <私有目录>/run_diagnostic_loader_v2.py`，已有 marker 时先收取结果。

打开产生的 `DIAGNOSTIC-LOADER-V2-ACTUAL.terminal.json`，检查 `result.diagnostics`。`phase_trace` 记录配置导入、插件发现、provider 与 MemoryManager 各阶段。`failure_phase` 记录异常阶段，`terminal_policy_denial` 按实际终止异常对象的身份匹配拒绝事件，无匹配时为空，`policy_denials_unique` 对重复事件去重。分类只输出固定事件名和资源类别。

## 能观察到什么

补充公共终止位置诊断时，对应单次工具为私有 `run_public_diagnostic_loader.py`，清单为 `PUBLIC-DIAGNOSTIC-LOADER-MANIFEST.json`，新结果及 marker 前缀为 `PUBLIC-DIAGNOSTIC-LOADER-ACTUAL`。仍须先核独立审核件与未消费 marker。它在同一隔离目标保留标准库初始化适配，只增加最多 16 个公开 Python 源位置与固定系统文件类别。异常链最多遍历 64 帧，超限有 `truncated` 标记。用户目录、敏感路径及未知资源名称均隐藏，结果没有局部变量、参数或源码正文。

`config_before` 和 `config_after` 仅含受限配置的字节数与摘要，变化时先留证。`native_module_loaded` 独立检查实际模块对象及固定来源，与输入摘要核验结果分开。若仍有拒绝，可据阶段和固定事件类别定位下一项适配。

## 证据边界

可选输入的缺失语义适配使用私有 `run_missing_dotenv_v2_loader.py`，清单为 `MISSING-DOTENV-V2-LOADER-MANIFEST.json`，结果及 marker 前缀为 `MISSING-DOTENV-V2-LOADER-ACTUAL`。只对本轮固定 Profile 下 `.env` 和 `.op.env` 两个路径核查缺失元数据。父目录身份及权限一致，且每次不跟随链接的检查确实返回 `ENOENT` 时，立即抛出 `FileNotFoundError` 供官方流程处理，文件不会被打开。文件存在、链接、其他错误及写请求均拒绝。结果中的 `missing_dotenv` 记录检查次数与缺失次数，不含凭据正文。仍须先核独立审核件与未消费 marker。

采用官方进程级权限选项的工具为私有 `run_official_option_loader.py`，清单为 `OFFICIAL-OPTION-LOADER-MANIFEST.json`，结果及 marker 前缀为 `OFFICIAL-OPTION-LOADER-ACTUAL`。它在隔离子进程清空环境后，显式设置 Hermes 支持的 `HERMES_SKIP_CHMOD=1`，并要求权限模式与 UID/GID 选项均未设置。固定源码摘要核验后，官方流程会跳过容器检测及权限修改。既有拒绝路径保持，原 Profile 环境不变。仍须先核审核件及未消费 marker，再单次执行。

这是同一隔离 Home、Profile 与 store 的零模型加载诊断，允许既有 Core 的正常运行元数据写入。没有新增记录、汇总或 flush 请求。加载观察不能证明 CLI 已可交互、模型请求预算已闭合、回答自然度或完整环境 ABI。终止事件未捕获时保留未知结论。
