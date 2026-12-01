# H5/H6 单次解释器观测：具名真实范围提案

本文件是可审阅的范围提案，不授执行权限；当前状态只见[STATUS](../STATUS.md)。工具依据[H5](RR-HOST-H5-VERSION-01.md)、[H6](RR-HOST-H6-EVIDENCE-01.md)及[本机管道附录](RR-HOST-H6-NATIVE-PIPE-ANNEX.md)。

## 拟执行范围

仅使用原已运行的Ubuntu、hechao（uid/euid1001）。先执行`C:\Windows\System32\wsl.exe --list --running --quiet`，确认原已运行，否则停止，不启动发行版。随后仅一次固定系统Python stdin运行器：`wsl.exe --distribution Ubuntu --user hechao --exec /usr/bin/python3 -I -S -B -`。

stdin完整payload SHA256：`b0935000bd90644a7ff2d3f69b0210137873a1185c3b3023cf11f8dd4da97389`。
Windows接收器SHA256：`030ec9215f07ee84bacea877f9764de3196b4efd0daabdb1ef6a563a6b3ea5e1`。
H6任务书SHA256：`8ceae7b9811fc9a80a44fe698f791e4f56ec7c11caec34ec202f6fa5fd094767`。

解释器候选只在原managed前缀具名链内从python3开始核元数据，终点必须python3.14、regular、115747328字节。目录总预算16（含tmp/HOME），候选4、readlink4，链接接受4096/16384；不做额外用户态内容读取或重hash；执行时内核加载文件不属于该零计数承诺。打开目标一次并以该fd执行，不退回路径重解析；不声称H3历史摘要不可变认证。

固定目标argv为T、-I、-S、-B、-c及`import sys; print((tuple(sys.version_info),sys.hexversion,sys.abiflags,sys.implementation.name,sys.implementation.cache_tag))`。仅一个目标进程尝试，不重试，不安装/修补依赖。系统Python启动小段随后fd exec目标；没有Hermes入口、业务模块、工具/MCP或模型调用。

Linux仅允许新建`/tmp/life-engine-rr-h5-version-20261031-v1`一个目录，0700、uid1001，作为HOME/cwd；已存在即拒绝。结束只在本次创建回执、身份一致且为空时rmdir；不递归删除，不复用/清空未知目录，不修改现有角色、Profile或产品数据。环境仅LANG=C、LC_ALL=C、TZ=UTC、HOME=该目录。

目标stdout/stderr各接受4096字节，观测5秒加收尾1秒；Windows运行列表步骤双流各4096字节，目标机器帧步骤stdout/stderr分别16384/4096字节；各步骤观测12秒加收尾2秒。达到cap即保守停止，无无界communicate或缓存。来源固定，但不是强OS沙箱；正常动态加载器/stdlib启动读取可能发生，flags/env不能保证零访问或无副作用，也不能验证发行来源可信。

## Windows证据与停止

证据只写本机私有`C:/Users/hechao/.codex/visualizations/2026/11/01/rr-host-h6-evidence-01/ACTUAL/RUN-001`，只不存在才创建，独占新文件不覆盖，拒链接/重解析。保存实际命令/stdin摘要/时间/预算/exit/收尾、外层流和目标已接受前缀。失败不冒称流完整；原始字节/base64不回显用户摘要，不执行帧中路径或代码。

真实授权文件AUTHORIZATION.json只可在用户明确同意本具名范围后生成；当前只有PROPOSED-AUTHORIZATION.json。调用前root再核task/payload/receiver全部摘要及独审回执，STARTED先落盘，单次尝试失败亦消费。进程或目录收尾未知即停止并保留证据；不新增Host补杀命令、不重试、不扩大预算。

Windows匿名管道的本机实测不能代替WSL stdin文件重定向兼容或目标运行验收。即使观测成功，也最多取得候选自报版本和ABI标签；不证明扩展ABI兼容、Hermes依赖/隔离、五请求硬上限或角色体验自然度。原六门、W1/M1、Schema、真实发送/调度/Gateway门禁保持。

本提案需要的只是新增真实Host执行/临时目录写入范围确认，代码与证据技术审核由代理完成，不要求用户审代码。
