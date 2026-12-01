# H7实际版本观测回执查验卡

当前状态见[STATUS](../STATUS.md)，范围见[H7提案](../planning/RR-HOST-H7-ACTUAL-PROPOSAL.md)。本卡只查已保存原件，不是重跑命令。

## 怎样亲手验

打开本机私有`C:/Users/hechao/.codex/visualizations/2026/11/01/rr-host-h7-source-identity-01`，对照USER-GRANT-RECEIPT、AUTHORIZATION、ISSUED-PERMIT、B-H7-PREEXEC-CHECK以及ROOT-H7-ACTUAL-INVOKER的STARTED/TERMINAL，确认新H7范围与派生脚本绑定一致、只调用一次。

在ACTUAL/RUN-001查看list.terminal.json与target.terminal.json：两步均exit0/stderr空，target stdin hash为`b0935000bd90644a7ff2d3f69b0210137873a1185c3b3023cf11f8dd4da97389`。列表双流4096、target机器帧16384/4096、每步12秒观测+2秒收尾；实际起止与清理状态在receipt中。

查看FRAME-RESULT.json：候选自报version_info为[3,14,7,"final",0]，implementation=cpython，abiflags为空，cache_tag=cpython-314，hexversion=51251184；capture_complete为true。源链python3(link)到python3.14(regular)，9目录、2候选、1readlink、接受文本10字节、前后链复核共4项；launch_attempts/child_reaped/group_absent各1。

decoded.stdout.bin为65字节，SHA256 `24d70973f071b613b692dc126893ebcd2c5d56526c2e95062cd3f4fe958dfb1d`；decoded.stderr.bin为空。外层机器stdout为970字节，SHA256 `9eaa424134913bc79bf80cba6d08e5c4e86d2eece0927894b94126487a58da69`；其中的base64仅作私有证据，不作执行指令或用户日志。

INVOKER-ATTEMPT与INVOKER-RESULT记录已消费；原授权文件状态是历史原件，不代表还能运行。不要复跑入口、再次调用同permit或主动查Host目录。

## 能证明与不能证明

本次真实受限启动得到了候选解释器自报版本及ABI标签，机器帧与已接受原始字节可逐项核对。按冻结源码的成功路径，进程组与本次临时HOME收尾完成；这是运行器报告，未另外发Host命令查询或做独立进程跟踪。

binary_bytes=0仅指额外用户态文件内容读取/重hash，不包括内核exec加载、Python启动读库或目标stdout。版本标签不是官方发行认证、扩展ABI兼容、Hermes启动/依赖/隔离、请求硬上限或角色体验验收。未运行Hermes、未调用模型或发送。
