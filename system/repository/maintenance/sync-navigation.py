"""Generate short entry points and related-asset links from the single registries."""
import argparse
import json
import os
from pathlib import Path
import re
from context_common import ROOT, NAVIGATION, read_json, write_text


def link(owner, target):
    return Path(os.path.relpath(target, Path(owner).parent)).as_posix()


def block(original, name, body):
    start, end = f'<!-- generated-{name}:start -->', f'<!-- generated-{name}:end -->'
    replacement = start + '\n' + body.rstrip() + '\n' + end
    if (start in original) != (end in original):
        raise ValueError(f'Incomplete generated-{name} markers')
    if start in original:
        return re.sub(re.escape(start) + r'.*?' + re.escape(end), lambda match: replacement, original, flags=re.S)
    return original.rstrip() + '\n\n' + replacement + '\n'


def asset_table(owner, items, heading):
    rows = [heading, '', '| 类型 | 项目或案例 | 适用领域 |', '|---|---|---|']
    for item in items:
        rows.append(f"| {item.get('kind', '项目')} | [{item['name']}]({link(owner, item['entry'])}) | {item['domain']} |")
    return '\n'.join(rows).lstrip() + '\n'


def outputs(root=ROOT):
    root = Path(root).resolve()
    methods = json.loads(read_json(root / NAVIGATION / 'methods.json'))['methods']
    registry = json.loads(read_json(root / NAVIGATION / 'projects.json'))
    projects = registry['projects']
    cases, archived = registry.get('cases', []), registry.get('archivedProjects', [])
    result = {
        'llms.txt': '''# 杨建委 AI Context 仓库

<!-- generated-from: system/repository/navigation/sync-navigation.py; do not edit -->

任何 AI（GPT、Claude、GLM、Gemini 等）读取或写入本仓库，都先完整读根目录 [AGENTS.md](./AGENTS.md)，并严格照它执行。AGENTS.md 里有：任务 → 必读文件对照表、组合任务怎么处理、规则冲突怎么取舍、红线，以及写入仓库的规则。

可直接照表查找。遇到交叉或易混任务，按入口的只读核对办法检查拟选文件。只看文件名或目录不算读过，要读文件正文。
'''
    }
    def update(name, marker, body):
        original = result.get(name)
        if original is None:
            original = (root / name).read_text(encoding='utf-8-sig')
        result[name] = block(original, marker, body)

    update('work/projects/README.md', 'projects', asset_table('work/projects/README.md', projects, '## 当前项目与活动入口'))
    if cases and (root / 'work/projects/cases/README.md').is_file():
        update('work/projects/cases/README.md', 'cases', asset_table('work/projects/cases/README.md', cases, '## 已收录案例'))
    update('work/projects/archive/README.md', 'archived-projects', asset_table('work/projects/archive/README.md', archived, '## 已归档入口'))
    related = {}
    for item in projects + cases:
        for owner in item.get('domainEntries', []):
            related.setdefault(owner, []).append(item)
    # Remove stale rows when an asset loses a domain relationship.
    for path in (root / 'work/domains').rglob('README.md'):
        if '<!-- generated-related-assets:start -->' in path.read_text(encoding='utf-8-sig'):
            related.setdefault(path.relative_to(root).as_posix(), [])
    for owner, items in related.items():
        body = asset_table(owner, items, '## 相关项目与案例') if items else '## 相关项目与案例\n\n暂无已登记关联；不能据此断言没有未登记材料。'
        update(owner, 'related-assets', body)
    # Only short purpose/boundary cards are repeated; the method body stays in one file.
    method_owners = {}
    for method in methods:
        if method.get('status') == 'active':
            for owner in method.get('entryPoints', []):
                method_owners.setdefault(owner, []).append(method)
    for path in root.rglob('README.md'):
        if '.git' not in path.parts and '<!-- generated-methods:start -->' in path.read_text(encoding='utf-8-sig'):
            method_owners.setdefault(path.relative_to(root).as_posix(), [])
    for owner, methods in method_owners.items():
        rows = ['## 按实际需要选择方法', '',
                '由methods.json生成。先判断本次成品和读者，再按下表实际需要读取方法正文；无需点名作者。多种方法可分工，但同一段不拼接相互冲突的结构。没有适用需求时跳过，不能因看到本表就全部加载。', '',
                '| 需要解决什么 | 方法正文 | 不适用／保留边界 | 成品怎样检查 |', '|---|---|---|---|']
        rows.extend(f"| {m['useWhen']} | [{m['label']}]({link(owner, m['path'])}) | {m['notFor']} | {m['acceptance']} |" for m in methods)
        if not methods:
            rows.append('| 当前无已登记适用方法 | 按实际领域正文判断 | 不根据旧表自动激活 | 核对来源与当前任务 |')
        update(owner, 'methods', '\n'.join(rows))
    return result


def sync(check=False, root=ROOT):
    mismatches = []
    for name, content in outputs(root).items():
        target = root / name
        actual = target.read_text(encoding='utf-8-sig') if target.exists() else ''
        if actual != content:
            mismatches.append(name)
            if not check:
                write_text(target, content)
    return mismatches


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    parser.add_argument('--root', type=Path, default=ROOT)
    args = parser.parse_args()
    changed = sync(args.check, args.root.resolve())
    print(('Stale: ' if args.check else 'Updated: ') + ', '.join(changed) if changed else 'Navigation is synchronized.')
    raise SystemExit(1 if args.check and changed else 0)
