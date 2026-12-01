# 手动汇总参数边界试用卡

当前进度统一见[STATUS](../STATUS.md)，范围见[任务书](../planning/RR-FLUSH-ARGUMENT-01.md)。

## 亲手验证

在仓库目录运行（Python 3.11+，本机正式验证用 3.12）：

```powershell
py -3.12 -B -X utf8 -m unittest discover -s tests -p 'test_hermes_memory_flush_arguments.py' -v
```

测试只创建临时合成 store/Profile，并使用依赖 spy 与真实 CLI 子进程，不接真实 Hermes/Home/模型。
无需对产品真源执行空路径或错误参数实验。

可以观察到：

- 缺参、未知参数、额外位置参数及长参数缩写被拒绝，退出 1，只输出一行
  `{"ok": false, "failure_code": "ARGUMENT_INVALID"}`，stderr 为空，不回显输入或 usage。
- root/profile-home 的空串或全空白在路径展开、打开 store 前拒绝。
  即使子进程当前目录恰好是已有 store，空 root 也不汇总；业务数据库逻辑快照、state 和 cursor 不变。
- `--help` 保持静态帮助并退出 0，不打开业务。
- 有效显式绝对路径、相对路径及 `.` 仍可用；默认汇总为候选，显式 `--accept` 的接受行为保持。
  不存在新轮次仍返回 `NO_PENDING_TURNS`。
- `FlushError.code` 仅精确字符串白名单可输出，任意文本、容器、字符串子类或伪装对象均只报
  `FLUSH_FAILED`。既有布局码及三个精确 `MemoryFailure` 诊断白名单保留。

## 不能证明什么

本片只收紧参数与终端错误输出，不认证路径所有权；明确的相对路径、`.`、tilde 仍依赖调用方环境。
不修改 store 布局、游标、摘要、检索、候选接受或 Core 的安全拒绝，也不自动迁移或恢复。
数据库快照证明的是逻辑业务数据无变化，不承诺 SQLite 物理文件/锁副作用完全不存在。
本地合成测试不代表真实 Host 或真实发送验收；帮助的 `SystemExit(0)` 正常透出，未吞进程控制异常。
