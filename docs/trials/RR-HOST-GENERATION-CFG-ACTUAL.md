# GENERATION-CFG 实际观察查验卡

当前能力与门禁见[STATUS](../STATUS.md)，本次范围见[已审提案](../planning/RR-HOST-GENERATION-CFG-ACTUAL-PROPOSAL.md)。本卡用于检查已保存证据，不重新调用读取器。

## 亲手检查

私有证据目录为 `C:/Users/hechao/.codex/visualizations/2026/11/04/rr-host-generation-cfg-01`。

1. 查看 `ROOT-CFG-ACTUAL-INVOKER/STARTED.json` 和 `TERMINAL.json`，核对固定派生器及PREEXEC摘要、退出码0、未超时、stderr为0。
2. 查看 `ACTUAL/RUN-001/target.stdout.bin` 和 `FRAME-RESULT.json`。原始机器帧781字节，SHA-256为 `a07a37db16b89e3fa369d809fc969c9939138141de79986596e6f7566fe7e158`。PowerShell可用 `Get-FileHash` 核对本地原件。
3. 对照 `ROOT-CFG-ACTUAL-EVIDENCE-BINDING.json` 的22份原件绑定及独立审核回执。`INVOKER-ATTEMPT.json` 标记本次许可已消费，不运行受权派生脚本重放体验。

## 可观察结果

本次固定generation目录及cfg观察返回 `CFG_OBSERVED`。报告9次初始目录打开尝试、1个文件，读取请求与返回均186字节，`close_failures=0`、`resources_closed=true`。

配置摘要为 `9b6ed950f748acb26976d8fc4238c2a2a00f9bbafe43c2bc7023b5ec8ab0d96b`。白名单字段中 `version` 缺失，物理第4行为 `version_info=3.14.9`，第5行为 `include-system-site-packages=false`。首有效major/minor线索为3.14，冲突标志为false。

原始cfg只在Guest内存中读取，受审持久化路径保存白名单机器帧及固定收据，不保存完整cfg或未知键值。cfg摘要是Guest报告的同buffer观察结果，没有独立再次读取原文件。系统Python只执行已冻结读取探针，Hermes、模型、发送均为0。

## 已知证明边界

目录身份与配置是本次顺序快照，不证明过去或未来稳定。3.14只提供site-packages路径线索，不证明实际解释器版本、ABI、依赖闭包或环境可启动。false只证明该配置字段值，不证明完整运行时隔离或不存在其他注入路径。未来测试Home及环境路线仍需各自准入证据。

91次stat/110次fstat是冻结代码及OS替身的调用计划验证，不是本次真实syscall跟踪。传输收据确认本次进程与管道收尾，不扩大为全局Host清理证明，`HOST_CLEANUP_NOT_PROVEN`保留。

本地收证脚本首次误把接收层与调用层摘要要求完全相等，实际调用层会添加 `marker_confirmed`。原失败脚本和 `ROOT-EVIDENCE-CHECK-ERROR.json` 保留，修正为只允许该字段差异后本地验证通过，未再次访问Host。
