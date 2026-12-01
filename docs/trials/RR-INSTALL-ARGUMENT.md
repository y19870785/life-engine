# 安装器路径参数试用卡

当前进度统一见[STATUS](../STATUS.md)，范围见[任务书](../planning/RR-INSTALL-ARGUMENT-01.md)。

## 亲手验证

在仓库目录运行（Python 3.11+；本机正式验证用 3.12）：

```powershell
py -3.12 -B -X utf8 -m unittest discover -s tests -p 'test_hermes_memory_install_arguments.py' -v
```

测试只用临时 Profile/runtime/store 与替身验证，不访问默认 Home、真实 Host 或模型。
不要在产品 Profile 上手动试验错误参数。

可观察到：

- root、runtime、profile-home 显式空串或全空白时退出 1，仅输出一行
  `{"status": "FAILED", "error": "ARGUMENT_INVALID"}`，stderr 空，不回显参数或 usage。
  依赖 spy 证明业务 Path、source、digest、freeze、verify 均不调用。
- 临时 cwd 同时放置有效诱饵 Profile/runtime，且指定 skip-verify，空路径也不会写插件、
  config、缓存、settings 或备份；不再把显式空值解释为当前目录。
- 缺参、未知/多余参数及长参数缩写同样固定拒绝。`--help` 保持静态帮助并退出 0，不访问业务。
  帮助遵循 argparse 动作顺序，例如参数缺值已先触发错误时，后面的 help 不会覆盖该错误。
- 省略 root/runtime 保留原公开默认值；默认值正例在测试中替换为临时路径，并以 spy 验证。
  显式绝对路径、相对路径、`.`、内部空格、dry-run、重复安装保持可用。
  guard 只用 strip 判空，不 trim 非空值，也不改变角色显示名语义。

## 不能证明什么

这是业务目标预校验，不包括模块导入时已有的 `__file__`/默认 runtime 常量计算。
没有新增通用 OS 路径认证、runtime 真实性证明或安装事务保证；相对及 tilde 路径仍依赖调用方环境。
缓存算法、三文件清单、hash8 布局及配置协议不变，缓存的真实 symlink 权限跳过边界仍见
[缓存试用卡](RR-INSTALL-CACHE.md)。本地合成验证不代表真实 Host 加载或发送验收。
