# H6有界收证离线试用卡

当前状态见[STATUS](../STATUS.md)，范围见[H6任务书](../planning/RR-HOST-H6-EVIDENCE-01.md)。

仅查看Windows私有`C:/Users/hechao/.codex/visualizations/2026/11/01/rr-host-h6-evidence-01`的设计、来源清单、离线实际日志与独审。测试命令以最终TERMINAL argv为准；在没有测试或未运行时保持NOT_EXECUTED。

离线应能观察：H5同次原始接受前缀逐字节保存/哈希匹配，失败不冒称全流；frame含二进制/秘密哨兵时用户摘要无原文；外层双流上限、超时和清理未知明确失败；授权缺失/错误/已消费时零启动；原件和未知路径不可覆盖。测试使用mock传输和合成临时目录，不创建ACTUAL或运行WSL/managed。

收证格式和模拟通过不能证明Linux目标实际版本、扩展ABI、Hermes加载/依赖/隔离、模型或自然度。未来外层传输终止也不证明Linux进程已清理，不自动重试。本卡不是Host运行许可。

补充查验：[本机管道附录](../planning/RR-HOST-H6-NATIVE-PIPE-ANNEX.md)对应私有ROOT-NATIVE-PIPE原件；它和全mock功能测试分列。最终独审/来源绑定见ROOT-H6-LOCAL-VERIFICATION.json，具名真实范围见[提案](../planning/RR-HOST-H5-H6-ACTUAL-PROPOSAL.md)，本卡不授执行权限。
