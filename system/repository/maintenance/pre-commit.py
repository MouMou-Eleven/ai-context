"""Validate the exact Git index snapshot; never stage or modify user files."""
from pathlib import Path
import os
import subprocess
import sys
import tempfile
from context_common import ROOT, clean_git_environment, git


def behind_upstream(root):
    """Refuse commits from a clone that is behind GitHub: old clones carry old rules."""
    try:
        subprocess.run(['git', '-C', str(root), 'fetch', '--quiet'], timeout=20,
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    except (OSError, subprocess.SubprocessError):
        pass
    result = subprocess.run(['git', '-C', str(root), 'rev-list', '--count', 'HEAD..@{upstream}'],
                            capture_output=True, text=True)
    return int(result.stdout.strip()) if result.returncode == 0 and result.stdout.strip().isdigit() else 0


# 单测守的不只是维护代码：test_evolution / test_entry_docs / test_methods 直接读内容文件（日志、观察、
# 写入规范、更正表、视频共用表、路由用例、方法注册表），这些一改就必须跑全量单测。其余内容提交只跑
# validate-context。设 AI_CONTEXT_FULL_TESTS=1 可强制，改了上面这些文件时也可以自己设。
RULE_PREFIXES = ('system/repository/maintenance/', 'work/domains/design/video/common/')
RULE_FILES = {
    'AGENTS.md',
    'system/repository/usage-log.md',
    'system/repository/usage-log-archive.md',
    'system/repository/observations.md',
    'system/repository/observations-archive.md',
    'system/repository/ingestion-workflow.md',
    'system/expression/corrections.md',
    'system/repository/navigation/route-cases.json',
    'system/repository/navigation/methods.json',
    # test_selection 核对的项目、领域关系入口和分段正文。视频共用方法已由 RULE_PREFIXES 覆盖。
    'system/repository/navigation/projects.json',
    'work/domains/design/video/README.md',
    'work/domains/design/common/design-principles/README.md',
    'work/domains/design/common/design-principles/aesthetic-vocabulary.md',
    'work/domains/design/graphic/ppt/ai-assisted-design/README.md',
    'work/domains/design/graphic/README.md',
    'work/domains/design/README.md',
    'work/domains/design/video/promo/competition/README.md',
    'work/domains/training/README.md',
    'work/domains/development/experience/README.md',
    'work/domains/self-media/recorded-courses/README.md',
    'work/domains/self-media/recorded-courses/production-workflow.md',
    'work/domains/training/standards/courseware-style.md',
}


def needs_tests(root=ROOT):
    if os.environ.get('AI_CONTEXT_FULL_TESTS', '').strip() not in ('', '0'):
        return True
    try:
        staged = git(root, 'diff', '--cached', '--name-only', '--no-renames', inherit_repository_env=True)
    except (OSError, subprocess.CalledProcessError):
        return True  # 宁可多跑一次，不能静默跳过
    if isinstance(staged, bytes):
        staged = staged.decode('utf-8', errors='replace')
    names = [name.strip() for name in staged.splitlines() if name.strip()]
    return any(name in RULE_FILES or name.startswith(RULE_PREFIXES) for name in names)


def check_staged(root=ROOT):
    root = Path(root).resolve()
    behind = behind_upstream(root)
    if behind:
        print(f'本地仓库落后 GitHub {behind} 个提交。先 git pull，再按最新规则重新确认写入位置后提交。', file=sys.stderr)
        return 1
    if git(root, 'ls-files', '--unmerged', inherit_repository_env=True):
        print('Unmerged index entries prevent validation.', file=sys.stderr)
        return 1
    with tempfile.TemporaryDirectory(prefix='ai-context-index-') as folder:
        snapshot = Path(folder)
        git(root, 'checkout-index', '--all', '--force', '--prefix=' + snapshot.as_posix().rstrip('/') + '/', inherit_repository_env=True)
        validator = snapshot / 'system/repository/maintenance/validate-context.py'
        if not validator.is_file():
            print('Stage the portable validator before using this hook.', file=sys.stderr)
            return 1
        env = dict(clean_git_environment(), PYTHONDONTWRITEBYTECODE='1', PYTHONUTF8='1')
        # All validation inputs and executable checks come from the exported index.
        result = subprocess.run([sys.executable, '-B', str(validator), '--root', str(snapshot)], cwd=snapshot, env=env)
        if result.returncode:
            print('Staged snapshot failed. Regenerate outputs, review, and explicitly stage matching inputs and outputs.', file=sys.stderr)
            return result.returncode
        if not needs_tests(root):
            print('单元测试跳过：本次提交没动维护代码、AGENTS.md 或路由用例。要用 AI_CONTEXT_FULL_TESTS=1 强制。')
            return 0
        return subprocess.run([sys.executable, '-B', '-m', 'unittest', 'discover', '-s', str(snapshot / 'system/repository/maintenance/tests'), '-v'], cwd=snapshot, env=env).returncode


if __name__ == '__main__':
    raise SystemExit(check_staged())
