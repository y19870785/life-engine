# H10两份选址规则源码的具名单次只读提案

当前进度见[STATUS](../STATUS.md)，工具合同见[H10任务书](RR-HOST-H10-SELECTOR-01.md)，依据为[H8早停回执](../trials/RR-HOST-H8-ACTUAL.md)及[H9源码审阅](../trials/RR-HOST-H9-ACTUAL.md)。本提案供用户批准新的单次范围。

## 固定对象与输出

程序根R固定`/home/hechao/.hermes/hermes-agent`，依次核验两份regular源码及其祖先元数据。

- `R/hermes_bootstrap.py`，旧SHA256为`f242036b2d35b92283b9a7e97c7059e537607fc4b02026f657a6d00cb4683f69`。
- `R/pm/environments.py`，旧SHA256为`ac5a9f09bc622a60aa616880be0906b07bec95bb8ad934924e931aa28dc8b777`。

逐组件nofollow，UID/EUID1001。bootstrap独立5目录，PM独立6目录，上限及成功值为11目录、2文件尝试，单文件65536字节、总请求和返回各131072字节，操作前计费。文件只按快照size读取，短读、身份变化、关闭异常或摘要变化立即停止，片段为空。

两份文件按顺序分别取得快照，匹配说明各自读取时符合旧摘要。

两个摘要、前后身份及全部关闭通过后，才从同次已hash PM缓冲导出96–112、276–320、400–414共77固定行。严格UTF8，原文控制字符仅允许TAB/LF，单行源1024字节，源行及脱敏行各补LF计量，上限各8192字节。沿既有关键词整行替换，包含注释与docstring，关键词识别的覆盖有限。整体ASCII单行JSON加LF严格小于32768字节，任何限额失败均输出固定UNKNOWN和空片段。

片段作为UNTRUSTED_PROGRAM_SOURCE保存于本机私有证据目录，供独立静态审阅选择字段。源码中的引用路径按各自范围处理。读取结论只支持这两份程序规则的时效及固定行窗，实际venv、3.14.9候选身份和依赖可用性仍需各自证据。

## 单次执行与冻结绑定

仅原已运行Ubuntu/hechao。先`C:\Windows\System32\wsl.exe --list --running --quiet`确认状态，再单次`wsl.exe --distribution Ubuntu --user hechao --exec /usr/bin/python3 -I -S -B -`接冻结探针。

Guest SHA为`637d535c4e347ffbe271efe9063746d89623c210948e8cc3ea75b34ab213cb3c`，receiver为`00aec12da7657020eba75202e15a6846a71f231b57b3fa2443055ef50984be19`，完整惰性invoker为`bb17f1861a2b5521184caa54a48adc1e88a61ad2fadb67fb7eee1d518fd79136`，任务SHA为`2d76e55eaa6126c9162235074aa55f7ae49b7ed9186793c532c8d8c3c9b1bd56`。

Windows收证root仅`C:/Users/hechao/.codex/visualizations/2026/11/04/rr-host-h10-selector-01`，authorization_id为RR-HOST-H10-SELECTOR-01。批准后root签发新AUTH八字段和加authorization_sha256的permit九字段，受审模板仅填写两处固定许可常量数据，另经执行前独审核精确字节及四项来源绑定。

独占持久调用标记先于内部AUTH读取、ACTUAL或目标启动，任何单次失败均消费。Windows仅在该root独占保存授权、标记、ACTUAL/RUN-001、原始流及终态，拒覆盖及reparse。running-list双流各4096，目标stdout32768/stderr4096，各12秒观测加2秒收尾。Windows摘要只含元数据与片段行数。收尾以固定运行器报告及终态为据，同步调用保留既有阻塞期限边界。

本次权限包含系统Python运行冻结读取探针、两份具名程序摘要核验和固定PM片段保存。其他程序、launcher、新解释器、facts、manifest、config及产品数据沿各自范围处理。实际模型请求预算为0，REAL_SEND=NO。
