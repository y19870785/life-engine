# 冻结缓存内容核验试用卡

当前进度统一见[STATUS](../STATUS.md)，范围见[任务书](../planning/RR-INSTALL-CACHE-01.md)。

## 亲手验证

在仓库目录运行（Python 3.11+；本机正式验证用 3.12）：

```powershell
py -3.12 -B -X utf8 -m unittest discover -s tests -p 'test_hermes_memory_install_cache.py' -v
```

测试只创建临时三文件合成源、store 和 Profile，跳过真实服务验证，不接 Hermes/Home/模型。
请用测试复现，不要改写产品真源或历史冻结包来试验。

可观察到：

- 同源完整缓存可复用，合法安装和重复安装的三文件摘要保持一致，dry-run 不创建目录或备份。
- 缓存改写、缺文件、错误类型、不可读、同 hash8 不同完整摘要均明确拒绝，返回固定
  `{"status": "FAILED", "error": "PROVIDER_CACHE_INVALID"}`，退出 1，不打印底层路径/异常。
  失败发生在 Profile 插件复制、settings/installed、config 追加及备份写入之前，既存缓存不修补。
  源在计划摘要与冻结之间变化也须拒绝，不把不同摘要副本安装成旧计划。
- 新副本先在独占 stage 完整核验，再独占创建版本目录、逐文件 `xb` 创建并最终核完整摘要。
  同时出现的空目录或文件冲突也不覆盖；复制/终验失败后不清理 target，后续不完整目标继续拒绝。
- 三文件实际完整且后续重新核验正确的残留可按内容复用，无失败历史标记。
- stage 清理只处理本次已知三文件及目录，核非链接与身份；身份变化或清理失败时留存，不递归删除、
  不转删 target，也不掩盖主失败。

链接范围为 symlink/junction/reparse，核验缓存分支、版本目录及三文件，不新增硬链接拒绝。
本机真实 symlink 创建权限不可用时，该项显示 `skipped`；Windows reparse 与断链另用明确替身覆盖，
不能把替身通过当成真实 junction/symlink 已验收。

## 不能证明什么

版本目录可能短暂可见但不完整；本工具每次完整核验后才复用，不等待或补写其他调用的目标。
这不是全目录原子可见、全安装事务、断电持久性或恶意父目录替换的 TOCTOU 防护。
不遍历整个 root 祖先/Home，不认证 Profile 目的目录或硬链接别名。
既有 FILES、hash8 布局、配置协议和历史包不变；本地合成验证不代表真实 Host 加载或发送验收。
