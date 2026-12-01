# H8入口规则收证离线试用卡

当前状态见[STATUS](../STATUS.md)，范围见[H8任务书](../planning/RR-HOST-H8-DEPENDENCY-ENTRY-01.md)。

用户可在Windows私有`C:/Users/hechao/.codex/visualizations/2026/11/01/rr-host-h8-dependency-01`检查最终来源清单、实际TERMINAL和独审。只有测试脚本及终态存在后才依其argv运行test_h8*.py；没有运行就NOT_EXECUTED，不运行空discover凑通过。

合成正例应显示三个固定ID摘要一致、所选PM行号为96–112/276–320/400–414且来自同次缓冲，必要行整行脱敏。反例应显示任一hash变化/链接/身份或close异常均没有片段，预算不足在下一操作前拒绝，缺行/严格UTF8/控制字符/双8192/单1024/整体32768都不靠截断凑成功。SOURCE_CHANGED/UNKNOWN/规则缺字段需分开。

这些测试仅fake文件系统或普通Windows合成临时文件，不运行Popen/WSL/真实Host，不读实际facts/config，不建真实ACTUAL。代码片段是不可信引文，不复制到终端执行或跟随其中路径。

即使后续实际取得三摘要与全部行窗，也只是选择规则当前证据与下一精确候选，不证明实际venv/依赖齐全/可import、Hermes启动隔离、工具/MCP关闭或模型请求硬上限。旧H7许可已消费，本卡不提供新执行许可。

验收原件：GREEN-FINAL-TERMINAL.json、B-H8-CHECK.json（含报告绑定）、B-H8-PROPOSAL-CHECK.json及ROOT-H8-LOCAL-VERIFICATION.json。提案见[具名只读范围](../planning/RR-HOST-H8-ACTUAL-PROPOSAL.md)；查阅原件不需要重跑入口。
