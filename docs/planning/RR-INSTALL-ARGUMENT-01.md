# RR-INSTALL-ARGUMENT-01：安装路径参数不得隐式变成当前目录

后续切片，前序缓存切片验收后才实施；状态只见[STATUS](../STATUS.md)。
反例原件：私有rr-next-local-assessment-01/ROOT-INSTALL-EMPTY-ARGUMENTS.json。
该反例运行已冻结旧包中的installer（非正在修改的CACHE候选），只用临时目录和skip-verify：
显式runtime空串仍退出0并写空runtime设置；profile-home空串可在当前目录写插件和配置。
不据此声称产品Profile被误写；不使用此反例覆盖尚未实施的修复。

## 范围与行为

只改`tools/hermes_memory_install.py`参数预校验及解析失败处理，新增独立测试与试用卡。
不混入CACHE算法/布局/FILES变更，不改Core、provider、旧测试、Schema或角色显示名语义。

- root、runtime、profile-home三项解析结果必须为非空/非全空白字符串，先校验再Path展开、
  source/config读取、缓存/插件/settings/备份写入或verify。显式空值不变成`.`或默认值。
  这里指业务目标处理，不包含模块导入时已有的__file__/DEFAULT_RUNTIME路径常量计算。
  只用strip判空，不trim非空值或新增通用OS路径校验；有效非空路径字节/空格保持原样。
- 保留已有参数省略时的公开root/runtime默认值；合法显式`.`/相对路径及内部空格保持，
  不借本片新增完整路径认证、runtime真实性证明或一般安装事务。
- 缺参、未知项/多余项、长参数缩写统一固定安装器JSON：
  `{"status": "FAILED", "error": "ARGUMENT_INVALID"}`，退出1、stderr空、无原始参数或usage回显。
  --help仍静态帮助退出0，不打开源/目标或业务。禁长选项缩写，不吞SystemExit/KeyboardInterrupt。
  帮助优先级遵循正常argparse动作顺序，不全局预扫任意help来吞其他错误。
- 既有成功/重复安装、dry-run、缓存固定失败及其他既有非参数错误行为保持。

## 预先验收

- 依赖spy证明三路径空/全空白及解析错误零打开/写入/verify；纯临时cwd/Profile真实CLI证明空路径无插件/config/cache/备份变化。
- 使用有效诱饵cwd/runtime和skip-verify也不能绕过参数预拒绝；参数错误不回显敏感合成哨兵。
- 省略可选路径默认值正例及合法绝对/相对/`.`成功、help/dry-run正例；不因新guard改变缓存拒绝语义。
  默认值正例必须替换为临时DEFAULT_ROOT/RUNTIME及spy；root空值属于预先验收，未混充为旧包已运行反例。
- 保留真实red、必要新旧局部、独审、同源全量与试用卡，未执行项不写PASS。

不接真实Host/模型、真实Profile/默认Home或产品数据；原Host授权仅固定旧包，不自动扩展至新工具。
