"""Validate system/repository facts, navigation, indexes and generated artifacts without writes."""
import argparse
from collections import defaultdict
from datetime import date
from functools import cache
import hashlib
import json
import os
from pathlib import Path
import re
from context_common import ROOT, load_module, markdown_targets, read_json, repo_files, resolve_target, skill_metadata_paths, snapshot_roots, within


def check_links(root, files):
    errors = []
    for name in files:
        if Path(name).suffix.lower() not in {'.md', '.txt'}:
            continue
        path = root / name
        for target in markdown_targets(path.read_text(encoding='utf-8-sig')):
            resolved = resolve_target(root, path, target)
            if resolved is None:
                continue
            if not resolved.is_relative_to(root):
                errors.append(f'Link escapes system/repository: {name}: {target}')
            elif not resolved.exists():
                errors.append(f'Broken link: {name}: {target}')
    return errors


def check_indexes(root, files):
    errors = []
    vendor = snapshot_roots(root)
    readmes = {name: (root / name).read_text(encoding='utf-8-sig') for name in files if Path(name).name == 'README.md'}
    policy_path = root / 'system/repository/maintenance/validation-policy.json'
    owners = json.loads(read_json(policy_path)).get('indexOwners', {}) if policy_path.exists() else {}
    for name in files:
        if any(within(name, prefix) for prefix in vendor):
            continue
        path = Path(name)
        if path.name == 'README.md':
            parent = path.parent.parent
        else:
            parent = path.parent
        owner = owners.get(name)
        if owner and owner not in readmes:
            errors.append(f'Configured index owner is missing: {name}: {owner}')
            continue
        while True:
            if owner:
                break
            candidate = (parent / 'README.md').as_posix()
            if candidate in readmes and candidate != name:
                owner = candidate
                break
            if parent == Path('.'):
                break
            parent = parent.parent
        if owner is None:
            if name != 'README.md':
                errors.append(f'No owning README: {name}')
            continue
        text = readmes[owner]
        owner_dir = Path(owner).parent
        relative = Path(os.path.relpath(path, owner_dir)).as_posix()
        # Existing trees/backtick indexes are valid indexes, but exact file names are required.
        indexed = any(resolve_target(root, root / owner, target) == (root / name).resolve()
                      for target in markdown_targets(text))
        if not indexed:
            for token in re.findall(r'`([^`\n]+)`', text):
                normalized = token.strip('./').replace('\\', '/')
                if normalized == relative or normalized == name:
                    indexed = True
                    break
                if path.name == 'README.md' and normalized.rstrip('/') == relative.removesuffix('/README.md'):
                    indexed = True
                    break
        if not indexed:
            if path.name == 'README.md':
                branch = relative.removesuffix('/README.md')
                indexed = bool(re.search(r'(?m)(?:├── |└── )' + re.escape(branch) + r'/(?:\s|$)', text))
            else:
                indexed = bool(re.search(r'(?m)(?:├── |└── )' + re.escape(relative) + r'(?:\s|$)', text))
        if not indexed:
            errors.append(f'Unindexed file: {name} (owner: {owner})')
    return errors


def check_skills(root):
    errors = []
    base = root / 'work/domains/other/skills'
    folders = {p.parent for p in skill_metadata_paths(root)}
    if base.exists():
        folders.update(p for p in base.iterdir() if p.is_dir())
    for folder in sorted(folders):
        if not folder.is_dir():
            continue
        label = folder.relative_to(root).as_posix()
        if not (folder / 'README.md').is_file():
            errors.append(f'Skill wrapper missing README: {label}')
        path = folder / 'upstream.json'
        try:
            data = json.loads(read_json(path))
        except (OSError, ValueError):
            errors.append(f'Skill metadata missing or invalid: {label}/upstream.json')
            continue
        local_install = data.get('storageMode') == 'local-install'
        required = ['id', 'storageMode', 'origin', 'documentationReviewedAt'] + ([] if local_install else ['sourcePath'])
        for field in required:
            if not isinstance(data.get(field), str) or not data[field].strip():
                errors.append(f'Skill metadata requires {field}: {label}')
        if data.get('schemaVersion') != 1 or data.get('id') != folder.name:
            errors.append(f'Skill schemaVersion/id mismatch: {label}')
        for field in ['syncedAt', 'documentationReviewedAt']:
            try:
                date.fromisoformat(data.get(field, ''))
            except (ValueError, TypeError):
                errors.append(f'Skill requires ISO date {field}: {label}')
        if data.get('origin') not in {'internal', 'third-party'}:
            errors.append(f'Skill origin must be internal or third-party: {label}')
        if data.get('storageMode') not in {'skill-snapshot', 'full-repository-snapshot', 'local-install'}:
            errors.append(f'Unknown Skill storageMode: {label}')
        for field in ['capabilities', 'useWhen', 'notFor', 'runtimeRequirements']:
            if not isinstance(data.get(field), list) or not data[field] or not all(isinstance(x, str) and x.strip() for x in data[field]):
                errors.append(f'Skill metadata requires nonempty {field}: {label}')
        # local-install: the repository keeps only the capability card; the entity is installed per machine from the pinned commit.
        if local_install:
            if data.get('origin') != 'third-party' or data.get('sourcePath'):
                errors.append(f'local-install Skill must be third-party without sourcePath: {label}')
            if not isinstance(data.get('installPaths'), list) or not data['installPaths']:
                errors.append(f'local-install Skill needs installPaths: {label}')
        source = (folder / data.get('sourcePath', '')).resolve()
        if local_install:
            pass
        elif not source.is_relative_to(folder.resolve()) or not source.is_dir():
            errors.append(f'Skill sourcePath is missing or outside wrapper: {label}')
        elif data.get('storageMode') == 'skill-snapshot' and not (source / 'SKILL.md').is_file():
            errors.append(f'Skill source entry is missing: {label}/{data.get("sourcePath")}/SKILL.md')
        elif data.get('storageMode') == 'full-repository-snapshot' and not any(source.rglob('SKILL.md')):
            errors.append(f'Full Skill snapshot contains no SKILL.md entry: {label}')
        if data.get('origin') == 'internal':
            if data.get('authorship') != 'self-developed' or not data.get('maintainer'):
                errors.append(f'Internal Skill needs self-developed authorship and maintainer: {label}')
            revision = data.get('workflowRevision')
            if not isinstance(revision, int) or isinstance(revision, bool) or revision <= 0:
                errors.append(f'Internal Skill needs a positive workflowRevision: {label}')
        if data.get('origin') == 'third-party':
            if not re.match(r'^https://[^\s]+$', str(data.get('upstreamRepository', ''))):
                errors.append(f'Third-party Skill needs upstream URL: {label}')
            for field in ['license', 'defaultBranch', 'commit']:
                if not data.get(field):
                    errors.append(f'Third-party Skill needs {field}: {label}')
            if not re.fullmatch(r'[0-9a-fA-F]{40}', str(data.get('commit', ''))):
                errors.append(f'Third-party Skill commit must identify exact snapshot: {label}')
        for runtime_path in ([] if local_install else data.get('requiredRuntimePaths', [])):
            runtime = (source / runtime_path).resolve()
            if not runtime.is_relative_to(source) or not runtime.exists():
                errors.append(f'Skill runtime path is missing: {label}/{runtime_path}')
    return errors


def check_registries(root):
    """methods.json registers each mature method's single body and where its short card is generated;
    projects.json registers projects and cases. Neither decides what a task reads: AGENTS.md does."""
    errors = []
    nav = root / 'system/repository/navigation'
    for filename, key in [('methods.json', 'methods'), ('projects.json', 'projects')]:
        path = nav / filename
        try:
            data = json.loads(read_json(path))
        except (OSError, ValueError) as exc:
            errors.append(f'Invalid navigation registry {filename}: {exc}')
            continue
        if data.get('schemaVersion') != 1 or not isinstance(data.get(key), list):
            errors.append(f'Invalid registry schema: {filename}')
            continue
        items = data[key] + data.get('cases', []) + data.get('archivedProjects', [])
        if any(not isinstance(item, dict) for item in items):
            errors.append(f'Each registry item must be an object: {filename}')
            items = [item for item in items if isinstance(item, dict)]
        ids = [item.get('id') for item in items]
        if not all(isinstance(i, str) and i.strip() for i in ids) or len(set(ids)) != len(ids):
            errors.append(f'Duplicate or missing registry id: {filename}')
        paths = []
        if key == 'methods':
            for method in items:
                label = method.get('id')
                for field in ['label', 'path', 'useWhen', 'notFor', 'acceptance', 'evidence', 'confirmedAt']:
                    if not isinstance(method.get(field), str) or not method[field].strip():
                        errors.append(f'Method needs {field}: {label}')
                if method.get('status') not in ('active', 'candidate', 'retired'):
                    errors.append(f'Method needs valid status: {label}')
                try:
                    date.fromisoformat(method.get('confirmedAt', ''))
                except (ValueError, TypeError):
                    errors.append(f'Method needs ISO confirmedAt: {label}')
                entry_points = method.get('entryPoints')
                if not isinstance(entry_points, list) or not entry_points or any(
                        not isinstance(x, str) or not x.endswith('/README.md') for x in entry_points):
                    errors.append(f'Method entryPoints must be a nonempty list of README files: {label}')
                    entry_points = []
                paths.extend(entry_points)
                paths.extend(v for v in [method.get('path', ''), method.get('evidence', '')] if isinstance(v, str))
        else:
            for item in items:
                paths.append(item.get('entry', ''))
                paths.extend(item.get('domainEntries', []))
                for entry in item.get('domainEntries', []):
                    if not entry.startswith('work/domains/') or not entry.endswith('/README.md'):
                        errors.append(f'Invalid domain relationship: {item.get("id")}: {entry}')
        for value in paths:
            target = (root / value).resolve() if isinstance(value, str) and value else None
            if target is None or not target.is_relative_to(root) or not target.is_file():
                errors.append(f'Registry path missing or outside repository: {filename}: {value}')
        if key == 'projects':
            expected = {item['entry'] for item in items}
            actual = set()
            base = root / 'work/projects'
            for folder in base.iterdir() if base.exists() else []:
                if folder.is_dir() and folder.name not in {'cases', 'archive'}:
                    actual.add((folder / 'README.md').relative_to(root).as_posix())
            actual.update(path.relative_to(root).as_posix() for path in (base / 'cases').glob('*.md') if path.name != 'README.md')
            actual.update(path.relative_to(root).as_posix() for path in (base / 'archive').glob('*/README.md'))
            errors.extend(f'Project or case missing registry entry: {entry}' for entry in sorted(actual - expected))
    return errors


def check_policy(root, files):
    errors = []
    policy = json.loads(read_json(root / 'system/repository/maintenance/validation-policy.json'))
    for name in policy['requiredFiles']:
        if not (root / name).is_file():
            errors.append(f'Missing required file: {name}')
    for name in policy['managedDirectories']:
        if not (root / name / 'README.md').is_file():
            errors.append(f'Managed directory missing README: {name}')
    for name in policy['deprecatedPaths']:
        if any(within(item, name) for item in files):
            errors.append(f'Deprecated path still contains files: {name}')
    for name in ['README.md', 'system/repository/navigation/STRUCTURE.md']:
        text = (root / name).read_text(encoding='utf-8-sig') if (root / name).exists() else ''
        for directory in ['personal', 'brain', 'work', 'system']:
            if directory + '/' not in text:
                errors.append(f'{name} omits top-level directory {directory}/')
    for name in ['AGENTS.md']:
        text = (root / name).read_text(encoding='utf-8-sig') if (root / name).exists() else ''
        if 'system/expression/README.md' not in text:
            errors.append(f'{name} omits Chinese expression short entry')
    for name in ['llms.txt', 'CLAUDE.md']:
        text = (root / name).read_text(encoding='utf-8-sig') if (root / name).exists() else ''
        if 'AGENTS.md' not in text:
            errors.append(f'{name} must point every AI to AGENTS.md')
    agents = (root / 'AGENTS.md').read_text(encoding='utf-8-sig') if (root / 'AGENTS.md').exists() else ''
    if 'publish-policy: direct-main-no-pr' not in agents:
        errors.append('AGENTS.md omits confirmed publishing policy')
    for name, required in policy.get('requiredLinks', {}).items():
        text = (root / name).read_text(encoding='utf-8-sig') if (root / name).exists() else ''
        targets = {resolve_target(root, root / name, target) for target in markdown_targets(text)}
        for target in required:
            if (root / target).resolve() not in targets:
                errors.append(f'Required discovery link missing: {name}: {target}')
    actual_roots = {name.split('/')[0] for name in files if '/' in name and not name.startswith('.')}
    if actual_roots != {'personal', 'brain', 'work', 'system'}:
        errors.append('Knowledge roots must be personal, brain, work, system: ' + ', '.join(sorted(actual_roots)))
    return errors


def check_sensitive_and_duplicates(root, files):
    errors, warnings = [], []
    hashes = defaultdict(list)
    pattern = re.compile(r'''(?im)^\s*(api[_-]?key|token|password|cookie)\s*[:=]\s*["']?[A-Za-z0-9_\-]{16,}''')
    for name in files:
        path = root / name
        data = path.read_bytes()
        if path.suffix.lower() in {'.md', '.txt', '.ps1', '.ts', '.py', '.json', '.yaml', '.yml'}:
            if pattern.search(data.decode('utf-8', errors='replace')):
                errors.append(f'Possible secret: {name}')
        if data and path.name != 'README.md':
            hashes[hashlib.sha256(data).digest()].append(name)
    vendors = snapshot_roots(root)
    vendor_counts = defaultdict(int)
    for names in hashes.values():
        if len(names) > 1:
            same_vendor = next((prefix for prefix in vendors if all(within(name, prefix) for name in names)), None)
            if same_vendor:
                vendor_counts[same_vendor] += 1
            else:
                warnings.append('Exact duplicate content: ' + ', '.join(names))
    for prefix, count in vendor_counts.items():
        warnings.append(f'External snapshot contains {count} exact-duplicate groups: {prefix}; preserved upstream structure, not deduplicated.')
    return errors, warnings


def agents_task_rows(text):
    """Rows of the tables in AGENTS.md step 2: {first cell: (linked repo paths, pass-through READMEs)}.
    A README written as `[入口](x/README.md) →` is a pass-through: the row says “start here, then go on”,
    so reaching a file inside that folder counts as reaching it."""
    section = text.split('### 第 2 步')[1].split('### 第 3 步')[0] if '### 第 2 步' in text else ''
    rows = {}
    for line in section.splitlines():
        if not line.startswith('| ') or set(line) <= set('|-: '):
            continue
        cells = [cell.strip() for cell in line.strip().strip('|').split('|')]
        if cells[0] in ('任务', '这次要交出', '组合'):
            continue
        body = ' | '.join(cells[1:])
        links = set(re.findall(r'\]\(([^)#\s:]+)', body))
        through = {t for t in re.findall(r'\]\(([^)#\s:]+README\.md)[^)]*\)\s*→', body)}
        rows[cells[0]] = (links, through)
    return rows


CONDITION_WORDS = ('加读', '再读', '时，必读', '时必读')


def agents_conditional_links(text):
    """{row: links that row only asks for under a condition}. AGENTS cells read “A + B；要写提示词再读 C；
    含讲师介绍加读 D” and “[E](e.md)（有对应岗位时）”: C, D and E are not required for every task of the row.
    A part after “；” that names a condition (加读 / 再读 / 时，必读) is conditional, and so is a link directly
    followed by a bracket ending in 时."""
    section = text.split('### 第 2 步')[1].split('### 第 3 步')[0] if '### 第 2 步' in text else ''
    conditional = {}
    for line in section.splitlines():
        if not line.startswith('| ') or set(line) <= set('|-: '):
            continue
        cells = [cell.strip() for cell in line.strip().strip('|').split('|')]
        body = ' | '.join(cells[1:])
        found, plain = set(), set()
        for n, part in enumerate(body.split('；')):
            links = set(re.findall(r'\]\(([^)#\s:]+)', part))
            if n and any(word in part for word in CONDITION_WORDS):
                found |= links
            else:
                bracketed = set(re.findall(r'\]\(([^)#\s:]+)[^)]*\)（[^）]*时）', part))
                found |= bracketed
                plain |= set(re.findall(r'\]\(([^)#\s:]+)[^)]*\)(?!（[^）]*时）)', part))
        # A file the row also asks for without a condition stays required.
        conditional[cells[0]] = found - plain
    return conditional


ROUTE_CASES = 'system/repository/navigation/route-cases.json'
REACH_HOPS = 3
ROW_HOPS = 2  # a case tied to an AGENTS row: its extra files within 2 links of that row's own links


def markdown_links(root, rel):
    """Repository files a Markdown file links to (a linked folder counts as its README)."""
    path = root / rel
    if path.suffix != '.md' or not path.is_file():
        return set()
    found = set()
    for target in re.findall(r'\]\(([^)#\s]+)', path.read_text(encoding='utf-8-sig')):
        if ':' in target:
            continue
        resolved = Path(os.path.normpath(os.path.join(os.path.dirname(rel), target))).as_posix()
        if (root / resolved).is_dir():
            resolved = resolved.rstrip('/') + '/README.md'
        found.add(resolved)
    return found


def reachable_from_agents(root, hops=REACH_HOPS, *, links=None):
    """Files an AI can reach by following links from AGENTS.md in at most `hops` steps."""
    return closure(root, {'AGENTS.md'}, hops, links=links)


def case_agents_rows(case):
    """agentsRow may name one AGENTS row or a list of rows (one sentence can be several kinds of task).
    Returns a list of row names, or None when the field has the wrong shape."""
    row = case.get('agentsRow')
    if row is None:
        return []
    if isinstance(row, str) and row.strip():
        return [row]
    if isinstance(row, list) and row and all(isinstance(r, str) and r.strip() for r in row):
        return row
    return None


def closure(root, start, hops, *, links=None):
    """Files reachable from `start` by following Markdown links at most `hops` times (start included)."""
    links = markdown_links if links is None else links
    seen, frontier = set(start), list(start)
    for _ in range(hops):
        following = []
        for rel in frontier:
            for target in links(root, rel) - seen:
                seen.add(target)
                following.append(target)
        frontier = following
    return seen


def matches_under(path, fragment):
    """Match complete folder segments or a Markdown file named without its suffix."""
    part = fragment.strip('/')
    return bool(part) and ('/' + part + '/' in '/' + path or
                           (not fragment.endswith('/') and ('/' + path).endswith('/' + part + '.md')))


def check_route_cases(root):
    """AGENTS.md is the only routing. route-cases.json keeps Jianwei's ways of asking and what they must
    (not) lead to. Checked on every commit: every AGENTS task row has an example; every named file exists;
    every must-read file is reachable, so the entry chain cannot break silently: within ROW_HOPS links of the
    case's own AGENTS row, or within REACH_HOPS links of AGENTS.md when the case has no row. mustReadUnder /
    mustNotReadUnder both match whole folder segments or Markdown file stems.
    Reachability is a necessary condition, not proof a model follows it: that is sampled with route-eval.py."""
    agents, cases_path = root / 'AGENTS.md', root / ROUTE_CASES
    if not agents.is_file():
        return []
    if not cases_path.is_file():
        return [f'{ROUTE_CASES} is missing']
    try:
        data = json.loads(read_json(cases_path))
    except ValueError as exc:
        return [f'Invalid {ROUTE_CASES}: {exc}']
    cases = data.get('cases') if data.get('schemaVersion') == 1 else None
    if not isinstance(cases, list):
        return [f'Invalid registry schema: {ROUTE_CASES}']
    rows = agents_task_rows(agents.read_text(encoding='utf-8-sig'))
    # Reuse outgoing links only inside this one validation of one snapshot.
    # Each subsequent check starts from disk again, including after edits to a README.
    links_for_check = cache(markdown_links)
    reachable = reachable_from_agents(root, links=links_for_check)
    existing = set(repo_files(root))
    errors, covered, tasks = [], set(), set()
    for case in cases:
        task = case.get('task') if isinstance(case, dict) else None
        if not isinstance(task, str) or not task.strip():
            errors.append(f'{ROUTE_CASES}: every case needs a task sentence')
            continue
        if task in tasks:
            errors.append(f'{ROUTE_CASES}: duplicate task: {task[:30]}')
        tasks.add(task)
        case_rows = case_agents_rows(case)
        if case_rows is None:
            errors.append(f'{ROUTE_CASES}: agentsRow must be a row name or a list of row names: {task[:30]}')
            continue
        for row in case_rows:
            if row not in rows:
                errors.append(f'{ROUTE_CASES} 的示例对应的 AGENTS 任务表行已不存在（入口表改了名或删了，这里要跟着改）: {row[:40]}')
            covered.add(row)
        fields = {k: case.get(k, []) for k in ('mustRead', 'mustNotRead', 'mustReadUnder', 'mustNotReadUnder')}
        bad = [k for k, v in fields.items() if not isinstance(v, list) or not all(isinstance(x, str) and x.strip() for x in v)]
        if bad:
            errors.append(f'{ROUTE_CASES}: {"/".join(bad)} must be lists of non-empty strings: {task[:30]}')
            continue
        must, must_not = fields['mustRead'], fields['mustNotRead']
        if not case_rows and not any(fields.values()):
            errors.append(f'{ROUTE_CASES}: case needs agentsRow, mustRead, mustNotRead, mustReadUnder or mustNotReadUnder: {task[:30]}')
        if set(must) & set(must_not):
            errors.append(f'{ROUTE_CASES}: same file is both must and must-not: {task[:30]}')
        for field in ('mustReadUnder', 'mustNotReadUnder'):
            for fragment in fields[field]:
                if not any(matches_under(p, fragment) for p in existing):
                    errors.append(f'{ROUTE_CASES}: no file matches {field}: {fragment}')
        for rel in must + must_not:
            if rel not in existing:
                errors.append(f'{ROUTE_CASES}: file does not exist: {rel}')
        known = [row for row in case_rows if row in rows]
        if known:
            # A row case must reach its extra files from its own rows' links, not from anywhere in AGENTS.md.
            near = closure(root, set().union(*(rows[row][0] for row in known)), ROW_HOPS,
                           links=links_for_check)
            where, hops = f'入口表“{known[0][:12]}”这一行的链接', ROW_HOPS
        else:
            near, where, hops = reachable, 'AGENTS.md', REACH_HOPS
        for rel in must:
            if (root / rel).is_file() and rel not in near:
                errors.append(f'“{task[:24]}”必须读到的 {rel} 从{where}顺着链接 {hops} 步内到不了：在入口表或对应 README 补链接')
    for row, (links, _) in rows.items():
        if links and row not in covered:
            errors.append(f'AGENTS 任务表这一行在 {ROUTE_CASES} 里没有示例说法（新增行要配一句建委会怎么说）: {row[:40]}')
    return errors


def validate(root=ROOT):
    root = Path(root).resolve()
    files = repo_files(root)
    errors, warnings = [], []
    for checker in [check_policy, check_links, check_indexes]:
        errors.extend(checker(root, files))
    errors.extend(check_skills(root))
    errors.extend(check_registries(root))
    try:
        errors.extend(check_route_cases(root))
    except (OSError, ValueError, KeyError, TypeError, IndexError) as exc:
        errors.append(f'Cannot check {ROUTE_CASES}: {exc}')
    try:
        errors.extend(load_module('content-guards', root).check(root, files))
    except (OSError, ValueError, KeyError, TypeError) as exc:
        errors.append(f'Cannot run content guards: {exc}')
    try:
        load_module('route-check', root).Graph(root).catalog()
    except (OSError, ValueError, KeyError, TypeError, IndexError) as exc:
        errors.append(f'Cannot check reading relations: {exc}')
    secret_errors, duplicate_warnings = check_sensitive_and_duplicates(root, files)
    errors.extend(secret_errors)
    warnings.extend(duplicate_warnings)
    for module in ['sync-navigation', 'sync-structure']:
        try:
            implementation = load_module(module, root)
            if module == 'sync-structure':
                errors.extend(implementation.check_descriptions(root, files))
            stale = implementation.sync(check=True, root=root)
            errors.extend(f'Generated artifact is stale: {name}; run {module}.py' for name in stale)
        except (OSError, ValueError, KeyError, TypeError) as exc:
            errors.append(f'Cannot check generated artifacts ({module}): {exc}')
    return {'files': len(files), 'errors': sorted(set(errors)), 'warnings': warnings}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', type=Path, default=ROOT)
    parser.add_argument('--json', action='store_true')
    args = parser.parse_args()
    try:
        result = validate(args.root)
    except (OSError, ValueError, KeyError, TypeError) as exc:
        result = {'files': 0, 'errors': [f'Validation could not complete: {exc}'], 'warnings': []}
    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        print(f'Context validation scanned {result["files"]} files.')
        for level in ['errors', 'warnings']:
            for message in result[level]:
                print(f'{level[:-1].upper()}: {message}')
        print(f'{len(result["errors"])} error(s), {len(result["warnings"])} warning(s).')
    raise SystemExit(1 if result['errors'] else 0)
