# H11 PM全文审阅工具试用卡

当前能力见[STATUS](../STATUS.md)，范围见[任务书](../planning/RR-HOST-H11-PM-REVIEW-01.md)。私有工具目录为 `C:/Users/hechao/.codex/visualizations/2026/11/04/rr-host-h11-pm-review-01`。

## 本地复验

在该目录执行 `py -3.12 -B -X utf8 -m unittest discover -s . -p "test_h11*.py" -v`。应观察16项本地合成测试通过，全部OS读取、Native与Transport真实执行路径均由替身覆盖。

核 FINAL-MANIFEST.json、GREEN-FINAL-TERMINAL.json 的实盘来源和原始双流。RED保留4条新stub错误，最终GREEN16/0.304秒/OK。PURE-RECONSTRUCTION.json绑定三artifact的精确重构。FRAME-SIZE-PROOF.json给出固定schema的ASCII帧上界332800字节，小于524288，测试仍实际覆盖超限降级及等于cap拒绝。

可观察6目录/1文件读前预算、32768字节、LF/1024行/2048单行、全部关闭后同buffer提取、异常无正文、严格H11解析、receiver cap524288、许可默认禁用、早claim与失败消费。SourceFS耦合测试使用真实read_source/close，目录导航和guard是替身，不能证明真实Host文件权限与身份。

## 证据边界

本卡仅证明工具的本地合成边界。没有读取当前Host PM全文，未建立live授权/调用标记/ACTUAL，没有WSL、Hermes、模型、安装或产品全量测试。40b5摘要只作审阅匹配锚点，baseline_accepted始终false，不能更新历史ac5a基线或证明依赖可用。有限关键词脱敏存在漏检风险。真实全文保存须新具名提案明确批准和PREEXEC后单次执行，当前默认入口保持禁用。
