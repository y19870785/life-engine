# CATALOG-ADAPTER 全mock试用卡

任务见[适配任务](../planning/RR-HOST-SOURCE-CATALOG-ADAPTER-01.md)，范围见[已审设计](../planning/RR-HOST-SOURCE-CATALOG-ADAPTER-DESIGN.md)，当前能力只见[STATUS](../STATUS.md)。

在 `C:/Users/hechao/.codex/visualizations/2026/11/08/rr-host-source-catalog-adapter-01` 运行：

```powershell
py -3.12 -B -X utf8 -m unittest discover -s . -p 'test_adapter*.py' -v
```

此命令只启动正常本地测试解释器，所有被测目标OS、Native、Transport使用替身；不要执行stdin Guest、填permit或连接真实Fs。直接运行完整Guest文件只显示PROPOSED_NOT_GRANTED，invoker内PERMIT_BYTES/EXPECTED_PERMIT_SHA均None。

可观察：末次root guard仍可用独立anchor且最后close；排除项不stat，rawFD/iterator返回后失败仍唯一收尾；每个Python目标OS入口实调用与独立账本相同；UID/链接/硬链/device/变更/预算/期限/关闭异常清空kernel_report；严格内外codec、真实1MiB门与降级exit2；receiver按list12+2、target45+2收取，畸形/超时/stderr/退出不符不保存名称；早claim失败仍消费且旧scope拒绝。

当前证据：FINAL-TERMINAL、FINAL双流、FINAL-MANIFEST、IMPLEMENTATION-SOURCE-BINDING及三完整artifact。首RED/阶段GREEN真实保存。最终9 tests/exit0仅证明这些合成替身路径；不证明真实祖先/目标文件、stdlib内部dup/全进程FD硬峰值、Host清理、源码完整性/ABI/安装/体验。名称规则不是secret检测，SOURCE_SUBSET/INCOMPLETE不等完整源码。

13秒启动余量、61秒名义两阶段预算不是硬wall承诺；外层传输停止不证明Guest终止。未请求或取得名称披露许可，实际提案/单次运行器须代码审后由root具名冻结。证据runner拒覆盖FINAL，复验用上面的直接命令，不覆盖原回执。


## R2局部修复复验

原9项源码和卡保存在R1-CODE-PRESERVED，当前来源见私有 `R2-FINAL-MANIFEST.json`，新3+原9一次实际GREEN见 `R2-GREEN-TERMINAL.json`（12项/exit0）。只核新修复可运行：

```powershell
py -3.12 -B -X utf8 -m unittest test_adapter_r2 -v
```

可观察非法/duplicate Model FD返回结清预留、保归属未知而不宣称closed；scandir前预算拒绝不伪造constructor取得，原5FD仍唯一关闭；独立cleanup超过2秒清空kernel且继续其余关闭，实际close失败优先。上述只是受控Model，不证明真实FD泄漏、标准库内部上界或Host清理；协议next语义与所有原caps未扩。
