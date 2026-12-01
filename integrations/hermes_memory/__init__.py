"""Life Engine 记忆 provider for Hermes.

官方扩展点：``agent.memory_provider.MemoryProvider`` → ``MemoryManager`` 分发，
每轮调用 ``prefetch(query)`` 把召回内容注入上下文。

行为：
- ``sync_turn``    每轮把 user/assistant 文本写入 Life Engine 的角色扮演世界
- ``on_session_end`` 把本轮会话汇总成一条 Soul 回忆录（虚构共同经历）
- ``prefetch``     读出 Soul 回忆录，带"这是角色扮演"边界后注入

配置失效时禁用，不选择其他目标；生命周期普通异常在包装层隔离。
本地固定诊断不进入模型上下文，不承诺宿主注册副作用的回滚。
"""
from __future__ import annotations

import json
import os
import sys
from pathlib import Path
from types import MappingProxyType

try:  # Hermes 运行时
    from agent.memory_provider import MemoryProvider
except Exception:  # 仓库内单测没有 Hermes
    class MemoryProvider:  # type: ignore[no-redef]
        """仓库内测试用的最小替身。"""

try:
    from .recall_service import RecallService
except ImportError:  # 被 Hermes 以非包方式加载时
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    from recall_service import RecallService

def _settings():
    """完整文件为权威；仅入口确实不存在才使用三个显式环境目标。"""
    path = Path(__file__).resolve().parent / 'settings.json'
    try:
        path.lstat()
    except FileNotFoundError:
        config = {
            key: os.environ.get(env)
            for key, env in (
                ('runtime_path', 'LIFE_ENGINE_RUNTIME'),
                ('root', 'LIFE_ENGINE_RECALL_ROOT'),
                ('profile_home', 'HERMES_PROFILE_DIR'))}
        if any(value is None for value in config.values()):
            return {}, 'CONFIG_MISSING_TARGET'
    except Exception:
        return {}, 'CONFIG_READ_FAILED'
    else:
        try:
            raw = path.read_text(encoding='utf-8')
        except UnicodeError:
            return {}, 'CONFIG_INVALID'
        except Exception:
            return {}, 'CONFIG_READ_FAILED'
        try:
            config = json.loads(raw)
        except ValueError:
            return {}, 'CONFIG_INVALID'
    if type(config) is not dict:
        return {}, 'CONFIG_INVALID'
    paths = ('runtime_path', 'root', 'profile_home')
    if any(key not in config for key in paths):
        return {}, 'CONFIG_MISSING_TARGET'
    for key in paths:
        value = config[key]
        if type(value) is not str or not value or value != value.strip() or '\0' in value:
            return {}, 'CONFIG_INVALID'
        try:
            value.encode('utf-8')
        except UnicodeError:
            return {}, 'CONFIG_INVALID'
    character = config.get('character_name', '')
    auto_record = config.get('auto_record', True)
    if type(character) is not str or type(auto_record) is not bool:
        return {}, 'CONFIG_INVALID'
    return {**{key: config[key] for key in paths},
            'character_name': character, 'auto_record': auto_record}, ''


class LifeEngineMemoryProvider(MemoryProvider):
    """把 Life Engine 的回忆录接进 Hermes 的每轮上下文。"""

    def __init__(self, service=None):
        self._injected = service is not None
        config, reason = {}, ''
        if not self._injected:
            try:
                config, reason = _settings()
            except Exception:
                reason = 'CONFIG_READ_FAILED'
        self._config = MappingProxyType(config)
        self._reason = reason
        self._configured = self._injected or not reason
        self._service = service
        self._session_id = ''

    # --- 必需接口 ---------------------------------------------------------

    @property
    def name(self) -> str:
        return 'life_engine'

    def is_available(self) -> bool:
        return self._available_service() is not None

    def initialize(self, session_id: str, **kwargs) -> None:
        try:
            self._session_id = session_id or ''
            self._available_service()
        except Exception:
            if self._configured:
                self._reason = 'SERVICE_UNAVAILABLE'

    def get_tool_schemas(self):
        return []

    # --- 召回 -------------------------------------------------------------

    def prefetch(self, query: str, *, session_id: str = "") -> str:
        try:
            service = self._available_service()
            if service is None:
                return ''
            rendered = service.render(service.recall(query))
            if isinstance(rendered, str):
                return rendered
            self._reason = 'SERVICE_UNAVAILABLE'
            return ''
        except Exception:  # noqa: BLE001
            self._reason = 'SERVICE_UNAVAILABLE'
            return ''

    def recall_status(self):
        return None

    def system_prompt_block(self) -> str:
        return ''

    def identity_signature(self):
        if self._injected or not self._configured:
            return {}
        return {'life_engine_root': self._config.get('root', '')}

    def unavailable_reason(self) -> str:
        """只报告包装层固定码，不读取服务的自由文本诊断。"""
        return self._reason

    # --- 记录 -------------------------------------------------------------

    def sync_turn(self, user_content: str, assistant_content: str, *,
                  session_id: str = '', messages=None, turn_author=None) -> None:
        if not self._config.get('auto_record', True):
            return
        try:
            service = self._available_service()
            if service is None:
                return
            service.remember_turn('user', user_content)
            service.remember_turn('assistant', assistant_content)
        except Exception:  # noqa: BLE001
            self._reason = 'SERVICE_UNAVAILABLE'
            return

    def on_session_end(self, messages) -> None:
        if not self._config.get('auto_record', True):
            return
        try:
            service = self._available_service()
            if service is not None:
                service.flush_recall()
        except Exception:  # noqa: BLE001
            self._reason = 'SERVICE_UNAVAILABLE'
            return

    def on_session_switch(self, new_session_id: str, *, parent_session_id: str = '',
                          reset: bool = False, rewound: bool = False, **kwargs) -> None:
        try:
            if reset and self._config.get('auto_record', True):
                service = self._available_service()
                if service is None:
                    return
                service.flush_recall()
            self._session_id = new_session_id or ''
        except Exception:  # noqa: BLE001
            self._reason = 'SERVICE_UNAVAILABLE'
            return

    # --- 内部 -------------------------------------------------------------

    def _available_service(self):
        """每次回调只探测一次；后续回调仍使用同一份目标快照。"""
        if not self._configured:
            return None
        try:
            service = self._recall_service()
            if service.available() is True:
                if self._reason == 'SERVICE_UNAVAILABLE':
                    self._reason = ''
                return service
        except Exception:
            pass
        self._reason = 'SERVICE_UNAVAILABLE'
        return None

    def _recall_service(self):
        if self._service is None:
            self._service = RecallService(
                self._config['runtime_path'],
                self._config['root'],
                self._config['profile_home'],
                self._config.get('character_name', ''),
                auto_record=self._config.get('auto_record', True))
        return self._service


def register(ctx) -> None:
    provider = None
    try:
        provider = LifeEngineMemoryProvider()
        ctx.register_memory_provider(provider)
    except Exception:
        if provider is not None and provider._reason in ('', 'SERVICE_UNAVAILABLE'):
            provider._reason = 'PROVIDER_REGISTRATION_FAILED'
