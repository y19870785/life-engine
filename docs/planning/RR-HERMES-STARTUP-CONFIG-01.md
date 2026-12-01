# 隔离 Hermes 启动配置闭环

当前能力见[STATUS](../STATUS.md)。本片承接既有隔离启动及用户手测授权，不扩大模型、发送、生产或Schema范围。

## 一次配置完整必要链

固定 Profile 为 `/home/hechao/life-engine-rr-validation/rr-20261023-01/hermes-home/profiles/rr-recall-20261023-01`。原配置91字节，SHA256 `989b465c078a4401afc4ed10316ade409b403c50677e7d6e0e0afef446477cea`。先复核静止、属主/父链/无链接、原字节与独占锁，再以新具名备份和临时文件原子替换；保留原件，不使用已消费旧安装入口。

保留原memory、cli及gateway.standalone三项，统一增加：

```yaml
gateway:
  standalone: true
  unmanaged_idle_exit_seconds: 10
model_catalog:
  enabled: false
agent:
  disabled_toolsets:
    - all
```

实际候选应为完整合法YAML，不能追加重复gateway键。私有 `V53-CONFIG-CANDIDATE.yaml` 只作为本地待审字节，不代表已经写入Host。

## 源码依据与验证门

固定私有证据根仍为 `2026/11/09/rr-hermes-user-trial-01`。

- `CATALOG-CONTROL-V53-STATIC.stdout.bin` 中 `_load_catalog_config` 读取 `model_catalog.enabled`，官方 `get_catalog` / `refresh_catalogs` 在False时直接退出。这与本轮已证三次被拒目录刷新来源对应，不倒推所有历史轮。
- `IDLE-EXIT-V53-STATIC.stdout.bin` 中 `gateway.run_idle_exit` 默认600秒；`idle_exit_seconds` 正常读取 `gateway.unmanaged_idle_exit_seconds`。只改变该隔离配置，不修改客户端/任务/适配器/cron/kanban/admission等busy gate，不伪造idle或关闭listener。
- `TOOL-CLOSURE-V51-STATIC.stdout.bin` 中官方最终扣除路径支持禁用all。必须用官方解析与实际工具集合复核，空集合未被证明前不启动模型。UI展示与执行被guard拒绝不能替代此门。

实现复用已有配置stage的静止检查、独占新备份、fresh复核、fsync/replace及官方解析设计。新增局部测试及独审覆盖原字节变化/已有备份/身份或链接变动/非静止拒绝、三字段真实解析、原memory/provider保持。不得修改旧安全断言。每个实际工具独审后由唯一执行者运行一次，新marker不能复用旧许可。

配置实际回执取得后，用新的bytes/SHA/inode/mtime精确重绑后续runtime相关guard和固定预检，不盲目全局替换数字91或放开未知配置。复用已充分V50 Git、V51诊断、V52 SIGINT及可选预热证据；原Host程序与产品Python保持。

## 实际验收

同一条零模型启动链须同时取得真实输入render/ACK/PID就绪、受控 `/quit`、CLI正常0、Gateway按官方idle-exit正常0、完整workers、业务before/after一致及全部网络/模型/submit/tool最终计数0。原32/4096/64KiB、120/180/600/615测试预算与安全门保持。失败保原件，不以cleanup或局部成功替代终态。

试用方法沿[输入退出查验卡](../trials/RR-HERMES-INPUT-COMPLETION.md)，配置完成后补精确新入口及回执。零模型整体验收与实际空工具集合通过后，继续既有至多三会话/五次实际请求范围内的模型准备：默认端点与模型预检、Host正常凭据解析以及所有重试/辅助请求的调用前统一预扣仍须闭合；不能证明就保持模型不调用。
