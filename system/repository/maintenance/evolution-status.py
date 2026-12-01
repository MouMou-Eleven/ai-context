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
from collections import defaultdict
from datetime import date, timedelta
import json
import os
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[3]
LOG = 'system/repository/usage-log.md'
ARCHIVE = 'system/repository/usage-log-archive.md'
OBSERVATIONS = 'system/repository/observations.md'
MARKER = re.compile(r'<!--\s*last-upgrade:\s*(\d{4}-\d{2}-\d{2})\s*-->')
DATE = re.compile(r'^\d{4}-\d{2}-\d{2}$')
LINK_TARGET = re.compile(r'\]\(([^)\s]+)\)')
FAILURE_TYPE = re.compile(r'(?<![A-Za-z])[ABC](?![A-Za-z])')
# "无 A/B 类", "A/B/C 无": letters that are explicitly denied (2026-11-23: two such rows were counted as A).
DENIED_TYPES = re.compile(r'无\s*[ABC](?:\s*[/、，,]\s*[ABC])*\s*类|无\s*[ABC](?=\s*$|[。；，,\s])|[ABC](?:\s*[/、，,]\s*[ABC])+\s*类?\s*都?无')

# Default thresholds; evolution.md explains them and says when to adjust.
ROUTINE_LOG_ROWS = 20
REPEATED_B = 2
MISSED_READS = 2
PROJECTS_FOR_PROMOTION = 2
# Demotion (evolution.md 四 · 常读、按需、冷存三层): a method file nobody linked in the log for
# UNUSED_DAYS becomes a candidate. Counting starts on CITATION_START, when the log began writing
# links in the 读了 column; before that most rows named files in plain words and cannot be counted.
CITATION_START = '2026-12-01'
UNUSED_DAYS = 90
METHOD_ROOTS = ('work/domains', 'brain', 'system/expression')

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
    """Method and rule files that can be demoted: not READMEs, cases or vendor snapshots."""
    files = []
    for base in METHOD_ROOTS:
        for path in sorted((Path(root) / base).rglob('*.md')):
            rel = path.relative_to(root).as_posix()
            if path.name == 'README.md' or path.name.startswith('case-') or '/source/' in rel:
                continue
            files.append(rel)
    return files


def agents_links(root):
    text = read(root, 'AGENTS.md')
    return {Path(os.path.normpath(t.split('#')[0])).as_posix() for t in LINK_TARGET.findall(text) if ':' not in t}


def demotion(root, rows, today):
    """(candidates, rows since CITATION_START whose 读了 has no link)."""
    since = [cells for cells in rows if cells[0] >= CITATION_START]
    unlinked = [f'{cells[0]} {cells[1][:20]}' for cells in since if not LINK_TARGET.search(cells[2])]
    start = date.fromisoformat(CITATION_START)
    if today < start + timedelta(days=UNUSED_DAYS):
        return [], unlinked
    window = (today - timedelta(days=UNUSED_DAYS)).isoformat()
    used = set()
    for cells in since:
        if cells[0] >= window:
            used |= cited_files(cells[2]) | cited_files(cells[5])
    required = agents_links(root)
    return [rel for rel in method_files(root)
            if rel not in used and rel not in required and not already_on_demand(root, rel)], unlinked


def already_on_demand(root, rel):
    """A file whose opening lines say 按需搜 is already in the on-demand layer: nothing left to demote."""
    with open(Path(root) / rel, encoding='utf-8-sig') as handle:
        head = ''.join(handle.readline() for _ in range(5))
    return '按需搜' in head


def status(root=ROOT, today=None):
    """Triggers 1-3 count every row still in the tables (handled rows move to the archive at an
    upgrade, unhandled ones stay and keep counting); trigger 4 counts rows dated on or after the
    last upgrade. Demotion candidates count links in both the log and its archive."""
    root = Path(root)
    today = today or date.today()
    log_text = read(root, LOG)
    marker = MARKER.search(log_text)
    last = marker.group(1) if marker else '0000-00-00'
    entries, warnings, unlinked_b = [], [], []
    for name, text, heading in ((LOG, log_text, '日志'), (OBSERVATIONS, read(root, OBSERVATIONS), '观察')):
        if misplaced_rows(text, heading):
            warnings.append(f'{name} 有 {misplaced_rows(text, heading)} 行写在表头和分隔行（|---|）之间，脚本数不到；把分隔行挪回表头正下方，新行写在分隔行下面')
    cited_rows = [cells for cells in table_rows(read(root, ARCHIVE), '日志') if len(cells) >= 6 and DATE.match(cells[0])]
    for cells in table_rows(log_text, '日志'):
        if len(cells) < 6 or not DATE.match(cells[0]):
            warnings.append(f'使用日志有一行没被计数（日期要写成 YYYY-MM-DD，至少 6 列）：{" | ".join(cells)[:60]}')
            continue
        types = set(FAILURE_TYPE.findall(DENIED_TYPES.sub(' ', cells[4])))
        if 'B' in types and not LINK_TARGET.search(cells[5]):
            unlinked_b.append(f'{cells[0]} {cells[1][:20]}')
        cited_rows.append(cells)
        entries.append({'date': cells[0], 'types': types,
                        'rules': sorted({normalise_target(t) for t in LINK_TARGET.findall(cells[5])})})
    recent = [entry for entry in entries if entry['date'] >= last]
    reasons = []
    if len(recent) >= ROUTINE_LOG_ROWS:
        reasons.append(f'上次升级（{last}）以来已记 {len(recent)} 条使用日志，该做一次例行复盘')
    b_hits = defaultdict(list)
    for entry in entries:
        if 'B' in entry['types']:
            for rule in entry['rules']:
                b_hits[rule].append(entry['date'])
    for rule, dates in sorted(b_hits.items()):
        if len(dates) >= REPEATED_B:
            reasons.append(f'{rule} 读了仍被违反 {len(dates)} 次（B 类），写法管不住，要改成检查动作')
    missed = [entry for entry in entries if 'A' in entry['types']]
    if len(missed) >= MISSED_READS:
        reasons.append(f'有 {len(missed)} 次该读的经验没读到（A 类），入口或任务表要改')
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
    # A disputed observation waits for one answer from Jianwei; it is not an upgrade.
    # Demotion candidates are listed for the next upgrade; they never make it due on their own.
    candidates, unlinked_reads = demotion(root, cited_rows, today)
    return {'lastUpgrade': last, 'entries': len(entries), 'entriesSinceUpgrade': len(recent),
            'due': bool(reasons), 'reasons': reasons, 'disputed': disputed, 'unlinkedB': unlinked_b,
            'demotionCandidates': candidates, 'unlinkedReads': unlinked_reads, 'warnings': warnings}


def reminder(result):
    parts = []
    if result['due']:
        parts.append('仓库该升级了：' + '；'.join(result['reasons']) +
                     '。按 system/repository/evolution.md 的“升级怎么做”处理；在升级完成前，每次回复末尾用一句话提醒建委。')
    if result.get('disputed'):
        parts.append(f'有 {len(result["disputed"])} 条规则冲突等建委定（观察记录里状态为“冲突待定”）：'
                     + '；'.join(result['disputed']) + '。在回复末尾把冲突列给建委问一次，答了按进化机制第三节处理。')
    return '\n'.join(parts)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', type=Path, default=ROOT)
    parser.add_argument('--json', action='store_true')
    parser.add_argument('--hook', action='store_true')
    args = parser.parse_args()
    result = status(args.root)
    if args.hook:
        if result['due'] or result['disputed']:
            print(json.dumps({'hookSpecificOutput': {'hookEventName': 'SessionStart',
                                                     'additionalContext': reminder(result)}}, ensure_ascii=False))
    elif args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        if not result['due']:
            print(f'仓库暂不需要升级：上次升级 {result["lastUpgrade"]}，之后已记 {result["entriesSinceUpgrade"]} 条使用日志。')
        if result['due'] or result['disputed']:
            print(reminder(result))
        if result['unlinkedB']:
            print(f'提示：{len(result["unlinkedB"])} 条 B 类日志的“涉及规则”没写链接，同一规则反复被违反时数不出来：'
                  + '；'.join(result['unlinkedB']))
        if result['unlinkedReads']:
            print(f'提示：{len(result["unlinkedReads"])} 条日志的“读了”没写成链接，降级计数会把用过的文件当成没人用：'
                  + '；'.join(result['unlinkedReads']))
        if result['demotionCandidates']:
            print(f'降级候选（{UNUSED_DAYS} 天没在日志里被引用、也不在 AGENTS 链接里）{len(result["demotionCandidates"])} 个，'
                  '下次升级按进化机制第四节逐个判断：' + '；'.join(result['demotionCandidates']))
        for warning in result['warnings']:
            print('注意：' + warning)
