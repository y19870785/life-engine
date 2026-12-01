# H8实际源码变化回执查验卡

当前状态见[STATUS](../STATUS.md)，授权范围见[具名提案](../planning/RR-HOST-H8-ACTUAL-PROPOSAL.md)。

## 亲手核验

打开Windows私有目录`C:/Users/hechao/.codex/visualizations/2026/11/01/rr-host-h8-dependency-01`，依次查USER-GRANT-RECEIPT.json、B-H8-PREEXEC-CHECK.json、ROOT-H8-ACTUAL-INVOKER/STARTED.json与TERMINAL.json。实际UTC为2026-11-03T18:36:22，对应北京时间2026-11-04 02:36:22，外层退出2，stderr为空。

在ACTUAL/RUN-001核对list.terminal.json、target.terminal.json、stdin-payload.py及FRAME-RESULT.json。列表退出0，目标退出2，stdin SHA为`1aadf30640304e8f0d2861df06452d8e77c66c0db6d5f5efd4c71de963a90ee5`。目标stdout395字节，SHA为`5648969ff0811d9019ca580ea7e0dcc69dfc982bced14a1bbdb06e0bb3f43b3e`。

内帧reason为SOURCE_CHANGED_REVIEW_REQUIRED，只有launcher这一条regular文件记录，大小7579，SHA为`fcdfc694152e959444e9762564dacf0f54907d45c936ba9ef98194f8d8657add`。与提案旧摘要`c7c5f98214b3e5f99b854ef2a8bc2360c38289dfa4479d1247b358fdc9e2b58c`对照即可观察到变化。计数为7目录、1文件尝试、请求与返回各7579字节、close_failures为0、resources_closed为true，snippets为null。

核对INVOKER-ATTEMPT.json与AUTHORIZATION-CONSUMED-RECEIPT.json的permit摘要，再查ROOT-H8-ACTUAL-EVIDENCE-BINDING.json内各原件摘要。保存的授权和脚本属于本次历史证据。查验时使用本地文件查看器。

## 观察范围

本次得到第一份指定源码的摘要变化及探针提前停止的实际回执。后两份源码与PM固定行窗保持未观察，入口变化内容及变化原因待查。实际选中venv、依赖、Hermes体验仍需各自证据。Transport报告Windows句柄收尾完成，Host清理字段为HOST_CLEANUP_NOT_PROVEN。

独立审计原件见B-H8-ACTUAL-CHECK.json及其绑定的报告，root复核见ROOT-H8-ACTUAL-VERIFICATION.json。
