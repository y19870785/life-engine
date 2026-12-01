# 隔离 Hermes 启动链诊断查验卡

能力与最终验收只见 [STATUS](../STATUS.md)。前一版完整 Git 链方法见[零模型查验卡](RR-HERMES-GATEWAY-CLI-ZERO-MODEL.md)。

## 怎样亲手核验

通过独审后，具名单次入口为私有证据目录的 `run_gateway_cli_runtime_v51.py`，由本轮唯一执行者运行。不要重放 V50 或已存在 `.started` 的入口。此入口通过真实 PTY 连接固定隔离 Profile，只有在原 observer 证实真实 render、两项 ACK、正确 PID 与输入就绪后才写入 `/quit`；不发送聊天内容。

核 `GATEWAY-CLI-RUNTIME-V51-ACTUAL.terminal.json` 的 `normal_cli_ready`、`quit_sent`、CLI/Gateway原正常退出码、完整worker报告、业务before/after及清理结果。原64KiB进程流、单checkpoint4096字节、总32条限制和全部真实输入判定保持。未知网络仍拒绝；查看最终 `outbound_rejection.source_ancestry` 的最多8个公开源码位置，不能把库帧或候选路径当作已确定来源。原始目标、port、消息正文、参数、密钥及自由异常文本不进入此诊断。

本版仅改变自有诊断输出：八种已知重复进度事件每种保留首条，24条后为关键事件保留空间；完整运行状态、实际计数和最终 `RR_RUNTIME_REPORT` 保持。进度条目只携带共同安全计数与该事件的字段。`checkpoint_optional_suppressed` 和类别次数留在完整状态中，不能把少打印解释为少执行或无异常。达到32条和4096字节仍按原错误拒绝。

## 可以观察到什么

可区分真实启动、ACK、首次输入render、受控退出、实际网络拒绝来源及自有收证开销。V50实证表明重复全状态checkpoint是输出超限的主要贡献；该原始失败和源码检查点保留。本版合成测试覆盖高频事件下关键就绪marker、原上限拒绝、正确PID、原observer与Git安全逻辑保持，以及应用祖先的隐私筛选。

## 不能据此证明什么

未实际取得的render/退出/业务after不能写通过。欢迎界面、Goodbye文字不能替代原验收门。当前零模型启动的UI曾列18个工具，执行仍被测试guard禁止；这不能证明真正空工具集，真实模型前必须完成正常工具关闭配置和实际集合验收。未归因的外联继续是阻断。模型、默认10秒启动性能、OS强隔离与真实发送不由本卡证明；后续模型阶段仍受既有三会话、五次实际请求及调用前预算门限制。
