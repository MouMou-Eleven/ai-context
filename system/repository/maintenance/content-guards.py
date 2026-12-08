"""Content rules that keep the repository maintainable by any AI.

Each rule has one home (see ingestion-workflow.md#一条规则只有一个家默认); these checks
block the most common ways that home gets bypassed.

Red lines are only set by Jianwei (AGENTS.md, step 3). validation-policy.json "redlineBudget"
records, per file, how many red-line marks each file had after the 2026-11-13 review. A file
with more marks than its budget (or a new file with any) is blocked, so a red line cannot be
moved or swapped in silently. Lower a count when red lines are removed; raise it only after
Jianwei confirms a new one.

Retired sayings (system/repository/retired-rules.md) must not come back into rule files: the
current text holds only the new rule, the register keeps the trace, and this check blocks the
detection words of a retired rule from reappearing outside history sections.

AGENTS.md is loaded whole by every tool; Codex stops loading project instructions at 32 KiB,
so the entry is kept under AGENTS_MAX_BYTES.
"""
import re
from collections import defaultdict
from itertools import combinations
from pathlib import Path

BRAIN_LINE_LIMIT = 220
AGENTS_CELL_LIMIT = 130
# Always-read layer budget (evolution.md 四 · 常读、按需、冷存三层), set by Jianwei 2026-12-01.
# Well under Codex's 32 KiB read limit; adding text means merging or moving older text out first.
AGENTS_MAX_BYTES = 24000
# Usage-log row cap (Jianwei 2026-12-08 approved 2026-12-09): one row is a pointer, not a report.
# 2026-12-08 的日志 130 KB、单行最大 12.8 KB，全在一个月之内，按月归档减不下去，只能卡单行长度。
# 2000 字节：现有行中位数约 1180，链接必写之后的中位数约 1560；再紧会天天拦正常记录。
USAGE_ROW_MAX_BYTES = 2000
USAGE_ROW_CAP_START = '2026-12-09'
RETIRED = 'system/repository/retired-rules.md'
RETIRED_EXEMPT = {RETIRED, 'system/repository/observations.md', 'system/repository/observations-archive.md', 'system/repository/usage-log.md',
                  'system/repository/usage-log-archive.md', 'system/repository/upgrade-history.md',
                  'system/repository/evolution.md'}
HISTORY_HEADING = re.compile(r'^## .*(来源|来历|来源与状态|修订记录)\s*$')
# Words just before a retired saying that mark it as superseded (而不是 X / 以前的 X / 替换掉错写的 X) ...
SUPERSEDED_BEFORE = re.compile(r'不是|不再|不要求|不用|替换掉|以前的|错写的|退役的|旧的')
# ... or just after it (X 已被取代 / X 已经拆进对照表).
SUPERSEDED_AFTER = re.compile(r'^[”」』"]?(已被|已经被|被)?(取代|退役|废弃|拆进|并进|并入|改掉|改成|替换)|^[”」』"]?已经?(拆进|并进|并入|退役|取消|改掉)')
SUPERSEDED_AFTER_NEAR = re.compile(r'被纠正|被推翻|被取代|已退役')
NEARBY = 6
SIMILARITY_LIMIT = 0.6
MIN_PARAGRAPH_HANZI = 50
POLICY = Path(__file__).with_name('validation-policy.json')

LOCAL_PATH = re.compile(r'(?<![\w/.])(?:[A-Za-z]:[\\/][^\s`)|，。]*|/c/Users/[^\s`)|，。]*|~/[^\s`)|，。]*)')
GENERATED = re.compile(r'<!-- generated[^>]*start -->[\s\S]*?<!-- generated[^>]*end -->')
FENCE = re.compile(r'```[\s\S]*?```')
LINK = re.compile(r'\[([^\]]*)\]\([^)]*\)')
HANZI = re.compile(r'[一-鿿]')
REDLINE_MARK = re.compile(r'（红线|\*\*红线|红线\*\*|\| 红线 \||^#+ .*红线', re.M)


def visible(text):
    """What a reader sees: link targets, emphasis and code ticks removed."""
    return re.sub(r'[*`]', '', LINK.sub(r'\1', text)).strip()


def prose(text):
    return FENCE.sub('', GENERATED.sub('', text))


def is_case(name):
    return Path(name).name.startswith('case-')


def vendored(name):
    return any(part in ('source', 'skill', 'revisions') for part in Path(name).parts)


def rule_layer(name):
    if not name.endswith('.md') or vendored(name) or is_case(name):
        return False
    if name == 'AGENTS.md' or name.startswith('brain/') or name.startswith('work/domains/'):
        return True
    return name.startswith('system/') and not name.startswith(('system/repository/navigation/', 'system/repository/maintenance/'))


def redline_marks(text):
    return len(REDLINE_MARK.findall(prose(text)))


def redline_scope(name):
    """Every Markdown file a reader may take a rule from: methods, cases, projects, entries."""
    return (name.endswith('.md') and not vendored(name)
            and not name.startswith(('system/repository/navigation/', 'system/repository/maintenance/')))


def redline_budget():
    import json
    return json.loads(POLICY.read_text(encoding='utf-8')).get('redlineBudget', {})


ON_DEMAND_MARK = '按需搜'
ON_DEMAND_PER_DAY = 5


def on_demand_registry():
    """{path: entry} of validation-policy.json onDemandFiles: files moved from required to on-demand."""
    import json
    entries = json.loads(POLICY.read_text(encoding='utf-8')).get('onDemandFiles', [])
    return {entry.get('path'): entry for entry in entries if isinstance(entry, dict)}


def added_on_demand_dates(root):
    """{path: day it was really registered}: the git day of its last add, or today for entries not committed yet.
    None when git is not available (staged snapshot, tests): then only the typed dates are checked."""
    import sys
    from datetime import date
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    from context_common import on_demand_added_dates
    return on_demand_added_dates(root), date.today().isoformat()


def on_demand_errors(root, files, registry):
    """Marking a file 按需搜 takes it out of the demotion count, so it must be a visible, dated decision:
    registered with since and reason (2026-12-01 review: otherwise 131 candidates get the mark in bulk)."""
    errors = []
    for name in files:
        if not name.endswith('.md') or not name.startswith(('work/domains/', 'system/expression/')) or vendored(name):
            continue
        path = Path(root) / name
        if not path.is_file():
            continue
        head = ''.join(path.read_text(encoding='utf-8', errors='replace').splitlines(keepends=True)[:5])
        if ON_DEMAND_MARK in head and name not in registry:
            errors.append(f'{name} 开头写了“{ON_DEMAND_MARK}”但没在 validation-policy.json 的 onDemandFiles 登记（path、since、reason）：标按需是升级时逐个做的决定，不能批量加')
    per_day = {}
    for entry in registry.values():
        per_day[entry.get('since')] = per_day.get(entry.get('since'), 0) + 1
    for day, count in sorted(per_day.items(), key=lambda item: str(item[0])):
        if count > ON_DEMAND_PER_DAY:
            errors.append(f'onDemandFiles 在 {day} 登记了 {count} 个（每天最多 {ON_DEMAND_PER_DAY} 个）：标按需要逐个判断，不能批量')
    # The typed date can be spread out, and one day can have several commits: count by the day each entry
    # really reached git (today for the ones in this commit).
    added, today = added_on_demand_dates(root)
    if added is not None:
        real_day = {}
        for name in registry:
            day = added.get(name, today)
            real_day[day] = real_day.get(day, 0) + 1
        for day, count in sorted(real_day.items()):
            if count > ON_DEMAND_PER_DAY:
                errors.append(f'{day} 实际新登记了 {count} 个按需文件（含当天几次提交，每天最多 {ON_DEMAND_PER_DAY} 个）：标按需要逐个判断，不能批量')
    for name, entry in sorted(registry.items()):
        if not name or not entry.get('since') or not entry.get('reason'):
            errors.append(f'onDemandFiles 每一项要写 path、since（日期）、reason: {name}')
            continue
        path = Path(root) / name
        if not path.is_file():
            errors.append(f'onDemandFiles 登记的文件不存在（删了或改名后同步改登记）: {name}')
            continue
        head = ''.join(path.read_text(encoding='utf-8', errors='replace').splitlines(keepends=True)[:5])
        if ON_DEMAND_MARK not in head:
            errors.append(f'{name} 登记成按需，但开头五行没写“{ON_DEMAND_MARK}”和怎么查')
    return errors


ROW_BUDGET_ACCEPTED_MAX = 3
ROW_BUDGET_ACCEPTED_CAP = 100000


def row_budget_accepted_errors(root):
    """rowBudgetAccepted silences the 80 KB reminder for a row judged at an upgrade, so it must stay a visible,
    narrow decision: whole fields, one AGENTS row per entry, few entries, and a ceiling."""
    import json
    errors = []
    entries = json.loads(POLICY.read_text(encoding='utf-8')).get('rowBudgetAccepted', [])
    if len(entries) > ROW_BUDGET_ACCEPTED_MAX:
        errors.append(f'rowBudgetAccepted 有 {len(entries)} 行（最多 {ROW_BUDGET_ACCEPTED_MAX} 行）：先按整段搬出减负，确实拆不动的才登记')
    agents = Path(root) / 'AGENTS.md'
    rows = [line.strip('|').split('|')[0].strip() for line in agents.read_text(encoding='utf-8').splitlines()
            if line.startswith('| ') and '](' in line] if agents.is_file() else []
    for entry in entries:
        if not isinstance(entry, dict) or not all(entry.get(k) for k in ('row', 'maxBytes', 'since', 'reason')):
            errors.append(f'rowBudgetAccepted 每一项要写 row、maxBytes、since、reason: {entry}')
            continue
        if not re.fullmatch(r'\d{4}-\d{2}-\d{2}', str(entry['since'])):
            errors.append(f'rowBudgetAccepted 的 since 要写成 YYYY-MM-DD: {entry["row"]}')
        if not isinstance(entry['maxBytes'], int) or entry['maxBytes'] > ROW_BUDGET_ACCEPTED_CAP:
            errors.append(f'rowBudgetAccepted 的 maxBytes 要写判断当时的实际字节数，不超过 {ROW_BUDGET_ACCEPTED_CAP}: {entry["row"]}')
        matched = [row for row in rows if row.startswith(entry['row'])]
        if len(matched) != 1:
            errors.append(f'rowBudgetAccepted 的 row 要正好对上 AGENTS 任务表的一行（现在对上 {len(matched)} 行）: {entry["row"]}')
    return errors


def redline_counts(root, files):
    root = Path(root)
    counts = {}
    for name in files:
        if redline_scope(name):
            n = redline_marks((root / name).read_text(encoding='utf-8', errors='replace'))
            if n:
                counts[name] = n
    return counts


def local_paths(text):
    return LOCAL_PATH.findall(prose(text))


def long_brain_lines(text):
    return [(n, len(visible(line))) for n, line in enumerate(text.splitlines(), 1) if len(visible(line)) > BRAIN_LINE_LIMIT]


def long_agents_cells(text):
    found = []
    for n, line in enumerate(text.splitlines(), 1):
        if line.startswith('|') and not set(line) <= set('|-: '):
            for cell in line.strip().strip('|').split('|'):
                if len(visible(cell)) > AGENTS_CELL_LIMIT:
                    found.append((n, len(visible(cell))))
    return found


def long_usage_rows(text):
    """Log rows from the 2026-12-09 cap on: the row is a pointer, not a report (Jianwei 2026-12-08)."""
    found = []
    for n, line in enumerate(text.splitlines(), 1):
        if not line.startswith('| 20') or line[2:12] < USAGE_ROW_CAP_START:
            continue
        size = len(line.encode('utf-8'))
        if size > USAGE_ROW_MAX_BYTES:
            found.append((n, size))
    return found


def paragraphs(text):
    for block in re.split(r'\n\s*\n|\n(?=[-|*>]|\d+\.)', LINK.sub(r'\1', prose(text))):
        hanzi = ''.join(HANZI.findall(block))
        if len(hanzi) >= MIN_PARAGRAPH_HANZI:
            yield block.strip(), {hanzi[i:i + 4] for i in range(len(hanzi) - 3)}


def similar_paragraphs(texts):
    """texts: {name: text}. Returns (similarity, name_a, name_b, excerpt) across different files."""
    items = [(name, block, shingles) for name, text in texts.items() for block, shingles in paragraphs(text)]
    index = defaultdict(list)
    for i, (_, _, shingles) in enumerate(items):
        for s in shingles:
            index[s].append(i)
    shared = defaultdict(int)
    for members in index.values():
        if len(members) <= 40:
            for a, b in combinations(members, 2):
                if items[a][0] != items[b][0]:
                    shared[(a, b)] += 1
    found = []
    for (a, b), count in shared.items():
        score = count / min(len(items[a][2]), len(items[b][2]))
        if score >= SIMILARITY_LIMIT:
            found.append((round(score, 2), items[a][0], items[b][0], items[a][1][:40].replace('\n', ' ')))
    return sorted(found, reverse=True)


def retired_terms(text):
    """{detection word: old saying} from the 退役表 in retired-rules.md."""
    terms, in_table = {}, False
    for line in text.splitlines():
        if line.startswith('## '):
            in_table = line.strip() == '## 退役表'
            continue
        if not in_table or not line.startswith('|') or set(line) <= set('|-: '):
            continue
        cells = [cell.strip() for cell in line.strip().strip('|').split('|')]
        # A row Jianwei took back (退役日期 cell notes 要回) no longer blocks its words.
        if len(cells) >= 3 and cells[0] != '退役日期' and '要回' not in cells[0]:
            for word in re.findall(r'`([^`]+)`', cells[2]):
                terms[word] = cells[1][:30]
    return terms


def retired_hits(text, terms):
    """Uses of a retired saying outside a level-2 history section (来源 / 来历 …, until the next
    level-2 heading). A use is allowed only when the words right around it say it was superseded."""
    hits, exempt = [], False
    for line in prose(text).splitlines():
        if line.startswith('## '):
            exempt = bool(HISTORY_HEADING.match(line))
            continue
        if exempt or line.startswith('#'):
            continue
        for word, old in terms.items():
            start = line.find(word)
            while start != -1:
                before = line[max(0, start - NEARBY):start]
                after = line[start + len(word):start + len(word) + NEARBY]
                if not (SUPERSEDED_BEFORE.search(before) or SUPERSEDED_AFTER.search(after)
                        or SUPERSEDED_AFTER_NEAR.search(after)):
                    hits.append((word, old))
                    break
                start = line.find(word, start + 1)
    return hits


def check(root, files, budget=None):
    root = Path(root)
    budget = redline_budget() if budget is None else budget
    errors = []
    texts = {}
    for name in files:
        if not name.endswith('.md'):
            continue
        text = (root / name).read_text(encoding='utf-8', errors='replace')
        if name.startswith('work/domains/') and not is_case(name) and not vendored(name):
            for hit in local_paths(text)[:3]:
                errors.append(f'本机路径写进了领域方法，应移到案例或项目: {name}: {hit}')
        if name.startswith('brain/'):
            for line, length in long_brain_lines(text):
                errors.append(f'大脑条目过长（{length}字>{BRAIN_LINE_LIMIT}），只留原则并链接执行细节: {name}:{line}')
        if name == 'AGENTS.md':
            size = len(text.encode('utf-8'))
            if size > AGENTS_MAX_BYTES:
                errors.append(f'AGENTS.md 有 {size} 字节，超过常读层上限 {AGENTS_MAX_BYTES}（建委 2026-12-01 定）：把一整段只有某类任务才用得上的内容原样搬进它所属的文件、入口留一句加链接；不许把句子改短腾地方，搬完跑一次 route-eval 抽测')
            for line, length in long_agents_cells(text):
                errors.append(f'AGENTS任务表单元格过长（{length}字>{AGENTS_CELL_LIMIT}），细则放进链接的入口: AGENTS.md:{line}')
        if name == 'system/repository/usage-log.md':
            for line, size in long_usage_rows(text):
                errors.append(f'使用日志一行 {size} 字节，超过 {USAGE_ROW_MAX_BYTES} 上限：说明只留一句结论，长过程写进项目页再链接过来: usage-log.md:{line}')
        if rule_layer(name):
            texts[name] = text
    register = root / RETIRED
    terms = retired_terms(register.read_text(encoding='utf-8')) if register.is_file() else {}
    for name, text in sorted(texts.items()):
        if name in RETIRED_EXEMPT:
            continue
        for word, old in retired_hits(text, terms):
            errors.append(f'已退役的说法又出现了（“{word}”，旧说法：{old}），正文按退役表里“现在以哪里为准”的写法改: {name}')
    for score, a, b, excerpt in similar_paragraphs(texts):
        errors.append(f'同一规则写在两处（相似度{score}），只保留一处正文、另一处改为链接: {a} <> {b}: {excerpt}')
    errors += on_demand_errors(root, files, on_demand_registry())
    errors += row_budget_accepted_errors(root)
    for name, n in sorted(redline_counts(root, files).items()):
        if n > budget.get(name, 0):
            errors.append(f'红线标记增加（{name}：{budget.get(name, 0)}处→{n}处）：新的红线只有建委能定，AI 写的规则请标默认；建委确认过的新红线，同时改 validation-policy.json 的 redlineBudget')
    return errors
