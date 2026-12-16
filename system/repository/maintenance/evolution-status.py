"""Report whether the repository is due for an upgrade.

Reads system/repository/usage-log.md and system/repository/observations.md
(formats in system/repository/evolution.md) and applies the content-based
triggers written there. Standard library only; never writes files.

  python -B system/repository/maintenance/evolution-status.py          # human readable
  python -B system/repository/maintenance/evolution-status.py --json   # machine readable
  python -B system/repository/maintenance/evolution-status.py --hook   # Claude Code SessionStart: prints
                                                                        # hookSpecificOutput only when due
"""
import argparse
from collections import Counter, defaultdict
from datetime import date, datetime, timedelta, timezone
import json
import os
from pathlib import Path
import re
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[3]
LOG = 'system/repository/usage-log.md'
ARCHIVE = 'system/repository/usage-log-archive.md'
OBSERVATIONS = 'system/repository/observations.md'
MARKER = re.compile(r'<!--\s*last-upgrade:\s*(\d{4}-\d{2}-\d{2})\s*-->')
REVIEWED_ON_DAY = re.compile(r'<!-- reviewed-on-day: (\d{4}-\d{2}-\d{2}) ([0-9]{1,6}) -->')
DATE = re.compile(r'^\d{4}-\d{2}-\d{2}$')
LINK_TARGET = re.compile(r'\]\(([^)\s]+)\)')
TYPE_NAME = r'(?:C-场合|[ABC])'
TYPE_GROUP = TYPE_NAME + r'(?:\s*[/、，,]\s*' + TYPE_NAME + r')*'
FAILURE_TYPE = re.compile(r'(?<![A-Za-z])' + TYPE_NAME + r'(?![A-Za-z])')
# Keep genuine types such as “B 无独审”, but not “N/A”, “无 A/B（已确认）” or “A/B 待核”.
DENIED_TYPES = re.compile(r'(?<![A-Za-z])[Nn]/[Aa](?![A-Za-z])|无\s*' + TYPE_GROUP + r'(?:\s*类|(?=$|[。；，,（(\s]))|'
                          + TYPE_GROUP + r'\s*类?\s*(?:都?无\s*(?=$|[。；，,（(])|待核|待反馈)')
RULE_LABEL = re.compile(r'^\s*(' + TYPE_GROUP + r'|待核|待反馈)\s*[:：]')
LAST_UPDATE = re.compile(r'最近更新\s+(\d{4}-\d{2}-\d{2})(?=$|[\s，,。；;）)])')


# Default thresholds; evolution.md explains them and says when to adjust.
ROUTINE_LOG_ROWS = 20
REPEATED_B = 2
MISSED_READS = 2
PROJECTS_FOR_PROMOTION = 2
# Trigger 5 (2026-12-08 review): categories are free words, so trigger 2 almost never matches (52 待定 rows,
# ~45 different categories, oldest five weeks). The observation table is read at the start of every task, so a
# row nobody has judged for this long makes an upgrade due on its own.
OBSERVATION_STALE_DAYS = 30
# Monthly cut of the log (evolution.md 一 · 按月归档) was written as a habit and not done in 2026-12; the
# session-start hook now says when rows are waiting. Not an upgrade: whoever logs next does it.
ARCHIVE_WAIT_DAYS = 30
# Demotion (evolution.md 四 · 常读、按需、冷存三层): a method file nobody linked in the log for
# UNUSED_DAYS becomes a candidate. Counting starts on CITATION_START, when the log began writing
# links in the 读了 column; before that most rows named files in plain words and cannot be counted.
CITATION_START = '2026-12-01'
UNUSED_DAYS = 90
# Once-a-year work (contests) is judged over a year, not three months (2026-12-01 review: 创赛 would swing).
SEASONAL_DAYS = 365
# Time alone is not evidence (Jianwei 2026-12-02): a month of development work says nothing about training files.
# A file is idle only if its area (category(): a domain, or a design sub-folder) had this many tasks and none read
# it; for deletion the on-demand file's own folder is counted instead (see deletion()).
# Jianwei names 培训 and 开发 as whole areas, but splits 设计 into 创赛视频 / PPT: areas are domains, and inside these
# domains their first folders.
SPLIT_DOMAINS = ('work/domains/design',)
CATEGORY_TASKS_DEMOTE = 15
CATEGORY_TASKS_DELETE = 30
SEASONAL_MARKERS = ('competition', 'contest')
# Files that keep Jianwei's own words: 建委原话, or a quote right after 建委 (建委：“…”, 建委说“…”, 建委原话：…).
# Erring on the side of keeping: a file wrongly matched is only never demoted, a file wrongly missed could be deleted.
JIANWEI_WORDS = re.compile(r'建委原话|建委[^。\n“]{0,8}[：:]\s*“|建委[^。\n“]{0,6}说[^。\n“]{0,4}“')
# Jianwei's own thinking and facts are never demoted or deleted; history and logs are already cold.
METHOD_ROOTS = ('work/domains',)
# Deletion (evolution.md 四 · 删除通道): a file registered as on-demand that nobody linked for
# DELETE_AFTER_DAYS after it was registered is listed for Jianwei; nothing is deleted without him.
POLICY = 'system/repository/maintenance/validation-policy.json'
DELETE_AFTER_DAYS = 180
# A rule written from one case only carries <!-- single-source: YYYY-MM-DD --> under its heading.
SINGLE_SOURCE = re.compile(r'<!--\s*single-source:\s*(\d{4}-\d{2}-\d{2})\s*-->')
SINGLE_SOURCE_DAYS = 180
# Reading budget: the files one AGENTS row links directly, in bytes (evolution.md 四 · 每类任务的必读量).
ROW_BUDGET_BYTES = 80000
# Records an upgrade works through, not methods to keep in mind while working: their size is kept by archiving.
UPGRADE_HISTORY = 'system/repository/upgrade-history.md'
UPGRADE_HISTORY_MAX = 40000  # past this, the oldest rows go to the archive (evolution.md 七 收尾)
DATA_FILES = (LOG, ARCHIVE, OBSERVATIONS, UPGRADE_HISTORY)


def leftover_sandboxes():
    """route-eval sandboxes still in the system temp folder: they are removed once scored."""
    import tempfile
    base = Path(tempfile.gettempdir())
    try:
        return sorted(str(p) for p in base.iterdir() if p.is_dir() and (p / '.route-eval-sandbox').is_file())
    except OSError:
        return []
# A rule followed in a case it does not fit (C-场合) twice means it is written too wide.
MISFIT = 'C-场合'
REPEATED_MISFIT = 2

for stream in (sys.stdout, sys.stderr):
    if hasattr(stream, 'reconfigure'):
        stream.reconfigure(encoding='utf-8')


def table_rows(text, heading):
    """Cells of the first Markdown table after a '## heading' line."""
    lines = text.split('\n')
    start = next((i for i, line in enumerate(lines) if line.strip() == '## ' + heading), None)
    if start is None:
        return []
    rows, header_seen = [], False
    for line in lines[start + 1:]:
        stripped = line.strip()
        if stripped.startswith('## '):
            break
        if not stripped.startswith('|'):
            continue
        cells = [cell.strip() for cell in stripped.strip('|').split('|')]
        if set(stripped) <= set('|-: '):
            header_seen = True
            continue
        if not header_seen:
            continue
        rows.append(cells)
    return rows


def misplaced_rows(text, heading):
    """Rows written between a table's header and its |---| line are skipped by table_rows and break
    the table on GitHub. New rows must go below the separator."""
    lines = text.split('\n')
    start = next((i for i, line in enumerate(lines) if line.strip() == '## ' + heading), None)
    if start is None:
        return 0
    table = [line.strip() for line in lines[start + 1:] if line.strip().startswith('|')]
    for n, line in enumerate(table):
        if set(line) <= set('|-: '):
            return max(n - 1, 0)
    return 0


def failure_types(kind):
    """Only the status before a colon counts. A pending follow-up does not erase an earlier verdict."""
    types = set()
    for part in re.split('[；;。]', kind):
        label = re.split('[:：]', part, maxsplit=1)[0].strip()
        if not label.startswith(('待核', '待反馈')):
            types.update(FAILURE_TYPE.findall(DENIED_TYPES.sub(' ', label)))
    return types


def rules_by_type(types, cell, kind):
    """Do not assign pending rules to a confirmed type, or every rule to every type in a mixed row."""
    rules = {normalise_target(t) for t in LINK_TARGET.findall(cell)}
    parts = re.split('[；;]', cell)
    if not any(RULE_LABEL.match(part) for part in parts):
        pending = '待核' in kind or '待反馈' in kind
        if len(rules) > 1 and (len(types) > 1 or (types and pending)):
            return None
        return {kind: rules for kind in types}
    mapped = defaultdict(set)
    for part in parts:
        label = RULE_LABEL.match(part)
        targets = {normalise_target(t) for t in LINK_TARGET.findall(part)}
        if not label or not targets:
            return None
        for kind in FAILURE_TYPE.findall(label.group(1)):
            mapped[kind].update(targets)
    return mapped if set(mapped) == types else None


def normalise_target(target):
    target = target.split('?')[0]
    target = re.sub(r'^(\.\./)+', '', target)
    return target.lstrip('./')


def read(root, name):
    path = Path(root) / name
    return path.read_text(encoding='utf-8') if path.exists() else ''


def cited_files(cell):
    """Repository paths linked in one log cell (links are relative to system/repository/)."""
    found = set()
    for target in LINK_TARGET.findall(cell):
        target = target.split('#')[0].split('?')[0]
        if not target or ':' in target:
            continue
        found.add(Path(os.path.normpath(os.path.join('system/repository', target))).as_posix())
    return found


def method_files(root):
    """Method and rule files that can be demoted: not READMEs, cases, vendor snapshots or protected files."""
    files = []
    for base in METHOD_ROOTS:
        for path in sorted((Path(root) / base).rglob('*.md')):
            rel = path.relative_to(root).as_posix()
            if path.name == 'README.md' or path.name.startswith('case-') or '/source/' in rel or protected(rel, root):
                continue
            files.append(rel)
    return files


def protected(rel, root=None):
    """Never demoted or deleted: Jianwei's thinking, facts and expression, history, the taste benchmarks, and any
    file that keeps his own words (建委原话)."""
    if rel.startswith(('brain/', 'personal/', 'work/projects/', 'system/expression/')) or '/revisions/' in rel \
            or rel.endswith('taste-benchmarks.md'):
        return True
    path = Path(root) / rel if root else None
    return bool(path and path.is_file() and JIANWEI_WORDS.search(path.read_text(encoding='utf-8', errors='ignore')))


def on_demand_registry(root):
    """{path: since} of files registered as on-demand in validation-policy.json (onDemandFiles)."""
    path = Path(root) / POLICY
    if not path.is_file():
        return {}
    entries = json.loads(path.read_text(encoding='utf-8-sig')).get('onDemandFiles', [])
    return {entry['path']: entry['since'] for entry in entries if isinstance(entry, dict) and 'path' in entry}


def agents_links(root):
    text = read(root, 'AGENTS.md')
    return {Path(os.path.normpath(t.split('#')[0])).as_posix() for t in LINK_TARGET.findall(text) if ':' not in t}


def used_since(rows, day):
    """Repository files linked in 读了 or 涉及规则 of log rows dated on or after `day`."""
    used = set()
    for cells in rows:
        if cells[0] >= day:
            used |= cited_files(cells[2]) | cited_files(cells[5])
    return used


def last_activity(cells, today):
    first = date.fromisoformat(cells[0])
    if '最近更新' not in cells[3]:
        return first
    marks = LAST_UPDATE.findall(cells[3])
    if len(marks) != 1 or cells[3].count('最近更新') != 1:
        raise ValueError
    latest = date.fromisoformat(marks[0])
    if not first <= latest <= today:
        raise ValueError
    return latest


def possibly_used_since(rows, day, today):
    """Protect old jobs revised in the window. A feedback date is not proof of a new read or a new job."""
    used = used_since(rows, day)
    for cells in rows:
        if cells[0] >= day or '最近更新' not in cells[3]:
            continue
        try:
            if last_activity(cells, today).isoformat() < day:
                continue
        except ValueError:
            pass  # Uncertain update date: err on the side of keeping the file.
        used |= cited_files(cells[2]) | cited_files(cells[5])
    return used


def category(rel):
    """The area a file belongs to, as Jianwei names it when he gives a task: 培训, 开发 as a whole domain
    (work/domains/training), 设计 split into its first folders (work/domains/design/video, .../graphic).
    Any log row reading something in the area counts, its README included."""
    parts = rel.split('/')
    domain = '/'.join(parts[:3])
    return '/'.join(parts[:4]) if domain in SPLIT_DOMAINS and len(parts) > 4 else domain


def category_rows(rows, cat, day):
    """Log rows dated on or after `day` that read something in this category, oldest first."""
    return sorted((cells for cells in rows if cells[0] >= day and
                   any(f.startswith(cat + '/') for f in cited_files(cells[2]) | cited_files(cells[5]))),
                  key=lambda cells: cells[0])


def demotion(root, rows, today):
    """(candidates, rows since CITATION_START whose 读了 has no link). A candidate was not read in the last
    CATEGORY_TASKS_DEMOTE tasks of its own category AND not in the last UNUSED_DAYS (a year for contest files):
    a quiet season for a whole area is not evidence. Files registered as on-demand go to the deletion check."""
    since = [cells for cells in rows if cells[0] >= CITATION_START]
    unlinked = [f'{cells[0]} {cells[1][:20]}' for cells in since if not LINK_TARGET.search(cells[2])]
    start = date.fromisoformat(CITATION_START)
    required, registry, candidates = agents_links(root), on_demand_registry(root), []
    by_window = {}
    for rel in method_files(root):
        days = SEASONAL_DAYS if any(m in rel for m in SEASONAL_MARKERS) else UNUSED_DAYS
        if today < start + timedelta(days=days) or rel in required or rel in registry:
            continue
        if days not in by_window:
            by_window[days] = possibly_used_since(rows, (today - timedelta(days=days)).isoformat(), today)
        if in_use(rel, by_window[days]):
            continue
        recent = category_rows(since, category(rel), CITATION_START)[-CATEGORY_TASKS_DEMOTE:]
        if len(recent) < CATEGORY_TASKS_DEMOTE or in_use(rel, used_since(recent, '0000-00-00')):
            continue
        candidates.append(rel)
    return candidates, unlinked


def in_use(rel, used):
    """Used if the file itself was linked, or its folder README was: most reads go in through the README and the
    log names the README. A sibling file being used does not count (2026-12-01 review: too wide)."""
    return rel in used or (Path(rel).parent / 'README.md').as_posix() in used


def registered_on(root, rel, since, added=None):
    """The later of the typed `since` and the day this entry was last added in git: a back-dated `since`, or an
    entry removed and added again, must not make a file reach the deletion list early."""
    if added is None:
        sys.path.insert(0, str(Path(__file__).resolve().parent))
        from context_common import on_demand_added_dates
        added = on_demand_added_dates(root)
    added = added or {}
    return max([since] + ([added[rel]] if rel in added else []))


def deletion(root, rows, today):
    """On-demand files nobody linked since they were registered, DELETE_AFTER_DAYS or more ago.
    Listed for Jianwei at an upgrade with how many files still link to them; never deleted here."""
    found = []
    registry = on_demand_registry(root)
    added = None
    for rel, since in sorted(registry.items()):
        if protected(rel, root) or not (Path(root) / rel).is_file():
            continue
        if added is None:
            sys.path.insert(0, str(Path(__file__).resolve().parent))
            from context_common import on_demand_added_dates
            added = on_demand_added_dates(root) or {}  # one git pass for all entries
        since = registered_on(root, rel, since, added)
        if today < date.fromisoformat(since) + timedelta(days=DELETE_AFTER_DAYS):
            continue
        # An on-demand file is searched, not read through its README (the README says “遇到……时查”), so only the
        # file itself counts as use. Tasks are counted in its own folder (development/tools/miaoda), not the whole
        # domain: thirty development jobs that never touched 秒哒 say nothing about the 秒哒 pitfalls.
        if rel in possibly_used_since(rows, since, today):
            continue
        folder = Path(rel).parent.as_posix()
        folder_rows = category_rows(rows, folder, since)
        if len(folder_rows) < CATEGORY_TASKS_DELETE:
            continue
        # Shown to Jianwei: many reads of the folder README mean the file may have been searched without a link.
        readme = f'{folder}/README.md'
        via_readme = sum(1 for cells in folder_rows if readme in cited_files(cells[2]) | cited_files(cells[5]))
        inbound = sum(1 for path in Path(root).rglob('*.md')
                      if '/source/' not in path.as_posix() and path.as_posix() != (Path(root) / rel).as_posix()
                      and Path(rel).name in path.read_text(encoding='utf-8', errors='ignore'))
        found.append(f'{rel}（登记按需 {since}，之后这个文件夹的 {len(folder_rows)} 单都没链接到它，其中 {via_readme} 单读了'
                     f'文件夹 README（可能搜过没记链接，数大就先别删）；{inbound} 个文件还提到它，删前先改）')
    return found


def heading_anchor(heading):
    text = heading.strip().lower()
    text = re.sub(r'[^\w\- ]', '', text)
    return text.replace(' ', '-')


def single_source_rules(root, rows, today):
    """Rules marked single-source that nobody linked (file#anchor) for SINGLE_SOURCE_DAYS since the mark."""
    due = []
    for base in METHOD_ROOTS + ('system/repository',):
        for path in sorted((Path(root) / base).rglob('*.md')):
            rel = path.relative_to(root).as_posix()
            if '/source/' in rel:
                continue
            heading = ''
            for line in path.read_text(encoding='utf-8', errors='ignore').splitlines():
                if line.startswith('#'):
                    heading = line.lstrip('#').strip()
                mark = SINGLE_SOURCE.search(line)
                if not mark or today < date.fromisoformat(mark.group(1)) + timedelta(days=SINGLE_SOURCE_DAYS):
                    continue
                anchor = f'{rel}#{heading_anchor(heading)}'
                cited = any(anchor in {Path(os.path.normpath(os.path.join('system/repository', t.split('?')[0]))).as_posix()
                                       for t in LINK_TARGET.findall(cells[2] + cells[5])}
                            for cells in rows if cells[0] >= mark.group(1))
                if not cited:
                    due.append(f'{anchor}（单例 {mark.group(1)}）')
    return due


def heavy_rows(root, everything=False):
    """AGENTS task rows whose directly linked method files together exceed ROW_BUDGET_BYTES. A row judged at an
    upgrade and accepted (validation-policy.json rowBudgetAccepted: row, maxBytes, since, reason) is only reported
    again once it grows past the size accepted then."""
    policy = Path(root) / POLICY
    accepted = json.loads(policy.read_text(encoding='utf-8-sig')).get('rowBudgetAccepted', []) if policy.is_file() else []
    # Links a row asks for only under a condition (加读 / 再读 / 时，必读) are read for some tasks, not all.
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    from context_common import load_module
    conditional = load_module('validate-context').agents_conditional_links(read(root, 'AGENTS.md'))
    heavy = []
    for line in read(root, 'AGENTS.md').splitlines():
        if not line.startswith('| ') or '](' not in line:
            continue
        first = line.strip('|').split('|')[0].strip()
        # AGENTS says every file in the table is read in full, so a #section link counts as the whole file.
        files = {Path(os.path.normpath(t.split('#')[0])).as_posix() for t in LINK_TARGET.findall(line) if ':' not in t}
        if not everything:
            files -= set(DATA_FILES) | conditional.get(first, set())
        size = sum((Path(root) / f).stat().st_size for f in files if (Path(root) / f).is_file())
        # The reference total includes data and optional reads, without a row-specific allowance.
        limit = ROW_BUDGET_BYTES
        if not everything:
            limit = max([limit] + [int(a.get('maxBytes', 0)) for a in accepted
                                   if isinstance(a, dict) and a.get('row') and first.startswith(a['row'])])
        if size > limit:
            label = first[:24].rstrip('（(').rstrip()
            heavy.append(f'{label}（{size:,} 字节）')
    return heavy


def review_retries(rows):
    """Rows since CITATION_START that say the independent review did not run but do not account for all three
    retries (①②③ each named with what happened, or why it could not be done)."""
    words = ('独立审查没跑成', '没有独立审查', '独立审查未执行')
    found = []
    for cells in rows:
        text = ' '.join(cells[3:])
        if cells[0] >= CITATION_START and any(w in text for w in words) and not all(m in text for m in '①②③'):
            found.append(f'{cells[0]} {cells[1][:20]}')
    return found


def _log_snapshot(log, archive, *, strict=False):
    """Keep multiplicity and include archived rows. Reject incomplete input."""
    markers = MARKER.findall(log)
    if len(markers) != 1:
        raise ValueError('升级日期缺失或不唯一')
    last = date.fromisoformat(markers[0]).isoformat()
    counts = Counter()
    for text in (log, archive):
        body = re.search(r'(?ms)^## 日志[ \t]*\n(.*?)(?=^## |\Z)', text)
        table = [line.strip() for line in body[1].splitlines() if line.strip().startswith('|')] if body else []
        header = ['日期', '任务', '读了', '结果', '失败类型', '涉及规则', '说明']
        if (len(table) < 2 or [c.strip() for c in table[0].strip('|').split('|')] != header or
                not re.fullmatch(r'\|(?: *:?-{3,}:? *\|){7}', table[1]) or misplaced_rows(text, '日志')):
            raise ValueError('日志或归档的表头不完整')
        for cells in table_rows(text, '日志'):
            # Some pre-checkpoint explanations contain an extra pipe. Compare those
            # verbatim, but do not trust a checkpoint on a malformed current table.
            if len(cells) < 7 or (strict and len(cells) != 7) or not DATE.fullmatch(cells[0]):
                raise ValueError('日期或列数异常')
            date.fromisoformat(cells[0])
            counts[tuple(cells)] += 1
    return last, counts


def _log_delta(before, after):
    last, old = before
    if last != after[0]:
        raise ValueError('基准的升级日期与当前不符')
    now = after[1]
    # A title or date can be corrected. Never pair rows by title alone.
    added, disappeared = now - old, old - now
    def recent(counts):
        return sum(n for key, n in counts.items() if key[0] >= last)
    return {'unchangedRecent': recent(old & now), 'recentCandidates': recent(added),
            'olderChanges': sum(added.values()) - recent(added),
            'removedOrEdited': sum(disappeared.values())}


def compare_logs(root, revision):
    """Optional local comparison only. Never replace any of the five triggers."""
    if not re.fullmatch('[a-fA-F0-9]{7,40}', revision):
        return {'unavailable': '请填升级提交的哈希值'}
    def show(name):
        return subprocess.check_output(['git', 'show', f'{revision}:{name}'], cwd=root,
                                       stderr=subprocess.DEVNULL, timeout=10).decode('utf-8-sig')
    try:
        old = _log_snapshot(show(LOG), show(ARCHIVE))
        now = _log_snapshot(read(root, LOG), read(root, ARCHIVE))
        return {'base': revision, **_log_delta(old, now)}
    except (OSError, subprocess.SubprocessError, ValueError):
        return {'unavailable': '请核对本地升级提交、升级日期和两张日志表'}


def comparison_text(data):
    if 'unavailable' in data:
        return '无法试算，' + data['unavailable'] + '。按原条件提醒。'
    return (f'对照 {data["base"]} 试算，升级当天及以后有 {data["unchangedRecent"]} 行未变，'
            f'{data["recentCandidates"]} 行可能新增。更早日期另有 {data["olderChanges"]} 行变化。'
            f'原有 {data["removedOrEdited"]} 行改过或已移除。请核对改名、补反馈和重复行，仍按原条件提醒。')


def routine_count(log, archive, dates, today, warnings):
    """Count new rows, not revisions. A monthly move must not restart the clock."""
    markers = MARKER.findall(log)
    if len(markers) != 1 or log.count('last-upgrade:') != 1:
        warnings.append('升级日期缺失或重复，暂按全部日志计数')
        return '未知', sum(dates.values())
    last = markers[0]
    try:
        if date.fromisoformat(last) > today:
            raise ValueError
    except ValueError:
        warnings.append('升级日期无效或晚于今天，暂按全部日志计数')
        return '未知', sum(dates.values())
    total = sum(n for day, n in dates.items() if day >= last)
    # Old logs predate the checkpoint. Never silently subtract an ambiguous count.
    if 'reviewed-on-day' not in log:
        return last, total
    lines = [line.strip() for line in log.splitlines() if 'reviewed-on-day' in line]
    match = REVIEWED_ON_DAY.fullmatch(lines[0]) if len(lines) == 1 else None
    try:
        if not match or match[1] != last or int(match[2]) > dates[last]:
            raise ValueError
        _log_snapshot(log, archive, strict=True)  # both tables, including dates and headers, must be legible
    except ValueError:
        warnings.append('升级当天的已复盘行数或日志表有误，暂按升级当天及以后全部计数，请核对两张表')
        return last, total
    return last, total - int(match[2])


def status(root=ROOT, today=None):
    """Triggers 1-3 count every row still in the tables (handled rows move to the archive at an
    upgrade, unhandled ones stay and keep counting); trigger 4 excludes rows already reviewed on
    the upgrade date. Demotion candidates count links in both the log and its archive."""
    root = Path(root)
    # Log dates and review checkpoints use Beijing time, including on UTC runners.
    if today is None:
        today = datetime.now(timezone(timedelta(hours=8))).date()
    log_text = read(root, LOG)
    archive_text = read(root, ARCHIVE)
    warnings, unlinked_b, unmapped = [], [], []
    b_hits, misfit, missed = Counter(), Counter(), 0
    for name, text, heading in ((LOG, log_text, '日志'), (OBSERVATIONS, read(root, OBSERVATIONS), '观察')):
        if misplaced_rows(text, heading):
            warnings.append(f'{name} 有 {misplaced_rows(text, heading)} 行写在表头和分隔行（|---|）之间，脚本数不到；把分隔行挪回表头正下方，新行写在分隔行下面')
    archived = [cells for cells in table_rows(archive_text, '日志') if len(cells) >= 6 and DATE.match(cells[0])]
    cited_rows = list(archived)
    for cells in table_rows(log_text, '日志'):
        if len(cells) < 6 or not DATE.match(cells[0]):
            warnings.append(f'使用日志有一行没被计数（日期要写成 YYYY-MM-DD，至少 6 列）：{" | ".join(cells)[:60]}')
            continue
        types = failure_types(cells[4])
        missed += int('A' in types)
        mapped = rules_by_type(types, cells[5], cells[4])
        if mapped is None:
            unmapped.append(f'{cells[0]} {cells[1][:20]}')
        else:
            if 'B' in types and not mapped.get('B'):
                unlinked_b.append(f'{cells[0]} {cells[1][:20]}')
            b_hits.update(mapped.get('B', ()))
            misfit.update(mapped.get(MISFIT, ()))
        cited_rows.append(cells)
    # Rows archived at the monthly cut still count toward the routine review (2026-12-01 review: otherwise
    # every monthly cut would reset the count and the 20-row trigger would never fire).
    last, recent = routine_count(log_text, archive_text, Counter(c[0] for c in cited_rows), today, warnings)
    reasons = []
    if recent >= ROUTINE_LOG_ROWS:
        reasons.append(f'上次升级（{last}）以来已记 {recent} 条使用日志，该做一次例行复盘')
    for rule, count in sorted(b_hits.items()):
        if count >= REPEATED_B:
            reasons.append(f'{rule} 读了仍被违反 {count} 次（B 类），写法管不住，要改成检查动作')
    for rule, count in sorted(misfit.items()):
        if count >= REPEATED_MISFIT:
            reasons.append(f'{rule} 有 {count} 单照做了却用错场合（{MISFIT}），规则写宽了，要收窄适用范围')
    if missed >= MISSED_READS:
        reasons.append(f'有 {missed} 次该读的经验没读到（A 类），入口或任务表要改')
    groups, disputed = defaultdict(set), []
    for cells in table_rows(read(root, OBSERVATIONS), '观察'):
        if len(cells) < 8 or not DATE.match(cells[0]):
            warnings.append(f'观察记录有一行没被计数（日期要写成 YYYY-MM-DD，8 列）：{" | ".join(cells)[:60]}')
            continue
        if cells[7].startswith('待定') and cells[2]:
            groups[cells[2]].add(cells[1])
        if cells[7].startswith('冲突待定'):
            disputed.append(f'{cells[0]} {cells[1]}（{cells[2]}）')
    for category, projects in sorted(groups.items()):
        if len(projects) >= PROJECTS_FOR_PROMOTION:
            reasons.append(f'观察“{category}”已在 {len(projects)} 个项目出现（{"、".join(sorted(projects))}），可以考虑升成通用规则')
    stale_before = (today - timedelta(days=OBSERVATION_STALE_DAYS)).isoformat()
    # A row reviewed at an upgrade and kept waiting carries “复核 YYYY-MM-DD” in its state; the clock restarts there.
    stale = sorted(last_seen for last_seen in (observation_last_seen(cells) for cells in table_rows(read(root, OBSERVATIONS), '观察')
                                               if len(cells) >= 8 and DATE.match(cells[0]) and cells[7].startswith('待定'))
                   if last_seen < stale_before)
    if stale:
        reasons.append(f'观察记录有 {len(stale)} 条“待定”超过 {OBSERVATION_STALE_DAYS} 天没人复核（最早 {stale[0]}），'
                       '升级时逐条复核：能判的升规则、并进已有条款或不晋升后归档；只有一例、还判不了的继续待定，状态后补“复核 日期：原因”')
    archive_waiting = archivable_rows(table_rows(log_text, '日志'), today, warnings)
    # A disputed observation waits for one answer from Jianwei; it is not an upgrade.
    # Demotion candidates are listed for the next upgrade; they never make it due on their own.
    candidates, unlinked_reads = demotion(root, cited_rows, today)
    return {'lastUpgrade': last, 'entries': len(cited_rows) - len(archived), 'entriesSinceUpgrade': recent,
            'due': bool(reasons), 'reasons': reasons, 'disputed': disputed, 'unlinkedB': unlinked_b, 'unmappedRules': unmapped,
            'demotionCandidates': candidates, 'unlinkedReads': unlinked_reads,
            'deletionCandidates': deletion(root, cited_rows, today),
            'singleSourceDue': single_source_rules(root, cited_rows, today),
            'heavyRows': heavy_rows(root), 'heavyRowsWithRecords': heavy_rows(root, everything=True),
            'upgradeHistoryBytes': (root / UPGRADE_HISTORY).stat().st_size if (root / UPGRADE_HISTORY).is_file() else 0,
            'leftoverSandboxes': leftover_sandboxes(),
            'reviewRetriesUnrecorded': review_retries(cited_rows),
            'archiveWaiting': archive_waiting,
            'warnings': warnings}


REVIEWED = re.compile(r'复核\s*(\d{4}-\d{2}-\d{2})')


def observation_last_seen(cells):
    """The row date, or the latest “复核 YYYY-MM-DD” written into its state at an upgrade."""
    return max([cells[0]] + REVIEWED.findall(cells[7]))


def archivable_rows(rows, today, warnings=None):
    """Age a revised delivery from its last update; routine review still counts the original date."""
    month_start = today.replace(day=1)
    silent_before = today - timedelta(days=ARCHIVE_WAIT_DAYS)
    found = []
    for cells in rows:
        if len(cells) < 6 or not DATE.match(cells[0]):
            continue
        kind = cells[4].strip()
        if failure_types(kind) or '待核' in kind or not kind.startswith(('无', '待反馈')):
            continue
        try:
            latest = last_activity(cells, today)
        except ValueError:
            if warnings is not None:
                warnings.append(f'{cells[0]} {cells[1][:20]}：请核对首次交付日期或最近更新日期，暂不归档')
            continue
        if latest < month_start and ('待反馈' not in kind or latest < silent_before):
            found.append(f'{cells[0]} {cells[1][:16]}')
    return found


def reminder(result):
    parts = []
    if result['due']:
        parts.append('仓库该升级了：' + '；'.join(result['reasons']) +
                     '。按 system/repository/evolution.md 的“升级怎么做”处理；在升级完成前，每次回复末尾用一句话提醒建委。')
    if result.get('archiveWaiting'):
        parts.append(f'使用日志有 {len(result["archiveWaiting"])} 行该按月归档还没剪（最近更新在上月及更早、失败类型是“无”，或“待反馈”超过 30 天没回音）：'
                     '这次记日志时顺手按 evolution.md 第一节“按月归档”剪到日志归档，不用等升级。')
    if result.get('disputed'):
        parts.append(f'有 {len(result["disputed"])} 条规则冲突等建委定（观察记录里状态为“冲突待定”）：'
                     + '；'.join(result['disputed']) + '。在回复末尾把冲突列给建委问一次，答了按进化机制第三节处理。')
    return '\n'.join(parts)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', type=Path, default=ROOT)
    parser.add_argument('--json', action='store_true')
    parser.add_argument('--hook', action='store_true')
    parser.add_argument('--today', type=date.fromisoformat, help='测试用：按这一天计算超期，默认按北京时间取今天')
    parser.add_argument('--compare', metavar='HASH', help='与上次升级提交对照试算，不改提醒')
    args = parser.parse_args()
    if args.compare is not None and args.hook:
        parser.error('--compare 只供手动试算')
    result = status(args.root, today=args.today)
    if args.compare is not None:
        result['comparison'] = compare_logs(args.root, args.compare)
    if args.hook:
        if result['due'] or result['disputed'] or result['archiveWaiting']:
            print(json.dumps({'hookSpecificOutput': {'hookEventName': 'SessionStart',
                                                     'additionalContext': reminder(result)}}, ensure_ascii=False))
    elif args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        if 'comparison' in result:
            print(comparison_text(result['comparison']))
        if not result['due']:
            print(f'仓库暂不需要升级：上次升级 {result["lastUpgrade"]}，之后已记 {result["entriesSinceUpgrade"]} 条使用日志。')
        if result['due'] or result['disputed'] or result['archiveWaiting']:
            print(reminder(result))
        if result['unmappedRules']:
            print(f'提示：{len(result["unmappedRules"])} 条日志的失败类型和规则未对应，先核对再按规则计数：'
                  + '；'.join(result['unmappedRules']))
        if result['unlinkedB']:
            print(f'提示：{len(result["unlinkedB"])} 条 B 类日志的“涉及规则”没写链接，同一规则反复被违反时数不出来：'
                  + '；'.join(result['unlinkedB']))
        if result['unlinkedReads']:
            print(f'提示：{len(result["unlinkedReads"])} 条日志的“读了”没写成链接，降级计数会把用过的文件当成没人用：'
                  + '；'.join(result['unlinkedReads']))
        if result['demotionCandidates']:
            print(f'降级候选（{UNUSED_DAYS} 天没在日志里被引用、比赛类 {SEASONAL_DAYS} 天，也不在 AGENTS 链接里）{len(result["demotionCandidates"])} 个，'
                  '下次升级按进化机制第四节逐个判断：' + '；'.join(result['demotionCandidates']))
        if result['deletionCandidates']:
            print(f'删除候选 {len(result["deletionCandidates"])} 个（升级时列给建委过目，同意才删）：' + '；'.join(result['deletionCandidates']))
        if result['singleSourceDue']:
            print(f'单例规则到期复核 {len(result["singleSourceDue"])} 条（只来自一单、{SINGLE_SOURCE_DAYS} 天没被引用）：' + '；'.join(result['singleSourceDue']))
        if result['heavyRows']:
            print(f'必读太重的任务行 {len(result["heavyRows"])} 行（直接链接的文件超过 {ROW_BUDGET_BYTES:,} 字节，升级时按使用时刻拆成开工必读和遇到再查）：'
                  + '；'.join(result['heavyRows']))
        if result['heavyRowsWithRecords']:
            print('参考（不算超标）：连使用日志、观察、历次升级和“加读”文件都算上，一单最多要读这么多的行：'
                  + '；'.join(result['heavyRowsWithRecords']))
        if result['upgradeHistoryBytes'] > UPGRADE_HISTORY_MAX:
            print(f'历次升级已有 {result["upgradeHistoryBytes"]:,} 字节，超过 {UPGRADE_HISTORY_MAX:,} 字节：升级收尾时只归档三个月前的行，不足三个月的保留')
        if result['leftoverSandboxes']:
            print('抽测副本没删（打完分要用 route-eval.py clean 删掉）：' + '；'.join(result['leftoverSandboxes']))
        if result['reviewRetriesUnrecorded']:
            print(f'提示：{len(result["reviewRetriesUnrecorded"])} 条日志写了独立审查没跑成，但没写试了哪几种、各报什么错：'
                  + '；'.join(result['reviewRetriesUnrecorded']))
        for warning in result['warnings']:
            print('注意：' + warning)
