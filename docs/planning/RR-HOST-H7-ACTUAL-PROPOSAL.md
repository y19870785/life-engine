# H7：修复后单次版本标签观测提案

当前状态见[STATUS](../STATUS.md)。这是新具名范围提案，不恢复或复用已消费的H6许可。技术依据[H7本地任务](RR-HOST-H7-SOURCE-IDENTITY-01.md)及[H5/H6原观测范围](RR-HOST-H5-H6-ACTUAL-PROPOSAL.md)。

## 范围不扩张

仅原已运行Ubuntu、hechao（uid/euid1001），先固定wsl.exe --list --running --quiet，未运行即停，不启动发行版。随后仅一次`C:\Windows\System32\wsl.exe --distribution Ubuntu --user hechao --exec /usr/bin/python3 -I -S -B -`，stdin仍为原受审Host payload `b0935000bd90644a7ff2d3f69b0210137873a1185c3b3023cf11f8dd4da97389`。

目标只在`/home/hechao/.hermes/tools/python-3.14.7+20260901-linux-x64/bin`从python3跟随具名链，终点必须python3.14 regular/115747328；只额外元数据、不用户态重读/重hash内容，内核执行加载另计。一次no-follow fd打开并执行，固定-I/-S/-B/-c源码仅打印sys.version_info、hexversion、abiflags、implementation.name/cache_tag。无Hermes、业务模块、工具/MCP、模型或发送。

Linux只允许创建`/tmp/life-engine-rr-h5-version-20261031-v1`一个新0700/uid1001目录，作HOME/cwd；已存在拒绝，结束仅本次身份且为空才rmdir，不递归删除或改现有角色/Profile/产品数据。env仅LANG=C、LC_ALL=C、TZ=UTC、HOME=该目录。总目录预算16/候选4/readlink4/链接接受4096及16384不变；目标双流各4096、观测5秒加收尾1秒。Windows列表双4096、机器帧16384/4096，各12秒观测加2秒收尾。cap即停、无无界缓存，失败不重试、不补Host命令。

## 修复版与新许可

新完整receiver SHA `44de30908f8407146ff7a0da2411717e4fbe9e6d2447e8d5464b244fb7d72f76`；惰性complete invoker实盘SHA `5d48d45dbbd2719f13c5a269a68b412c523f09041d3ae0b880c1a847473964b2`；任务书SHA `6a10641974a388718557b87897471236cf1ed066cad74897ed26965067d83d38`。

新root为`C:/Users/hechao/.codex/visualizations/2026/11/01/rr-host-h7-source-identity-01`，authorization_id为RR-HOST-H7-SOURCE-IDENTITY-01。新AUTH字段固定authorization_id/status/root/task_sha256/receiver_sha256/payload_sha256/nonce/argv，外部permit再加authorization_sha256绑定其精确字节。只有用户明确批准后，root才能在新root登记授权并将批准的permit bytes与预设sha填写进受审调用模板；当前PERMIT及expected均None，只有PROPOSED-PERMIT。

模板不接受CLI/env/model输出覆盖许可；填写批准数据后再核所有绑定和派生调用器数据差异，记录派生源码hash与用户回执，然后单次执行。外部permit校验通过后立即INVOKER-ATTEMPT独占fsync，先于内部AUTH/native读取、payload读取、ACTUAL或Popen；失败/半写/既存标记一律不重试、不删除恢复。Python代码尚未启动的失败仍由root外层调用回执记录，不夸称应用marker可覆盖该阶段。

Windows证据仅新root内INVOKER-ATTEMPT/INVOKER-RESULT及ACTUAL/RUN-001和授权/调用原件，拒链接/重解析/覆盖，无递归删除。来源native读取保完整ChangeTime、创建/写入时间、128bitID、大小及属性；已对旧失败AUTH做独立只读兼容验证，但该诊断不恢复旧许可。

## 证据上限

前次H6在本地FORMAT_REJECTED、没有内部STARTED/ACTUAL，按门顺序推断未启动Host；不是独立进程trace。此次提案允许一次新的外部调用，失败也消费，不因未启动Host而续用。

Windows来源读取修复和本机native兼容不证明WSL stdin文件重定向或版本观测成功。正常loader/stdlib可能读取，flags/env不是强OS沙箱；不保证零文件访问或任意二进制无副作用。成功也只是版本与ABI标签线索，不是扩展ABI兼容、Hermes依赖/隔离、模型五请求硬上限或角色自然度验收。原六门/W1/M1/Schema/发送/Gateway门禁保持。

此处只请求新增一次真实Host执行及具名临时目录写入范围；代码与证据审核由代理完成，不请用户审代码。
