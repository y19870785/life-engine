# 隔离启动配置查验卡

当前能力见[STATUS](../STATUS.md)，完整范围见[配置任务书](../planning/RR-HERMES-STARTUP-CONFIG-01.md)。

本片单次入口为私有 `run_startup_config_v53.py`，须在独审与fresh PREEXEC之后由唯一执行者运行。它只修改固定隔离 Profile 的config.yaml，不启动聊天或模型。

## 怎样亲手查验

查看 `STARTUP-CONFIG-V53-ACTUAL.terminal.json` 的 `result.config_change`：原配置应为91字节/SHA `989b465c…`；完整候选应为197字节/SHA `9d81233c…`。新备份名称为 `config.yaml.rr-startup-v53-backup-20261121`。核对before/backup/after的字节、摘要、属主、权限和身份记录，及官方解析、目录关闭和独占锁释放字段。已有同名备份、活Gateway、PID/socket/pointer或原配置变化时应明确失败并保留现物。

官方解析应确认memory.provider仍为life_engine、cli.expose_on_path仍为false、gateway.standalone仍为true，并有 `model_catalog.enabled=false`、`gateway.unmanaged_idle_exit_seconds=10`、`agent.disabled_toolsets=[all]`。官方catalog get/refresh应在禁用门返回空/False，不请求网络。

## 能证明与不能证明什么

本片证明正常配置更新、备份和解析；实际工具定义集合仍标 `NOT_PROVEN`。真实工具集合、Gateway正常idle-exit、完整workers和业务after，必须由新配置精确绑定的后续启动链验证。配置成功不代表模型回答成功。

持有原Gateway flock期间执行静止检查和替换；该锁覆盖合作的Gateway启动，不提供任意外部写入者的原子比较替换保证。替换前重新核原件、备份和暂存件；解析或清理失败保留精确阶段及备份，不自动覆盖或重放。原安全拒绝、256/更早具名缺失文件预算和实际工具guard都不因本配置放宽。后续启动应使用实际回执中的新bytes/SHA/inode/mtime，旧入口会拒绝配置变化。
