# 已观察目录白名单的官方loader试用卡

当前能力与实际结果见[STATUS](../STATUS.md)。本片沿C试用范围复用现用依赖Root，B独立构建路线保留。

核私有OBSERVED-DIRECTORY-LOADER-MANIFEST及固定脚本摘要。目录输入严格绑定实际raw SHA `b9138befba4dd5aa281953d2b4a3ec3afdae67591384efa25a8ccf2a51780d95`，含2581个eligible目录。原始inventory排除敏感目录与links，不能据此豁免loader敏感拒绝。

新工具对已知11祖先前后核dev/ino/UID/GID/mode，.hermes必须0700/1001:1001/ino16237。Root及内部0775目录仅在相对路径与实际白名单身份完全一致时接受，每次该例外前重新核私有锚。未知g+w、foreign owner、identity漂移仍拒，文件无022、敏感、原生扩展、ctypes、网络及BASE外写拒绝保持。原生拒绝可记录最多8个安全公开module标识符，不开放binary或输出内容。

独审后主窗口最多运行一次30秒进程，另2秒收尾观察，固定vendorpython -I-S-B-u与observed-directory-loader-payload.py的/mnt/c路径，stdin EOF、每流接纳16384B。429KB脚本不能塞Windows-c。既有配置32B/fb1及备份36B/4dc只核不改，复用官方loader与同一service的MemoryManager长句prefetch，业务指纹及2轮次/1回忆/游标2前后相同。允许同BASE正常Core元数据写，业务追加/汇总/flush/probe/model均0。

本地日志OBSERVED-DIRECTORY-LOCAL原样运行旧2项测试与新增3项回归，共5项通过。新增覆盖未知目录、foreign UID/GID、inode与0700锚漂移、file g+w拒绝、raw hash及安全module名。测试仅替身与实际已保存metadata，不访问Host；原测试文件与旧helper不改。builder只compile/组合，没有执行Guest。任何失败保留准确UNKNOWN和具体拒绝，不能把路径清单升级成整体环境ABI、全部依赖或用户体验通过。
