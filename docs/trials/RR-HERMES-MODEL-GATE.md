# 隔离模型前置门查验卡

状态见[STATUS](../STATUS.md)，范围见[模型门任务](../planning/RR-HERMES-MODEL-GATE-01.md)。

用户可查私有目录 `C:\Users\hechao\.codex\visualizations\2026\11\09\rr-hermes-user-trial-01` 的预算测试及后续模型回执。合成账本应能观察到第三会话/第五请求后拒绝新增、并发不超额、发送异常不退款、破损/替换拒绝；不得重放已有实际执行标记或自行新建账本来恢复额度。

账本本地通过只证明扣额语义，不证明所有SDK请求都经过该门，也不证明凭据、真实模型或聊天体验。最终手动聊天入口须另有已核默认路由、实际发送覆盖及正常退出回执；当前卡本身不是模型启动命令。

新增本地诊断能力可只读核验：查看同目录 `B-V61-PRIVATE-CHECK.json` 和 `B-V61-PRIVATE-REVIEW.md`，应看到当前源16项合成子进程测试通过，以及普通退出泄露延后C输出的反例。受测终端子进程只发布白名单结果后直接退出；这不代表Hermes CLI已经受到通用输出过滤，也不证明真实凭据读取已通过。无需启动SDK或模型即可查验。

默认模型来源已由用户选定为“Hermes 当前默认 Profile”。源码兼容核验可查看 `MODEL-ROUTE-15-STATIC.terminal.json` 与独审 `B-MODEL-ROUTE-15-ACTUAL-CHECK.json`：应观察到exit1及profiles旧摘要拒绝，保留的backend片段仅为程序审阅材料。后续 `SDK-INVENTORY-V62-ACTUAL.*` 如产生，只证明具名程序在该次读取的摘要及历史比较；不等于完整SDK一致、当前启动通过或聊天就绪。不要重放任何已有`.started`的入口。

可只读查看 `B-MODEL-PROFILE-SELECTOR-V69-ACTUAL-CHECK.json`，应看到固定 WSL 根的选择器候选 `momo`。本地预扣回归在 `test_model_header_budget_v76.py`，使用临时账本和发送替身，观察到同步异常仍扣额、同步与异步共用五次上限、超额拒绝、异步轮次结束和跨线程复制权限拒绝。真实加载类、请求体约束及所有出站路径仍需独立验证。当前能力见[STATUS](../STATUS.md)。
