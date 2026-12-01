# Hermes Git 安装身份试用卡

当前能力与执行进度见 [STATUS](../STATUS.md)，具体范围见[Git 安装身份方案](../planning/RR-HERMES-GIT-IDENTITY-01.md)。

## 怎样亲手验

私有目录为 `C:/Users/hechao/.codex/visualizations/2026/11/09/rr-hermes-user-trial-01`。默认运行 `py -3.12 -B run_git_identity_v4.py` 或 `git_identity_observer_v4.py`，应显示 `DISABLED` 与 `git_calls=0`。

最终工具清单为 `GIT-IDENTITY-V4-MANIFEST.json`。主窗口依据已有 Hermes 测试授权语境并核独审后，调用一次 `run_git_identity_v4.py --execute`。已有 `GIT-IDENTITY-V4-ACTUAL.started` 时先收取对应原件。

## 能观察到什么

允许执行时，工具先检查固定 binary、仓库拓扑及最多 16 KiB 的 RAM 配置支持性，再运行一次固定 builtin。合成测试覆盖 include、扩展及外向 worktree 拒绝，stdout 与 stderr 限额，超时和 selector 注册失败后的子进程回收。

实际回执只保存文件元数据、计数、固定原因和通过验证的 40 或 64 位 OID。native Git stderr 的统计字段为字节计数。config 原文、config 内容摘要和 remote 值均不进入回执。

## 证据边界

OID 对应安装提交，工作树修改由各源码摘要继续绑定。native Git 内部读取依赖静止且可信的仓库与系统 binary，refs、packed-refs 的逐项外向链接尚待验证。BOOT 维护、CLI 输入就绪及模型体验各有后续验收范围。
