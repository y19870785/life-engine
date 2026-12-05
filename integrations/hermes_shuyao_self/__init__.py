"""Hermes 插件：把书瑶本人模式的状态注入默认 profile 的每轮提示。

只对默认 profile（``~/.hermes``）生效；状态根默认 ``~/.life-engine-x2``
（可用环境变量 ``SHUYAO_SELF_ROOT`` 覆盖）。找不到状态文件时静默跳过，
任何异常都不打断对话。只读状态，不发送、不写回。
"""
import logging
from pathlib import Path

try:
    from .injection import build_block, inject, state_root
except ImportError:  # 被 Hermes 以非包方式加载时
    import sys
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    from injection import build_block, inject, state_root

PLUGIN = 'life-engine-shuyao-self'
LOG = logging.getLogger(__name__)


def is_default_profile():
    """只给书瑶的默认 profile 注入；其他 profile 一律跳过。"""
    try:
        from hermes_constants import get_hermes_home
    except Exception:
        return False
    try:
        return Path(get_hermes_home()).resolve() == (Path.home() / '.hermes').resolve()
    except Exception:
        return False


def rewrite(**kwargs):
    if not is_default_profile():
        return None
    try:
        request = kwargs.get('request') or {}
        block = build_block(state_root())
        if not block or not isinstance(request.get('messages'), list):
            return None
        return inject(request, block)
    except Exception as exc:  # 宿主会捕获中间件异常，这里也自己兜住
        LOG.warning('shuyao self injection skipped: %s', type(exc).__name__)
        return None


def register(ctx):
    ctx.register_middleware('llm_request', rewrite)
