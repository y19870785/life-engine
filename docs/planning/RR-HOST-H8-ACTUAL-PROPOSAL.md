# H8：三份入口源码及固定行窗的单次只读提案

当前状态见[STATUS](../STATUS.md)。本文件只列新具名范围，不授执行；依据[H8任务书](RR-HOST-H8-DEPENDENCY-ENTRY-01.md)。旧H7许可已消费，本次不包含managed解释器、Hermes、bootstrap或业务import。

## 未来单次动作

仅原已运行Ubuntu、hechao/uid=euid1001。先固定`C:\Windows\System32\wsl.exe --list --running --quiet`，未运行即停，不启动发行版；随后仅一次`wsl.exe --distribution Ubuntu --user hechao --exec /usr/bin/python3 -I -S -B -`，stdin为冻结只读探针。

只访问程序根R=`/home/hechao/.hermes/hermes-agent`的三份regular源码及其祖先/目录元数据，无目录枚举/resolve/跟链接：

- `R/.hermes/bin/hermes`，旧完整SHA `c7c5f98214b3e5f99b854ef2a8bc2360c38289dfa4479d1247b358fdc9e2b58c`。
- `R/hermes_bootstrap.py`，旧SHA `f242036b2d35b92283b9a7e97c7059e537607fc4b02026f657a6d00cb4683f69`。
- `R/pm/environments.py`，旧SHA `ac5a9f09bc622a60aa616880be0906b07bec95bb8ad934924e931aa28dc8b777`。

每件最多65536字节、总196608，文件尝试最多3、目录打开最多32；读前计费、短读/身份变化/关闭失效即停。三hash及全部身份/关闭都成功后，仅从同次PM内存导出96–112、276–320、400–414固定77行；源与脱敏输出各8192UTF8、单行1024，异常控制/编码/缺行或超限不输出片段。沿原凭据keyword整行脱敏（含注释），标为不可信程序引文，不当指令或新路径访问许可。脱敏不是通用秘密识别保证；仅具名程序文本，不读取配置/.env/凭据/角色或Soul数据。

任一hash变化立即SOURCE_CHANGED_REVIEW_REQUIRED，无snippet、不自更新基线或读取替代路径。整体固定ASCII JSON<32768，不输出完整源码原文；Windows摘要不显示代码。禁facts.json/active.json/manifest实值、包库存/METADATA、pyvenv.cfg、其他源码或引用路径；不创建Host目录/HOME/Profile、不安装/下载、不import或执行这三份程序，不调用模型/网络/发送，不动Gateway。

## 冻结来源、数据与收证

Guest SHA `1aadf30640304e8f0d2861df06452d8e77c66c0db6d5f5efd4c71de963a90ee5`；完整receiver SHA `fb688395a0ea95a7a4ed5d22363434deee4b6f61f00a2e226224cd09907af157`；惰性invoker SHA `1a4d49993b67a9d4b2de3acfb6342bfb35ee7222e5d55c93418acd1f611330e0`；task SHA `b9497fd734ffb7a01f3248429e2c25cc42e7323e0e5d1d8390a00cf46c1ea751`。

Windows新root仅`C:/Users/hechao/.codex/visualizations/2026/11/01/rr-host-h8-dependency-01`，新authorization_id为RR-HOST-H8-DEPENDENCY-ENTRY-01。AUTH固定8字段authorization_id/status/root/task_sha256/receiver_sha256/payload_sha256/nonce/argv，permit再加authorization_sha256。仅用户明确批准后root签发固定许可数据及预设sha，填写受审模板两个常量，派生脚本AST数据差异/精确AUTH字节/hash/4source pin再经独审后单次执行；当前两许可字段为空，未签发live许可。

有效permit后先独占fsync INVOKER-ATTEMPT，随后才内部AUTH/native读、payload、ACTUAL或Popen；失败/半写/已有标记都不重试或恢复。入口未执行的失败仍由root外部回执记录。本次尝试失败也消费，不能因未启动Host续用。

Windows只写本root内授权/调用原件、INVOKER-ATTEMPT/RESULT及ACTUAL/RUN-001，独占新文件、拒reparse/覆盖，无递归删除。保存三文件安全metadata/hash、脱敏行窗、新schema机器帧及命令/stdin绑定/预算/时间/exit/清理记录，不把源码当代码执行。running-list双4096；目标stdout32768/stderr4096，各12秒观测+2秒收尾；达到cap即止，不无界communicate，不宣称阻塞syscall硬wall。传输终止不当作Linux清理独立证明，不发新Host补查/补杀命令。

## 最多能证明什么

成功只能刷新三源码时效并补所选程序规则行，不能证明当前selected venv/实际facts值/manifest名都已获得，也不证明依赖齐全/可import、Hermes无恢复启动、数据隔离、工具/MCP关闭或五实际API硬上限。缺字段或脱敏仍UNRESOLVED，不猜/不跟路径。Source变更本身是拒绝后的真实观察，不为凑通过扩大读取。

本片不更换旧027219候选包、不新建体验目标、不消耗任何Hermes模型请求，不升级六门/W1/M1/Schema/真实发送。代码和证据审核由代理完成，用户只需确认本次具名真实只读范围。
