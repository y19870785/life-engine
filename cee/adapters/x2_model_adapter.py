"""x2_model 适配器：把受控模型出口包装成 CEE 的 ModelPort。

这是 cee/ 里唯一允许引用 tools/ 的文件（依赖边界由测试豁免本文件）。
账本、预算、传输错误沿用它自己的实现；本适配器不重试、不吞错。
"""
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]


def make_port(config_path, tools_dir=None):
    tools = Path(tools_dir) if tools_dir else REPO / 'tools'
    runtime = REPO / 'runtime'
    for path in (str(tools), str(runtime)):
        if path not in sys.path:
            sys.path.insert(0, path)
    import x2_model  # noqa: PLC0415  (延迟导入，避免包导入时依赖 tools)

    config = x2_model.ModelConfig.load(config_path)
    ledger = x2_model.Ledger(Path.home() / '.life-engine-x2' / 'ledger' /
                             (config.authorization_id + '.json'), config)
    client = x2_model.ModelClient(config, ledger)

    class Port:
        name = config.model

        def complete(self, messages):
            return client.reply(messages)

    return Port()
