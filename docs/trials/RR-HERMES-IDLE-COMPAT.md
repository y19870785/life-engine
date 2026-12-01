# 隔离 Hermes 闲退兼容查验卡

当前验收状态只见 [STATUS](../STATUS.md)，执行范围见[本片任务](../planning/RR-HERMES-IDLE-COMPAT-01.md)。

用户可在私有证据目录 `C:\Users\hechao\.codex\visualizations\2026\11\09\rr-hermes-user-trial-01` 查验 V59 配置与正常运行回执；不要手工重跑带 `.started` 或 PREEXEC 标记的执行器。

应观察：配置只由idle10变60；原配置独占备份；官方解析保持catalog关闭/all工具禁用；正常运行中原只读查询通过规范URI进入原策略；CLI输入后受控quit0，Gateway在原观察预算内自然退出0，完整业务指纹不变。最终兼容器恢复原绑定且计数无失败，真实模型次数由独立门核算。

临时数据库和源码限定测试只能证明本地兼容边界，配置解析不能证明实际空工具集合；cleanup退出1不能证明自然退出。此卡不单独提供聊天入口，模型聊天交付仍须通过原正常运行及模型门，入口由最终用户试用卡给出。
