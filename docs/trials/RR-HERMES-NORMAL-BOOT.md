# Hermes 隔离正常 BOOT 试用卡

当前能力与验收结论统一见 [STATUS](../STATUS.md)。本卡说明如何检查隔离维护结果。

## 亲手核验

1. 打开私有证据目录 `C:/Users/hechao/.codex/visualizations/2026/11/09/rr-hermes-user-trial-01`，先检查 `BOOT-RUNTIME-MANIFEST.json` 和独立审核意见。
2. 如果 `BOOT-RUNTIME-ACTUAL.started` 已存在，直接查看该次 terminal 与 stdout/stderr 原件。该 marker 对应单次执行，保留原件。
3. 检查真实五步结果 `adopt_blessed_checkout`、`migrate_config`、`state_db_guard`、`drop_live_plugin_catalog`、`expose_cli`，每步 `ok` 必须为 true，实际维护回执须与这些结果一致。
4. 检查隔离配置仍为62B、SHA `3500021e24e2535b4a1e2eb3f283b4c59659145408c703314b8c9fb9947c86e1`，Git 请求一次且子进程清理完成，模型请求为0。

`migrate_config` 的 `below-support-floor`、`state_db_guard` 的 `no-state-db` 和 `expose_cli` 的 `config-disabled` 属于本片预期官方分支。正常维护 warning 保存在有界 stderr 原件中。失败步骤与失败回执保留供定位。

## 证据边界

本地合成回归仅证明传输约束和验收判断。真实 BOOT 结果须以本次原件与独审为准。正常 BOOT 准备不能证明正常交互 CLI、Gateway、模型回答或自然度，后续仍需各自实际验证。

## 具名依赖恢复核验

恢复片的单次原件前缀为 `BOOT-PSUTIL-RECOVERY-V2-ACTUAL`。先检查 `psutil_native.initialized` 与精确 Native 输入核验结果，再检查 `boot_recovery.failed_record_preserved`。本轮旧维护回执应完整保存在同目录唯一 `.failed-boot-20261111-psutil-backup` 文件，旧回执 SHA 为 `c70fe6dac4acf7f5d0fde87d60d0c9928554a32e3768d47b5f79e716e5e8eb3d`。随后检查真实五步与新官方回执。初始化失败时，旧回执应继续保留在原路径。
