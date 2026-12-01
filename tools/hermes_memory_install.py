"""把一个 Hermes Profile 接上 Life Engine 记忆 provider（标准流程第 5 步）。

确定性、可重复、可回滚：

1. 把 provider 源码冻结到 ``<root>/provider/<hash8>/``（不指向开发目录）
2. 复制进 ``<profile>/plugins/life_engine/``，写 settings.json
3. 备份并在 config.yaml 追加 ``memory: provider: life_engine``（已有则不动）
4. 就地验证 provider 可用并打印已登记角色

失败时抛出明确错误，绝不半途改配置而不留备份。
"""
import argparse
import hashlib
import json
import shutil
import stat
import sys
import tempfile
from datetime import datetime
from pathlib import Path

FILES = ('__init__.py', 'recall_service.py', 'plugin.yaml')


def source_dir():
    return Path(__file__).resolve().parent.parent / 'integrations' / 'hermes_memory'


# 默认用同一份 package 里的 runtime；冻结包因此自包含，不依赖开发目录。
DEFAULT_RUNTIME = str(source_dir().parent.parent / 'runtime')
DEFAULT_ROOT = '~/.life-engine-hermes'


def digest(directory):
    h = hashlib.sha256()
    for name in FILES:
        h.update(name.encode('ascii'))
        h.update((directory / name).read_bytes())
    return h.hexdigest()


class ProviderCacheError(Exception):
    """缓存不能证明完整时，调用方只输出固定失败码。"""


def _cache_entry(path, *, directory=False):
    """lstat拒绝静态链接及Windows reparse，不认证整个祖先路径。"""
    entry = path.lstat()
    if (stat.S_ISLNK(entry.st_mode)
            or getattr(entry, 'st_file_attributes', 0) & getattr(stat, 'FILE_ATTRIBUTE_REPARSE_POINT', 0x400)
            or not (stat.S_ISDIR(entry.st_mode) if directory else stat.S_ISREG(entry.st_mode))):
        raise ProviderCacheError()
    return entry


def _verify_cache(path, expected):
    _cache_entry(path, directory=True)
    for name in FILES:
        _cache_entry(path / name)
    if digest(path) != expected:
        raise ProviderCacheError()


def _cleanup_stage(stage, identity):
    """只清理身份未变的独占stage；不递归，不触碰target或未知文件。"""
    try:
        entry = _cache_entry(stage, directory=True)
        if not identity or not identity[1] or (entry.st_dev, entry.st_ino) != identity:
            return
        known = []
        for name in FILES:
            path = stage / name
            try:
                _cache_entry(path)
            except FileNotFoundError:
                continue
            known.append(path)
        for path in known:
            path.unlink()
        stage.rmdir()
    except Exception:
        # 清理不能掩盖主失败；不改用递归删除或转删其他目录。
        return


def freeze(src, root):
    """完整核验才复用；认领目录和xb写入均不覆盖竞争者。"""
    stage, identity = None, None
    try:
        expected = digest(src)
        version = expected[:8]
        branch = root / 'provider'
        try:
            branch.lstat()
        except FileNotFoundError:
            branch.mkdir(parents=True, exist_ok=False)
        _cache_entry(branch, directory=True)
        target = branch / version
        try:
            target.lstat()
        except FileNotFoundError:
            pass
        else:
            _verify_cache(target, expected)
            return target, version
        stage = Path(tempfile.mkdtemp(prefix='.stage-', dir=branch))
        entry = _cache_entry(stage, directory=True)
        identity = (entry.st_dev, entry.st_ino)
        for name in FILES:
            shutil.copy2(src / name, stage / name)
        _verify_cache(stage, expected)
        _cache_entry(branch, directory=True)
        target.mkdir(exist_ok=False)
        for name in FILES:
            with (stage / name).open('rb') as source, (target / name).open('xb') as destination:
                shutil.copyfileobj(source, destination)
        _verify_cache(target, expected)
        return target, version
    except Exception:
        raise ProviderCacheError() from None
    finally:
        if stage is not None:
            _cleanup_stage(stage, identity)


def has_memory_block(text):
    return any(line.startswith('memory:') for line in text.splitlines())


class InstallArgumentParser(argparse.ArgumentParser):
    def error(self, message):
        # message可含用户输入；解析失败只允许main输出固定码。
        raise ValueError('ARGUMENT_INVALID')


def main():
    parser = InstallArgumentParser(description='给一个 Hermes Profile 接入 Life Engine 记忆 provider',
                                   allow_abbrev=False)
    parser.add_argument('--profile-home', required=True,
                        help='目标 Profile 目录，例如 ~/.hermes/profiles/suyao')
    parser.add_argument('--character-name', required=True, help='该 Profile 的角色显示名')
    parser.add_argument('--runtime', default=DEFAULT_RUNTIME, help='Life Engine runtime 目录')
    parser.add_argument('--root', default=DEFAULT_ROOT, help='回忆数据根（所有角色共用）')
    parser.add_argument('--dry-run', action='store_true', help='只检查不修改')
    parser.add_argument('--skip-verify', action='store_true', help='跳过就地可用性验证')
    try:
        args = parser.parse_args()
        if any(type(value) is not str or not value.strip()
               for value in (args.root, args.runtime, args.profile_home)):
            return fail('ARGUMENT_INVALID')
    except Exception:
        return fail('ARGUMENT_INVALID')

    profile = Path(args.profile_home).expanduser()
    config = profile / 'config.yaml'
    if not profile.is_dir():
        return fail(f'PROFILE_NOT_FOUND: {profile}')
    if not config.is_file():
        return fail(f'PROFILE_CONFIG_MISSING: {config}')
    if not Path(args.runtime).is_dir():
        return fail(f'RUNTIME_NOT_FOUND: {args.runtime}')

    root = Path(args.root).expanduser()
    src = source_dir()
    if not (src / 'recall_service.py').is_file():
        return fail(f'PROVIDER_SOURCE_MISSING: {src}')

    text = config.read_text(encoding='utf-8')
    already = has_memory_block(text)
    destination = profile / 'plugins' / 'life_engine'

    try:
        source_hash = digest(src)
    except Exception:
        return fail('PROVIDER_CACHE_INVALID')
    plan = {
        'profile': str(profile),
        'character': args.character_name,
        'provider_source_sha256': source_hash[:16],
        'freeze_to': str(root / 'provider' / source_hash[:8]),
        'install_to': str(destination),
        'config_already_has_memory': already,
        'dry_run': bool(args.dry_run),
    }
    if args.dry_run:
        print(json.dumps(plan, ensure_ascii=False, indent=2))
        return 0

    try:
        frozen, version = freeze(src, root)
        # plan与freeze各自取摘要；Profile写入前仍须绑定本次计划的完整内容。
        _verify_cache(frozen, source_hash)
    except Exception:
        return fail('PROVIDER_CACHE_INVALID')
    destination.mkdir(parents=True, exist_ok=True)
    for name in FILES:
        shutil.copy2(frozen / name, destination / name)
    (destination / 'settings.json').write_text(json.dumps({
        'runtime_path': args.runtime,
        'root': str(root),
        'profile_home': str(profile),
        'character_name': args.character_name,
        'auto_record': True,
    }, ensure_ascii=False, indent=2), encoding='utf-8')
    (destination / 'installed.json').write_text(json.dumps({
        'provider_version': version,
        'provider_sha256': digest(frozen),
        'character_name': args.character_name,
        'installed_at': datetime.now().astimezone().isoformat(timespec='seconds'),
    }, ensure_ascii=False, indent=2), encoding='utf-8')

    if already:
        plan['config_backup'] = None
        plan['config_note'] = 'memory 段已存在，未改动'
    else:
        backup = config.with_name(config.name + '.bak-life-engine-' +
                                  datetime.now().strftime('%Y%m%d_%H%M%S'))
        shutil.copy2(config, backup)
        config.write_text(text.rstrip('\n') + '\n\nmemory:\n  provider: life_engine\n',
                          encoding='utf-8')
        plan['config_backup'] = str(backup)

    if not args.skip_verify:
        plan['verify'] = verify(args.runtime, root, profile, args.character_name)
    print(json.dumps(plan, ensure_ascii=False, indent=2))
    return 0 if plan.get('verify', {}).get('available', True) else 2


def verify(runtime, root, profile, character):
    sys.path.insert(0, str(runtime))
    sys.path.insert(0, str(profile / 'plugins' / 'life_engine'))
    try:
        from recall_service import RecallService
        service = RecallService(runtime, root, profile, character)
        if not service.available():
            return {'available': False, 'reason': service.unavailable_reason()}
        return {'available': True, 'characters': list(service.characters())}
    except Exception as exc:  # noqa: BLE001
        return {'available': False, 'reason': f'{type(exc).__name__}: {exc}'[:200]}


def fail(message):
    print(json.dumps({'status': 'FAILED', 'error': message}, ensure_ascii=False))
    return 1


if __name__ == '__main__':
    raise SystemExit(main())
