# H9实际入口源码审阅回执查验卡

当前进度见[STATUS](../STATUS.md)，具名范围见[H9提案](../planning/RR-HOST-H9-ACTUAL-PROPOSAL.md)。

## 亲手查验

打开本机私有目录`C:/Users/hechao/.codex/visualizations/2026/11/04/rr-host-h9-launcher-review-01`，查看USER-GRANT-RECEIPT.json、B-H9-PREEXEC-CHECK.json、ROOT-H9-ACTUAL-INVOKER的STARTED/TERMINAL及原始双流。实际UTC2026-11-03T19:11:56，对应北京时间2026-11-04 03:11:56。外层、running-list及目标三处退出码均为0，stderr均为空。

在ACTUAL/RUN-001查FRAME-RESULT.json与target.stdout.bin。机器帧17205字节，SHA256为`6215708f75f2656925a2ff819e3d66fbb642d2ddca0fc68b7e5b845891924f65`，状态MATCHED_FOR_REVIEW、baseline_accepted为false。7目录、1文件尝试、请求与返回各7579字节，close_failures为0、resources_closed为true。

source.rows有133行，脱敏标记全部为false。逐行以LF拼接并保末尾LF，得到7579字节，SHA为`fcdfc694152e959444e9762564dacf0f54907d45c936ba9ef98194f8d8657add`，与观察锚点相同。第2行的解释器路径含`python-3.14.9+20261021`。旧Windows源码快照保存了72行，其中第2行含`python-3.14.7+20260901`。仅将当前第2行替回旧缓存这一行后，重建SHA为旧基线`c7c5f98214b3e5f99b854ef2a8bc2360c38289dfa4479d1247b358fdc9e2b58c`。可对照A-H9-SOURCE-ANALYSIS及B-H9源码审阅报告中的具体行号、输入摘要和重建方法。

INVOKER-ATTEMPT.json与AUTHORIZATION-CONSUMED-RECEIPT.json记录本次许可消费。审阅使用保存的文本引文与回执。程序文本被标记为UNTRUSTED_PROGRAM_SOURCE。

## 可观察范围

本卡可核单次具名读取、完整文本与锚点一致、旧已存行的差异，以及摘要重建支持的单行变化。旧全源文件未独立缓存的61行，仅有摘要重建支持其关系。

程序第7至97行含恢复逻辑，第66至73行有写入、删除及替换，第98至112行的runtime命令分支也可能进入恢复，第114至132行连接bootstrap及CLI。它们属于静态可达代码路径，实际触发条件仍需相应证据。新解释器路径的存在、身份和实际版本，以及当前Hermes依赖和体验，属于后续验证对象。Transport及Guest提供各自收尾报告，独立Host进程跟踪仍缺证据。

独立实际审计见B-H9-ACTUAL-CHECK.json及绑定报告，源码逐行判断见B-H9-SOURCE-REVIEW.md与A-H9-SOURCE-ANALYSIS.md；root汇总复核见ROOT-H9-ACTUAL-VERIFICATION.json，重建复算见ROOT-H9-SOURCE-COMPARISON.json。
