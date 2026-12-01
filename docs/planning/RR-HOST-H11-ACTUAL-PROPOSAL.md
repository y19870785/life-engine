# H11单PM程序全文的具名单次只读提案

当前进度见[STATUS](../STATUS.md)，工具合同见[H11任务书](RR-HOST-H11-PM-REVIEW-01.md)，依据为[H10实际停止](../trials/RR-HOST-H10-ACTUAL.md)。本提案须在工具和模板最终绑定、独审完成后提交专项批准。

## 新范围与目的

唯一对象为 `/home/hechao/.hermes/hermes-agent/pm/environments.py`，观察锚点SHA256为 `40b5fb014b07ad7c7187352bacb9b79581da4c1304d2e86768eb5dfd95a2ea2b`，H10观察size27819。此次请求保存该程序完整逐行脱敏文本，以重新审阅环境选择规则。匹配仅标为MATCHED_FOR_REVIEW，baseline_accepted=false，不替换旧基线，不证明目标环境可用。

逐组件nofollow，仅6目录、1regular文件尝试，UID/EUID1001。单文件与总请求/返回各32768字节上限，操作前计费；快照size读取，短读、身份、摘要或关闭失败即停止，正文为空。全部关闭成功之后，才从同次已hash缓冲提取全文。

严格UTF8，原文控制字符仅允许TAB/LF；最多1024行，单行源2048字节。原文和脱敏文本逐行补LF后各不超过32768字节，关键词整行替换覆盖有限，包含注释与docstring。ASCII单行JSON加LF严格小于524288字节，任一限额失败均固定UNKNOWN和空正文。材料仅存本机私有证据目录，作为UNTRUSTED_PROGRAM_SOURCE供静态审核，不执行源码或跟随其引用路径。

## 单次探针与停止条件

仅原已运行Ubuntu/hechao。先固定 `C:\Windows\System32\wsl.exe --list --running --quiet`，然后单次 `wsl.exe --distribution Ubuntu --user hechao --exec /usr/bin/python3 -I -S -B -` 运行冻结读取探针。list双流各4096，目标stdout524288/stderr4096，各12秒观测加2秒收尾；同步调用与Host内部清理仍有既有证据边界。

Windows收证根固定为 `C:/Users/hechao/.codex/visualizations/2026/11/04/rr-host-h11-pm-review-01`，authorization_id为RR-HOST-H11-PM-REVIEW-01。新AUTH8和permit9绑定root、id、nonce、argv、task及程序摘要。批准后仅填受审模板两处许可数据，再经独立PREEXEC；持久调用标记先于AUTH读取、ACTUAL或传输，任何单次失败均消费，不重试。H10许可和实际原件保持。

本次包含系统Python运行固定读取探针及该文件脱敏全文保存。Hermes、模型请求、发送为0；不读取其他程序、新解释器、facts、manifest、config、凭据或产品数据，不安装、不调度、不重启Gateway。取得文本后仅本地静态审规则；脱敏或范围不足时记UNKNOWN并收敛环境方案。

## 冻结绑定

工具本地测试及代码独审已完成，以下摘要固定待批准范围。模板默认两项许可常量为None，提案和静态审核均不构成执行许可。

- Guest SHA256：`18b21a4fc20a0e6398d66b161827d0752428d3b93f3de3a5d8f56f8c690a4163`。
- receiver SHA256：`fcf125f8b51b13d9b52691d8deabeae7f584d5e6b9c846e8413d6795083b628f`。
- invoker SHA256：`3383ab30487ef21357070c3a714d3142a991d8aba75337bfb3673b834e95f17a`。
- task SHA256：`358a45d6bc5f14933bc016812d72add76249b5f107c373acc64f2de86fbfe330`。
- 代码独审 SHA256：`ce66d7beaddea196a014114b0101548fb8de1ba704a9ba48f91097a30d088bbd`。
- 默认禁用模板 SHA256：`966661e603f7266d66afc4f7c56c619dfa8274280bf38fce75d14e2a4d59be27`。
