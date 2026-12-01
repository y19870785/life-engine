# H7本地来源身份修复试用卡

当前状态见[STATUS](../STATUS.md)，范围见[H7任务书](../planning/RR-HOST-H7-SOURCE-IDENTITY-01.md)。

检查Windows私有2026/11/01/rr-host-h7-source-identity-01的设计与独审，后续测试命令以实际TERMINAL为准。应能观察同一稳定合成文件的path/fd Windows native身份相等、真实ChangeTime/ID/size/attrs变化仍拒绝、旧授权与重复外部调用零启动。未实施/未跑就保持NOT_EXECUTED。

不通过改文件时间戳或删除安全时间检查凑通过，不改H6原始失败/授权文件。只普通Windows临时合成文件和API/mock，不运行旧invoker，不创建真实ACTUAL或Linux目录，不访问WSL/Host/managed/模型。该验证不证明Host实际版本或Hermes就绪。

最终回执查验：ROOT-H7-LOCAL-VERIFICATION.json绑定原11项日志、5组独立probe及ROOT-OLD-AUTH-DIAGNOSTIC原件。该诊断只读固定旧文件；不运行旧入口或恢复许可。新一次真实范围见[H7提案](../planning/RR-HOST-H7-ACTUAL-PROPOSAL.md)，本卡不授执行权限。
