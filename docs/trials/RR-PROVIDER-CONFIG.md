# Provider 配置失效保护试用卡

当前进度统一见[STATUS](../STATUS.md)，边界见[任务书](../planning/RR-PROVIDER-CONFIG-01.md)。

## 亲手验证

在仓库目录用 Python 3.11+（本机正式验证用 3.12）运行：

```powershell
py -3.12 -B -X utf8 -m unittest discover -s tests -p 'test_hermes_memory_provider_config.py' -v
```

该测试只在临时目录复制插件、安装合成配置，使用替身记忆服务，不接真实 Hermes、模型或 Soul。
它同时验证复制包与非包两种导入：隔离子进程禁用真实 Host SDK，核对加载的服务来自复制目录。

可观察到：

- 完整 settings 精确传递三个目标及角色；构造期间不创建服务或访问目标目录。
  后改 settings 或环境不会改变既有实例的快照。
- 坏 JSON、UTF-8、非对象、缺目标或非法类型使实例禁用；诱饵环境不会补齐或换目标。
  默认 Home 展开被访问哨兵阻止；读取异常和目录入口明确禁用。
- 只有真正缺 settings 时才允许三个显式环境目标；少任意一个均禁用。
- 精确 `auto_record=False` 保留读取能力，但写轮次、会话结束、reset 切换均不调用记忆写入/汇总。
  普通非 reset 切换只更新会话标识，不新增服务探测。
- 服务构造、可用性、召回、渲染、写入、汇总、注册的普通异常不会透出回调。
  可用性必须精确为 `True`；渲染非字符串时不注入上下文。单次回调不内部重试，后续回调可探测同一目标。
- 本地 `unavailable_reason()` 仅返回空串或固定码：`CONFIG_MISSING_TARGET`、
  `CONFIG_READ_FAILED`、`CONFIG_INVALID`、`SERVICE_UNAVAILABLE`、`PROVIDER_REGISTRATION_FAILED`。
  不读取服务自由文本诊断，不将路径、异常或对话写入该诊断或模型 prompt。

断链场景以 `lstat` 成功而读取报缺失的替身模拟，未要求 Windows 创建真实符号链接权限。

## 配置兼容与恢复

已有 settings 是完整权威配置，必须含 `runtime_path`、`root`、`profile_home` 三个精确字符串。
路径不得为空、含外围空白、NUL 或孤立 surrogate；内部空格保留。`character_name` 可省略，
给出须为字符串；`auto_record` 可省略默认 True，给出须为精确布尔值，`"false"`、0、null 均无效。
现有安装器生成的完整配置保持兼容。

依赖部分配置、默认 store 或 `~/.hermes` 的旧用法被有意收紧；缺文件时必须同时显式设置
`LIFE_ENGINE_RUNTIME`、`LIFE_ENGINE_RECALL_ROOT`、`HERMES_PROFILE_DIR`。无自动迁移、补写或目标恢复。
修改配置后需要调用方创建新的 provider 实例，既有禁用快照不会因环境改变自行恢复。

显式 Python service 注入属于可信依赖注入，跳过配置/环境读取，身份元数据为空；不是配置可开启的模式。

## 不能证明什么

这只证明本地包装层行为，不证明真实 Hermes MemoryManager、真实发送或模型回合验收。
普通 Exception 隔离不吞 `KeyboardInterrupt`/`SystemExit`，不承诺模块导入或 Host SDK 故障修复，
也不承诺撤销宿主部分注册副作用。相对及 tilde 路径仍由调用方当前目录/Home 解释，
有效配置及 `identity_signature` 的原 root 元数据不是完整路径认证或权限证明。
未修改 Core、记忆语义、安装协议或已有冻结插件包；已有安装副本不会自动升级。
