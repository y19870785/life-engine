# C路线当前依赖Root的官方loader试用卡

当前能力与结果见[STATUS](../STATUS.md)。本片是C试用路径的既有依赖复用，用户已选B独立构建路线保留。

## 新增读取范围

只新增 `/home/hechao/.hermes/installs/a02e489949921247/environments/94dee0b1f4f64794b975dd47ea79a26f/venv/lib/python3.14/site-packages` 这一Root的代码及资源导入读取。先核canonical与全部固定祖先的目录身份、UID0/1001及无组/其他用户写权限，Root须UID1001，导入前后身份相同。文件及子目录须regular/directory、UID0/1001、无组/其他用户写权限，不跟越界链接。敏感名称拒绝保留，不能据此保证识别任意混放秘密。未知.so/pyd/dll/dylib导入及ctypes保持拒绝，不自动放行原生依赖。

固定PID512再次核sameUID、vendor exe及hermes_cli.main，公开PYTHONPATH必须仍含exact Root。cmdline和有界environ只在RAM校验，不输出原argv或其他键值，不复制进程环境。仅手动加这一个Root，优先级为HOST后、vendor site前，不执行site/.pth，不bootstrap/下载/安装，不跟随新发现路径。该路径与目录身份不能证明整体环境ABI、完整依赖闭包或不可变来源。

## 配置与业务观察

旧206快照只把config.yaml一行更新为已实际修复的32字节新hash `fb1f3695da2f1dffb1341f837452b6d7b0d3719bc609580e609c380322ce48d9`、dev2080/ino710275。唯一备份当前动态nofollow核regular/UID1001/36B及旧4dc摘要，并核前后identity，不能称已固定历史inode。只核验，不再次修正或覆盖。

复用受审SQLite/TZ及官方loader流程，读取memory.provider与isolation_mode而不改变，finder必须精确新Profile。真实MemoryManager初始化后使用同一service前后核2轮次/1Soul与canonical回忆/游标2、业务记录指纹相同，长句prefetch含第三层和扮演边界。允许同BASE正常Core运行元数据写，禁止新增业务轮次、汇总、flush、probe和模型，不触CLI/Gateway。输出只含数量/布尔/hash及受限拒绝分类。

## 怎样验

先核私有REUSED-SITE-MANIFEST与payload SHA，独审通过后由主窗口仅启动一个30秒进程，另2秒收尾观察。固定vendorpython -I-S-B-u与reused-site-combined-payload.py的/mnt/c路径，stdin EOF，每流接纳16384B。期限与接纳门沿原工具边界，Python audit不能证明OS强隔离或所有原生库内部行为。

本地最终2项替身测试只覆盖新增Root读写/敏感/原生拒绝和PID环境接线。首轮遗漏Path.stat替身产生Windows本地不存在路径错误，已保存原流并补mock，未访问Host。随后补大小写.env拒绝与祖先快照状态记录，原稿保留，最终测试通过。原record/loader失败回执、旧nonce、组件和产品源码保持。任何缺依赖或拒绝均保留UNKNOWN，不能把目录路径观察写成环境就绪。
