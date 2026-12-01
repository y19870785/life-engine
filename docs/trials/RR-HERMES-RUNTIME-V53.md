# 新配置下的零模型启动退出验收

当前能力见[STATUS](../STATUS.md)，配置实际查验见[配置卡](RR-HERMES-STARTUP-CONFIG.md)。本入口自动完成输入就绪、`/quit` 与退出验收；手动聊天还需模型预算门。

独审与fresh PREEXEC后，唯一执行者运行私有 `run_gateway_cli_runtime_v53.py` 一次。它绑定真实197字节配置、SHA `9d81233c…`、inode731298、mtime_ns1795227879470039757。文件预检、诊断prepare、runtime前后校验均使用该身份；旧摘要、错mtime、原安全拒绝与所有等待/输出上限保持。

查看 `GATEWAY-CLI-RUNTIME-V53-ACTUAL.terminal.json`：须有真实输入render/ready、两项ACK、受控quit、CLI与Gateway清理前/最终正常0、两完整worker、业务before/after一致、最终模型/外联/submit/工具执行0及清理完成。

官方Gateway会在清理后调用原生 `os._exit`。本工具不替换退出方式：只在固定小模块官方shutdown-tail成功返回且runner为本轮已发布ready实例后，观察原生退出函数的 `c_call`，在最后Python边界收集原after和完整报告。子报告保留 `entry_exit_code=null` 与expected0，phase为 `PRE_NATIVE_EXIT_AFTER_OFFICIAL_TEARDOWN`；预期值不能当实际值。父端必须先观察本轮owned进程真实整数退出0、CLI0及quit等完整条件，才在报告副本补齐实际0并记录 `entry_exit_observed_by_controller` / `WAIT_ON_OWNED_GATEWAY_PROCESS`。原始stdout和raw null报告不修改。缺此证明的旧null报告、非零退出、布尔冒充退出码或缺退出标志均拒绝；原其余验收门继续执行。

`tool_surface` 只观察正常SDK工具定义函数的返回数量，不主动加载或调用工具，不保存schema、名字或参数。分别查看role、status和observed_calls；`NOT_OBSERVED`、非list或观察失败不能证明空集合，任何已观察非空也不会被后续空值覆盖。public getter与内部compute可能属于同一次调用，条数不是独立模型轮次。最多保存16条和汇总计数。

硬退出前还须调用原外层运行器的只读后置闭包：原 probe 次数为0、两个固定遗留文件经原祖先/身份/FD/长度/hash校验、时区经原身份及hash校验，全部成功才生成 `outer_postcheck`；父端缺此完整回执仍拒绝。正常返回路径的原后置检查保留。两侧报告的 `configuration_after` 都必须精确等于197字节及上述完整SHA，配置变动即拒绝。

本卡不把合成子进程的硬退出、配置解析或UI文字升级为真实Hermes整体通过。真实模型回答、默认未适配入口、完整OS沙箱和真实发送不由这次零模型验收证明。后续仍沿既有三会话/五次实际请求的统一调用前预算范围推进。
