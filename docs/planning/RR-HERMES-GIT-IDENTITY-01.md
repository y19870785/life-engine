# Hermes Git 安装身份观察方案

当前能力与执行进度见 [STATUS](../STATUS.md)。本片为正常 CLI 启动维护准备一个真实、只读的安装 identity，保持原 Host 修改版。

## 单次工具边界

唯一 Git 子进程固定为 `/usr/bin/git` 的 builtin `rev-parse HEAD`，目标为 `/home/hechao/.hermes/hermes-agent`。先核系统 binary 的 canonical 路径、父目录、root 所有权、不可被普通用户修改的权限及文件身份，保存元数据。

预检或执行失败都会消费本次 marker。不得自动重试、选择其他 binary、运行 Git hook、解析其他 revision 或发起远端操作。具体实际工具仍须独立审核。

| 固定输入 | 单次范围与门 |
|---|---|
| `/usr/bin/git` 及其祖先 | 仅元数据及实际执行的程序载入，要求 canonical、无链接、root 所有且无组或其他用户写权限 |
| Host 根与 `.git` | 仅元数据，必须是本轮已观察的直接目录拓扑；Gitfile、链接及未知形式停止 |
| `.git/config` | 最多 16 KiB，仅 RAM 检查和 Git 自身读取；不保存原文、内容摘要或 remote 值 |
| `.git/commondir`、`.git/config.worktree` | 仅存在性和类型元数据，存在或未知则停止，不沿外部目录或 worktree 配置扩展 |
| `.git/HEAD`、直接目录内的 refs 与 packed-refs | 仅允许 builtin 对 `HEAD` 的正常只读解析，不主动复制内容、不遍历历史或对象库 |
| system、global Git 配置 | 使用明确环境禁止，global 指向 `/dev/null` |

本地 config 预检采用保守支持子集，拒绝 `include`、`includeIf`、扩展配置、外部 worktree 指定、链接及需要额外解释的语法。出现未支持形式时输出未知并保持 Git 调用次数为 0。检查只输出支持性布尔和文件元数据，不输出键值。具体检查规则和负例须在本地工具中冻结后独审。

## argv 与环境

拟固定 argv 如下，最终工具不得接受自由追加参数。

```text
/usr/bin/git --no-pager
  -c core.hooksPath=/dev/null
  -c core.fsmonitor=false
  -c protocol.allow=never
  -c gc.auto=0
  -c maintenance.auto=false
  -c credential.helper=
  -C /home/hechao/.hermes/hermes-agent rev-parse HEAD
```

子进程清空继承环境，只传入固定 PATH、`LANG=C`、`LC_ALL=C`、本轮 BASE 内的 HOME 与 XDG 路径，以及 `GIT_CONFIG_NOSYSTEM=1`、`GIT_CONFIG_GLOBAL=/dev/null`、`GIT_TERMINAL_PROMPT=0`、`GIT_OPTIONAL_LOCKS=0`、`GIT_NO_REPLACE_OBJECTS=1`、`GIT_NO_LAZY_FETCH=1`。不传凭据、SSH、ASKPASS、代理或自由 Git 环境选项。

Git 最长 5 秒，外层最长 10 秒，最多 1 次调用。stdout 只接受完整的 40 或 64 位十六进制 object ID 及可选换行，RAM 上限 128 字节，达到 128 字节即保守返回未知。stderr 上限为 4096 字节，达到阈值同样返回未知，只保存字节计数。非零退出、超时、输出达到限额及身份变化均保留未知结论。

clean environment 只能隔离 system、global 配置，local config 的范围由上述独立预检限定。Python audit 无法约束 Git native 内部的文件读取，此方案依赖受信任的系统 Git、固定 builtin 和静止的源码目录，不声明强 OS 沙箱或对任意并发 writer 的隔离。真实执行前由主窗口审定此具名读取范围。

refs、packed-refs 的逐项外向链接核验属于尚待验证的边界，native 解析依赖静止且可信的仓库与系统 Git。最终授权范围需包含这一执行条件。

## 与正常 BOOT 衔接

Git 返回的是官方安装 identity 使用的提交 OID，工作树修改仍由各份源码摘要单独绑定。它不能证明工作树与提交内容一致。此观察也不替换正常 BOOT 的真实维护步骤。

后续 BOOT 范围按下表单独审核，当前不执行。

| 动作 | 限定范围与验收 |
|---|---|
| 配置输入 | 使用 `CLI-CONFIG-STAGE-V2-ACTUAL` 的实际新 receipt，62 字节、`3500021e…`、inode `325408`；旧 fb1 helpers 不再运行 |
| 运行环境 | 保持固定 Profile，HOME、XDG、TMPDIR 均在本轮 BASE；官方 `cli.expose_on_path=false` 阻止 launcher 与 PATH 发布 |
| Git 安装 identity | 按最终独审允许的真实只读 Git 路径执行，不注入假返回值 |
| bootstrap 锁与回执 | 仅隔离 Home 下 `installs/a02e489949921247/bootstrap/rr-recall-20261023-01.json`、其 `.json.lock`、`.json.tmp` 及必要父目录，内容必须来自实际执行结果 |
| config 维护 | 先明确官方版本条件与合法配置处理；任何新增 `.env` 内容读取、迁移及备份操作需单列范围，不伪造版本 |
| 可选敏感输入 | 本轮 Profile 下 `.env`、`.op.env` 继续只核真实缺失，不打开存在的内容 |
| state.db | 只核固定 Profile 下文件的缺失元数据，存在时另审读取范围 |
| plugin catalog | 仅固定 Profile 的 `cache/plugin-catalog.json` 缓存删除，无 catalog fetch |
| adoption 与 launcher | adoption 的 stamp 仅元数据，官方已存在或非 blessed 根分支跳过；launcher 使用官方配置跳过 |

`run_steps` 会记录失败结果并继续，回执写入及退出码本身不能作为维护全部通过的依据。验收须检查每一步真实返回值、守卫拒绝、实际写点和前后配置摘要。模型、网络、真实发送、生产 Gateway 操作和 BASE 外写入保持关闭。
