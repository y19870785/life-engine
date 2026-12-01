# H9单份入口程序审阅材料的具名读取提案

当前进度见[STATUS](../STATUS.md)，工具合同见[H9任务书](RR-HOST-H9-LAUNCHER-REVIEW-01.md)，前次观测见[H8实际回执卡](../trials/RR-HOST-H8-ACTUAL.md)。本提案供用户批准新的单次范围。

## 单次读取范围

对象固定为`/home/hechao/.hermes/hermes-agent/.hermes/bin/hermes`及其祖先目录元数据。该文件在H8观测为regular、7579字节，SHA256为`fcdfc694152e959444e9762564dacf0f54907d45c936ba9ef98194f8d8657add`。本次以此作为观察锚点，取得完整脱敏程序供静态审阅。

仅原已运行Ubuntu/hechao，UID与EUID1001。先`C:\Windows\System32\wsl.exe --list --running --quiet`确认状态，然后仅一次`wsl.exe --distribution Ubuntu --user hechao --exec /usr/bin/python3 -I -S -B -`接收冻结探针。读取对象以固定组件nofollow访问，最多7目录打开尝试、1文件尝试、8192请求与返回字节，前后身份及全部关闭确认后从同次缓冲取文。

只有摘要仍等于观察锚点时才处理完整文本。严格UTF8，仅TAB/LF控制字符允许，LF分行保内部空行，最多512行、每行1024字节，原文件及源行补LF/脱敏行补LF各8192字节。沿既有关键词整行脱敏，包含注释和docstring，保存行号、脱敏标记、字节计数。关键词识别覆盖有限，完整程序可能含未命中关键词的文本，这一文件的程序文本属于本次拟批准范围。

整体ASCII JSON加LF严格小于32768字节，任何摘要变化、读取、身份、关闭、编码或限额失败均返回UNKNOWN，源码字段为空。匹配结果名为MATCHED_FOR_REVIEW，baseline_accepted恒为false，程序文本标UNTRUSTED_PROGRAM_SOURCE。取得材料后由独立代理和root审核变化，旧基线的接受决定单独留证。

## 执行与证据

冻结Guest SHA为`045773b92394ae5a51aca6674ec3573a35dfda21e3fdfc8a2ded8fdae25410d0`，receiver为`513ca57f157adaaad91152b700611adccb845f12740d9c0960080b6a66844d8a`，完整惰性invoker为`5b9ed968a2979412ec069a4ee9855027ab4170c39fb8c2a899369ee9dec15697`，任务SHA为`30eecc4d90161559645deed7995fce9d567e2378245d01885810f87c5f4e6882`。

Windows收证root固定`C:/Users/hechao/.codex/visualizations/2026/11/04/rr-host-h9-launcher-review-01`，authorization_id为RR-HOST-H9-LAUNCHER-REVIEW-01。批准后root签发新AUTH八字段及加authorization_sha256的permit九字段，仅填写受审模板两处许可常量数据，另经执行前独审绑定精确字节与源码摘要。

独占持久调用标记先于内部AUTH读取、ACTUAL或进程启动，任何单次失败均消费。Windows仅在该root独占保存本次授权、标记、ACTUAL/RUN-001、原始流和终态，拒覆盖及reparse。running-list双流各4096，目标stdout32768/stderr4096，各12秒观测加2秒收尾。Windows摘要只含元数据和行数，程序材料留私有证据目录。收尾结论以固定运行器报告及原始终态为准。

本次权限包含系统Python运行冻结读取探针及单份具名程序文本保存。其他程序或产品数据属于各自范围。Hermes和模型体验继续遵循原专项合同，实际模型请求预算为0，REAL_SEND=NO。
