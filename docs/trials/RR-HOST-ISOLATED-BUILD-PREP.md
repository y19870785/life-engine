# 独立构建准备查验卡

阅读[构建规格](../planning/RR-HOST-ISOLATED-BUILD-SPEC.md)，当前进度见[STATUS](../STATUS.md)。本卡只供阅读查验，没有Host运行命令。

- 确认用户已选B，但Hermes/解释器/Provider包尚未被无依据选定，旧CFG3.14.9没有变成新构建版本或信任依据。
- 看目录表能否定位每项新写入到原唯一B基目录，包括cache、tmp和build-home；目标存在性/身份仍未核。目录要求没有冒充安装器或OS隔离证明。
- 检查来源/锁/入口、网络下载/时间、凭据和副作用表。任一未封闭时规格不可执行，不能附带安装、下载、owner-state写入或39de部署权。
- 下一步仅准备一次合并材料工具，候选三声明对象与来源清单缺项明确，默认禁用。工具测试和独审前不申请真实读取，不按发现值扩大访问。

私有 `C:/Users/hechao/.codex/visualizations/2026/11/07/rr-host-isolated-build-prep-01/INPUT-BINDING.json` 与OUTPUT-BINDING.json保存具名材料和输出摘要。可观察的是B路线规格的固定边界与缺项；环境尚未创建，实际ABI、import、隔离、正常凭据和模型体验均无本片结果。准备模型0，后续三会话五实际API及原六门保持。
