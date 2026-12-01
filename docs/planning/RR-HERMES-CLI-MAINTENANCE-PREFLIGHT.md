# CLI 启动维护预检输入表

当前能力与进展见 [STATUS](../STATUS.md)。本片属于 [CLI 零模型任务](RR-HERMES-CLI-ZERO-MODEL-01.md) 的第一步，只准备启动维护预检。

## 固定路径与读取范围

Host 源码根为 `/home/hechao/.hermes/hermes-agent`。本轮隔离 Home 根为 `/home/hechao/life-engine-rr-validation/rr-20261023-01/hermes-home`。源码路径 SHA256 的前 16 位为 `a02e489949921247`，前 12 位为 `a02e48994992`。

| 输入 | 固定目标 | 范围 |
|---|---|---|
| Git 拓扑 | Host 根下 `.git` | 仅元数据，普通 Gitfile、链接及未知形式保持未知 |
| 中断 pull | Host 根下 `.git/hermes-update-pull` | 仅元数据 |
| ZIP 交换 | Host 根下 `.hermes-update-zip-swap` | 仅元数据 |
| 暂停恢复记录 | 隔离 Home 根下 `.hermes-update-paused-gateways.a02e48994992.json` | 仅元数据，不读记录正文 |
| 已退休记录 | 隔离 Home 根下 `.hermes-update-paused-gateways.a02e48994992.retired` | 仅元数据 |
| 待认领恢复记录 | 隔离 Home 根单层目录 | 最多 256 个目录项，仅统计 `.hermes-update-paused-gateways.a02e48994992.json.*.claim`，不保存名称 |
| bootstrap 回执 | 隔离 Home 根下 `installs/a02e489949921247/bootstrap/rr-recall-20261023-01.json` | 默认仅元数据，后续具名范围可单列最多 16 KiB 的 RAM JSON 解析，仅输出 identity 匹配布尔 |

每个固定目标检查祖先目录、所有者、权限及 canonical 路径，逐项记录缺失或未知。没有沿 Gitfile 内容寻找其他目录，也没有扫描源码树、读取凭据或执行 git。bootstrap 路径依据当前隔离环境与指定 Profile 名派生，未来执行入口还须固定相同环境和上下文。

## 判据

`recovery_no_pending` 只有在两个早期恢复标记均明确缺失，暂停记录和已退休记录均明确缺失，且定点 claim 枚举完整并为零时才成立。任一未知项保留其未知结论。

bootstrap 与恢复记录分开判断。安装 identity 未获独立证据时为 `UNKNOWN`。已独立证明 identity 为 None 时，官方流程自然跳过。已知 identity 且回执缺失时为 `MAINTENANCE_NEEDED`，不能造回执来跳过。只有另行核准 RAM 读取且身份比较一致时，才可得 `SKIP_MATCHED`。Git checkout 的 identity 解析和 sealed stamp 路径观察留给具体后续范围。

## 本地核验与后续执行门

私有目录 `C:/Users/hechao/.codex/visualizations/2026/11/09/rr-hermes-user-trial-01` 保存 `MAINTENANCE-PREFLIGHT-V2-MANIFEST.json`、完整绝对路径输入表 `MAINTENANCE-PREFLIGHT-INPUTS.json`、`maintenance_preflight_v2.py` 及合成测试。直接运行 probe 的默认入口只输出 `DISABLED`，不会读取 Host。

准备阶段通过 `test_maintenance_preflight_v2.py` 核对默认禁用、未知证据保留、回执读取开关、单目录枚举上限及链接拒绝。V2 在取得第 256 项时保守返回未知，避免继续读取第 257 项。后续由主窗口收取独审结果，再核准单次实际 caller、marker 和精确输入范围。当前测试记录与命令见私有 manifest，复核方法见[预检试用卡](../trials/RR-HERMES-CLI-MAINTENANCE.md)。

本片不能证明 CLI 输入就绪、隔离 Gateway 可用、模型回答或 bootstrap 维护可安全执行。试用时先核默认 probe 的禁用输出及已有合成日志，实际 Host 元数据以之后的具名单次回执为准。
