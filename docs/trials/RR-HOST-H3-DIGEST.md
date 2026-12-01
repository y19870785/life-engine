# H3终点摘要试用卡

当前状态见[STATUS](../STATUS.md)，范围见[任务书](../planning/RR-HOST-H3-DIGEST-01.md)。

## 本地怎样验

在Windows私有目录`C:/Users/hechao/.codex/visualizations/2026/10/31/rr-host-h3-digest-01`查看冻结来源清单、实际测试终态及独审回执。离线测试使用FakeFS/mock，不把虚拟大size升级为真实Linux读取；精确测试命令以终态argv为准。

## 实际回执怎样验

真实执行如发生，只检查保存的授权、STARTED/TERMINAL、原始stdout/stderr和观察JSON，核stdin完整payload哈希与冻结清单一致，核单次执行、固定大小115747328及binary计数不超过该预算。成功须有SHA256及末尾全链复核；失败须terminal=None，不发布局部摘要。未执行时不预填摘要/退出码/通过结论。

不要凭此卡重复运行Host命令；本片最多一次真实摘要尝试。文件内容不会保存到Windows证据中。

## 可以与不可以证明什么

成功是指定文件本次顺序读取的SHA256和身份核验，不是安装源可信证明、官方摘要比对或运行验收。它不证明Python版本/ABI/import、Hermes依赖与隔离、工具/MCP、凭据、模型上限或角色体验。失败不扩大预算或自动重试。H1/H2历史预算与证据保持。

## 本次回执核对值

本次完整payload为`cbe359cddf8897eade7e9ef26ed00d1fe37d8ce47dd5da46ab4c4667faed0e6a`。
观察终点python3.14，size_bytes115747328，SHA256 `8dfa9757a52b9c3edf1dedaaa2a7a8c40ea4beb058f20e90bdd47b48f3b1b176`。
回执计数应为binary_bytes/read_requested_bytes均115747328、read_calls1767、pending0、open/digest各1、file_close_failures0、final_checks2，exit0/stderr空。
这是查验保存原件的对照值，单次实际许可已消费；没有官方参考hash，不据此推断发行来源可信。
