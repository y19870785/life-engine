# 隔离 BOOT 的配置维护分支

当前能力与进展见 [STATUS](../STATUS.md)。本片为[正常 BOOT 范围](RR-HERMES-GIT-IDENTITY-01.md)补齐配置维护条件，实际配置及 env 读取、BOOT 执行仍按最终具名范围审核。

## 版本条件

公开候选为 62 字节、SHA256 `3500021e24e2535b4a1e2eb3f283b4c59659145408c703314b8c9fb9947c86e1`，只含 `memory.provider` 与 `cli.expose_on_path`。实际基线使用 `CLI-CONFIG-STAGE-V2-ACTUAL` 的配置 receipt，inode 为 `325408`。

| 官方判断 | 源码指针 | 对本轮候选的静态推导 |
|---|---|---|
| `stamp_missing_config()` | `config_version_stamp.py` 第 105 行 | 配置存在时直接返回 `False` |
| `read_config_version_stamp()` | 同文件第 61 行 | 原始 mapping 没有 `_config_version`，返回 `stamp=None` |
| 最新版本 | `config_defaults.py` 第 2709 行 | `DEFAULT_CONFIG._config_version=52` |
| 支持下界 | `config_migrations.py` 第 28 行 | `SUPPORT_FLOOR_VERSION=12` |
| `step_migrate_config()` | `post_update.py` 第 83、86 至 93 行 | `current=0`，当 `agent_browser_env_pending()` 为 `False` 时，官方返回 `ok=True / skipped=below-support-floor` |

上述分支在第 95 行备份和第 97 行迁移调用之前返回。该分支成立时，配置、env、版本标记及迁移备份均保持原内容。未来执行应保存实际返回值与前后摘要。

## 必要执行输入

| 输入 | 精确范围 | 执行前条件 |
|---|---|---|
| `Profile/config.yaml` | 当前固定 Profile 的配置，核 62 字节、`3500021e…` 与实际 receipt 身份 | 原始读取仍得到同一候选 mapping，实际 stamp 为 `None`、latest 为 `52` |
| `Profile/.env` | 仅 nofollow 缺失元数据，保留既有 missing-only 适配 | 真实 `ENOENT`，目录身份与权限一致 |
| `Profile/.op.env` | 外层正常 config bootstrap 使用的既有缺失检查 | 真实 `ENOENT`；browser pending 的 resolver 本身只列 `.env` |
| `HERMES_MANAGED_DIR` | 纯净进程环境白名单 | 未设置 override |
| `/etc/hermes` 与官方 `get_managed_dir()` | 目录存在性与官方解析结果 | 要求官方返回 `None`，这一真实条件尚待具名观察 |
| `AGENT_BROWSER_*` | 本轮进程环境白名单 | 全部缺失，只记录检查布尔 |
| 版本与 browser Python 源 | 固定源码摘要及有限函数行窗 | 使用本片保存的版本，源码变化时重新核验分支 |

`agent_browser_env_pending()` 先读原始配置，再通过 `resolve_home_dotenv()` 处理当前 Home 的 `.env`，managed 目录存在时还会添加其 `.env`。resolver 的 `_parse_dotenv_file()` 直接尝试读取文件，并由外层捕获 `OSError`。因此未来 runner 应先要求 `get_managed_dir()` 返回 `None`、固定 Profile `.env` 确实缺失且环境没有 `AGENT_BROWSER_*`，再调用官方步骤。

这些条件将 pending 限定为空值分支。managed 目录或敏感输入出现时，保留未知并停在实际读取之前。使用正常纯净环境验证，避免注入 pytest 标记来改变 managed 目录判断。

## 写入范围

本片条件成立时，`step_migrate_config()` 只返回官方跳过结果。配置的 `.tmp`、迁移备份、env 重写及版本更新均位于未进入的迁移分支。正常 BOOT 外层仍会执行已经单列的锁、真实回执、缓存与日志动作，继续使用原范围表。

源码证据在私有目录的 `BOOT-CONFIG-MIGRATION-STATIC.jsonl`、`BOOT-CONFIG-MIGRATION-LEAVES.jsonl`、`BROWSER-PENDING-DOTENV-STATIC.json`、`BROWSER-PENDING-PARSE-STATIC.json` 与 `BOOT-MANAGED-DIR-STATIC.json`。这些产物记录 Python 源码观察。本片没有执行实际版本检查、env 读取或 BOOT，也没有新增行为测试。
