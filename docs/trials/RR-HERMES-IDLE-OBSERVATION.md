# 隔离 Gateway 闲退观察卡

当前能力见[STATUS](../STATUS.md)，本片只解释自然退出被阻止的位置；聊天和模型预算门仍另验。

独审及新的冻结清单通过后，由唯一执行者运行私有 `execute_runtime_v54.py` 一次，沿用当前197字节配置和V53正常入口、原时间及输出上限，不重放V53。用户查看 `GATEWAY-CLI-RUNTIME-V54-ACTUAL.terminal.json` 的 Gateway `runtime_checkpoints` 中 `idle_observation`：

- `arm_result` / `supervisor`：官方闲退是否挂载及其自身识别的监督方式。
- `watcher_entered`：是否观察到官方 coroutine 进入；重复恢复不计作新启动，也不据此宣称结束。
- `window_seconds`：官方正常返回的实际闲退窗口，没有主动解析或覆盖配置。
- `last_reason` / `reason_counts` / `error_types`：正常 busy 返回的固定分类及安全错误类型，不保存原始路径、Profile、board或业务内容。
- `last_observed_gate` / `last_gate_phase`：同一busy帧直接调用的固定八个helper中最后观察到的位置；`UNWIND`表示该helper异常展开，`RETURN`仅说明正常返回，不能据此归因错误。关联表最多八项，只存帧id和固定名称/阶段，busy任意返回后移除。

观察只绑定fresh源码、code/module/globals、真实ready后的本轮runner。异常展开产生的profile return None须与真正RETURN指令区分，不能伪报空闲。最多输出arm、watcher、窗口各首次及四次busy分类变化，共七条稀疏事件，仍受原32条/4096字节与每流64KiB门约束。观察器自身诊断失败保留 `observation_failed`，不改变SDK原返回或异常；源码准入失败仍拒绝。

这些是 `MID_RUNTIME_NOT_TERMINAL` 快照；没有观察、没有终态、未知原因均不能证明正常退出或联合零模型。不得靠延长等待、主动调用busy/stop、取消工作或放宽拒绝来取得成功。若仍失败，应按实际分类定位必要兼容问题并保留原件。
