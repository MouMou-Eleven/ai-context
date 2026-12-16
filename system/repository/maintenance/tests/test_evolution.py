"""The evolution loop (system/repository/evolution.md) must fire on content, not dates,
and new red lines must not slip in without Jianwei."""
import json
import subprocess
import sys
import tempfile
import unittest
from datetime import date as fixed_date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from context_common import MAINTENANCE, ROOT, clean_git_environment, load_module, repo_files

evolution = load_module('evolution-status')
guards = load_module('content-guards')

LOG_HEAD = '''# 仓库使用日志

<!-- last-upgrade: 2026-11-13 -->

## 历次升级

| 日期 | 做了什么 |
|---|---|
| 2026-11-13 | 第八轮整改 |

## 日志

| 日期 | 任务 | 读了 | 结果 | 失败类型 | 涉及规则 | 说明 |
|---|---|---|---|---|---|---|
| 2026-11-13 | 升级当天 | AGENTS | 待反馈 | 待反馈 | — | 不计入 |
'''
OBS_HEAD = '''# 观察记录

## 观察

| 日期 | 项目 | 类别 | 好/不好 | 建委原话 | 对应成品 | 改了什么、改后建委怎么说 | 状态 |
|---|---|---|---|---|---|---|---|
'''
RULE = '[同一画面一份素材只出现一次](../../work/domains/design/video/promo/competition/ae-template-layout.md)'


def row(date, kind='无', rule='—'):
    return f'| {date} | 某单 | ae-template-layout | 返工 1 轮 | {kind} | {rule} | 原话 |\n'


def obs(date, project, category, state='待定'):
    return f'| {date} | {project} | {category} | 不好 | 原话 | 成品 v1 | 改法 | {state} |\n'


class LogComparison(unittest.TestCase):
    # The first data row of LOG_HEAD is a job on the review date.
    head = LOG_HEAD.split('| 2026-11-13 | 升级当天')[0]
    task = row('2026-11-13')

    def check(self, old, new, archived=''):
        original = evolution._log_snapshot(LOG_HEAD + old, self.head)
        current = evolution._log_snapshot(LOG_HEAD + new, self.head + archived)
        return evolution._log_delta(original, current)

    def test_same_day_and_identical_rows(self):
        data = self.check(self.task, self.task * 3)
        self.assertEqual((data['unchangedRecent'], data['recentCandidates']), (2, 2))

    def test_archive_is_not_a_new_entry(self):
        data = self.check(self.task, '', self.task)
        self.assertEqual((data['recentCandidates'], data['removedOrEdited']), (0, 0))

    def test_rename_and_old_feedback_need_review(self):
        previous = row('2026-11-09')
        data = self.check(previous + self.task, previous.replace('原话', '补反馈') + self.task.replace('某单', '另一个名字'))
        self.assertEqual((data['olderChanges'], data['removedOrEdited'], data['recentCandidates']), (1, 2, 1))

    def test_bad_base_never_returns_zero(self):
        with tempfile.TemporaryDirectory() as tmp:
            for revision in ('HEAD', '0000000'):
                self.assertIn('unavailable', evolution.compare_logs(tmp, revision))
        for log in ('', LOG_HEAD.replace('11-13', '11-99'), LOG_HEAD + '| 2026-11-14 | 缺列 |',
                    LOG_HEAD.replace('日期 | 任务', '日期'), LOG_HEAD.replace('不计入 |', '').rstrip(),
                    LOG_HEAD.replace('|---|---|---|---|---|---|---|', '|---|---|')):
            with self.assertRaises(ValueError):
                evolution._log_snapshot(log, self.head)
        with self.assertRaises(ValueError):
            evolution._log_delta(('2026-11-12', {}), ('2026-11-13', {}))


class Evolution(unittest.TestCase):
    def status(self, log_rows='', obs_rows=''):
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp) / 'system/repository'
            base.mkdir(parents=True)
            (base / 'usage-log.md').write_text(LOG_HEAD + log_rows, encoding='utf-8')
            (base / 'observations.md').write_text(OBS_HEAD + obs_rows, encoding='utf-8')
            # A fixed day: the stale-observation and monthly-archive checks count days back from today.
            return evolution.status(tmp, today=fixed_date(2026, 12, 1))

    def test_old_pending_observation_makes_upgrade_due(self):
        fresh = self.status(obs_rows=obs('2026-11-14', '甲项目', '画面饱满'))
        self.assertFalse(fresh['due'])
        stale = self.status(obs_rows=obs('2026-10-30', '甲项目', '画面饱满') + obs('2026-10-20', '乙项目', '字的取舍', '已晋升 → 链接'))
        self.assertTrue(stale['due'])
        self.assertIn('1 条“待定”超过 30 天', stale['reasons'][0])
        self.assertIn('2026-10-30', stale['reasons'][0])
        # 升级时复核过、仍等第二单的行，从复核那天重新计时
        kept = self.status(obs_rows=obs('2026-10-30', '甲项目', '画面饱满', '待定（复核 2026-11-20：单例，等第二单）'))
        self.assertFalse(kept['due'])
        self.assertTrue(self.status(obs_rows=obs('2026-10-30', '甲项目', '画面饱满', '待定（复核 2026-10-31：单例）'))['due'])

    def test_monthly_archive_reminder_is_not_an_upgrade(self):
        rows = (row('2026-11-20') + row('2026-11-20', '待反馈') + row('2026-10-20', '待反馈')
                + row('2026-10-21', 'B', RULE) + row('2026-10-22', '待核') + row('2026-10-23', 'N/A') + row('2026-12-01'))
        result = self.status(rows)
        # 上月“无”、一个月没回音的待反馈要剪；等升级判的待核、B 和本月的行不剪
        self.assertEqual(len(result['archiveWaiting']), 2)
        self.assertFalse(result['due'])
        self.assertIn('按月归档', evolution.reminder(result))
        self.assertNotIn('该升级', evolution.reminder(result))
        self.assertEqual(self.status(row('2026-12-01'))['archiveWaiting'], [])

    def test_quiet_after_upgrade(self):
        result = self.status(row('2026-11-14'), obs('2026-11-14', '甲项目', '画面饱满'))
        self.assertFalse(result['due'])
        self.assertEqual(result['entriesSinceUpgrade'], 2)

    def test_unhandled_rows_from_before_the_upgrade_still_count(self):
        result = self.status(row('2026-11-01', 'B', RULE) + row('2026-11-20', 'B', RULE))
        self.assertTrue(any('B 类' in r for r in result['reasons']))
        self.assertEqual(result['entriesSinceUpgrade'], 2)  # 2026-11-20 and the upgrade-day row

    def test_routine_review_counts_only_since_the_upgrade(self):
        old = ''.join(row(f'2026-10-{d:02d}') for d in range(1, 21))
        self.assertFalse(self.status(old)['due'])

    def test_failure_type_letters_must_stand_alone(self):
        result = self.status(row('2026-11-20', 'N/A') + row('2026-11-21', 'NA'))
        self.assertFalse(result['due'])
        self.assertFalse(self.status(row('2026-11-20', 'N/A') + row('2026-11-21', 'n/a'))['due'])

    def test_denied_failure_types_are_not_counted(self):
        rows = (row('2026-11-20', '用户返工 0 轮，无 A/B 类。C：未达标') + row('2026-11-21', 'A/B/C 无。独审未执行')
                + row('2026-11-22', '无A类'))
        result = self.status(rows)
        self.assertFalse(any('A 类' in r for r in result['reasons']))
        self.assertTrue(any('A 类' in r for r in self.status(row('2026-11-20', 'A') + row('2026-11-21', 'A、B'))['reasons']))
        self.assertFalse(self.status(row('2026-11-20', '无 A/B') + row('2026-11-21', '无 A/B。'))['due'])
        # A single letter followed by an unrelated 无 is still a real type.
        kept = self.status(row('2026-11-20', 'A无误读；B', RULE) + row('2026-11-21', 'A；B 无独审', RULE))
        self.assertTrue(any('A 类' in r for r in kept['reasons']))
        self.assertTrue(any('B 类' in r for r in kept['reasons']))
        self.assertTrue(any('B 类' in r for r in self.status(row('2026-11-20', 'C无法达标；B', RULE) + row('2026-11-21', 'B', RULE))['reasons']))

    def test_mixed_rules_are_attributed_not_multiplied(self):
        other = '[乙](other.md#section)'
        first = row('2026-11-20', 'A/B', f'A: {RULE}；B：{other}')
        second = row('2026-11-21', 'B', RULE)
        self.assertFalse(self.status(first + second)['due'])
        got = self.status(first + second + row('2026-11-22', 'B', other))
        self.assertEqual(len(got['reasons']), 1)
        self.assertIn('other.md#section', got['reasons'][0])
        # Two rules under a single failure type are both counted.
        self.assertTrue(self.status(row('2026-11-20', 'B', RULE + '、' + other) + second)['due'])

    def test_pending_links_are_not_attributed_to_a_previous_verdict(self):
        other = '[乙](other.md#section)'
        for pending in ('待核', '待反馈'):
            with self.subTest(pending=pending):
                kind = 'B；' + pending
                first = row('2026-11-20', kind, f'B: {RULE}；{pending}：{other}')
                second = row('2026-11-21', 'B', other)
                self.assertFalse(self.status(first + second)['due'])
                result = self.status(first + row('2026-11-21', 'B', RULE))
                self.assertTrue(result['due'])
                self.assertEqual(result['unmappedRules'], [])
                unclear = row('2026-11-20', kind, RULE + '、' + other)
                result = self.status(unclear + second)
                self.assertFalse(result['due'])
                self.assertEqual(result['unmappedRules'], ['2026-11-20 某单'])

    def test_mixed_misfit_and_b_have_independent_thresholds(self):
        other = '[乙](other.md)'
        first = row('2026-11-20', 'B、C-场合', f'C-场合: {other}; B: {RULE}、{RULE}')
        crossed = row('2026-11-21', 'C-场合', RULE) + row('2026-11-22', 'B', other)
        self.assertFalse(self.status(first + crossed)['due'])
        result = self.status(first + row('2026-11-23', 'B/C-场合', f'B/C-场合: {other}'))
        self.assertEqual(len(result['reasons']), 1)
        self.assertIn('用错场合', result['reasons'][0])

    def test_unattributed_failures_warn_instead_of_guessing(self):
        for links in (RULE + '、[乙](b.md)', 'A: ' + RULE, 'A: ' + RULE + '；[乙](b.md)'):
            with self.subTest(links=links):
                first = row('2026-11-20', 'A/B', links)
                result = self.status(first + row('2026-11-21', 'B', RULE))
                self.assertFalse(result['due'])
                self.assertEqual(result['unmappedRules'], ['2026-11-20 某单'])
                self.assertTrue(self.status(first + row('2026-11-21', 'A'))['due'])

    def test_pending_denied_and_explanations_dont_become_verdicts(self):
        for kind in ('待核（A/B）', '无 A/B（已确认）', 'A/B 待核', '无 C-场合', '待反馈：待核 B'):
            self.assertFalse(evolution.failure_types(kind), kind)
        self.assertEqual(evolution.failure_types('无 A/B 类。C：未达标，B 是备选'), {'C'})
        self.assertEqual(evolution.failure_types('B 无独审；待反馈'), {'B'})
        self.assertEqual(evolution.failure_types('B 无 独审；待反馈'), {'B'})

    def test_last_delivery_ages_archive_but_does_not_add_a_new_job(self):
        def revised(day, kind='待反馈'):
            return row('2026-10-11', kind).replace('返工 1 轮', '返工 1 轮；最近更新 ' + day)
        result = self.status(revised('2026-11-30'))
        self.assertEqual(result['entriesSinceUpgrade'], 1)
        self.assertEqual(result['archiveWaiting'], [])
        self.assertFalse(self.status(revised('2026-11-01'))['archiveWaiting'])  # exactly 30 days
        self.assertEqual(len(self.status(revised('2026-10-31'))['archiveWaiting']), 1)
        self.assertFalse(self.status(revised('2026-12-01', '无'))['archiveWaiting'])
        self.assertFalse(self.status(revised('2026-10-31', '待核'))['archiveWaiting'])

    def test_bad_revision_date_never_advances_archive(self):
        for stamp in ('2026-10-10', '2026-11-31', '2026-12-02', '2026-11', '2026-10-13；最近更新 2026-10-15'):
            with self.subTest(stamp=stamp):
                result = self.status(row('2026-10-11').replace('返工 1 轮', '最近更新 ' + stamp))
                self.assertFalse(result['archiveWaiting'])
                self.assertTrue(any('最近更新日期' in w for w in result['warnings']))

    def test_same_link_twice_in_one_row_counts_once(self):
        self.assertFalse(self.status(row('2026-11-20', 'B', RULE + '、' + RULE))['due'])

    def test_malformed_dates_are_reported(self):
        result = self.status(row('2026-11-3', 'A') + row('2026-11-04', 'A'))
        self.assertFalse(result['due'])
        self.assertTrue(result['warnings'])

    def test_twenty_entries_trigger_routine_review(self):
        self.assertFalse(self.status(''.join(row(f'2026-12-{d:02d}') for d in range(1, 19)))['due'])
        result = self.status(''.join(row(f'2026-12-{d:02d}') for d in range(1, 20)))  # + upgrade-day row = 20
        self.assertTrue(result['due'])
        self.assertIn('20 条使用日志', result['reasons'][0])

    def test_same_rule_broken_twice_after_reading(self):
        result = self.status(row('2026-11-20', 'B', RULE) + row('2026-11-25', 'B、C', RULE))
        self.assertTrue(result['due'])
        self.assertTrue(any('ae-template-layout.md' in r and 'B 类' in r for r in result['reasons']))

    def test_one_b_is_not_enough(self):
        self.assertFalse(self.status(row('2026-11-20', 'B', RULE))['due'])

    def test_two_missed_reads(self):
        result = self.status(row('2026-11-20', 'A') + row('2026-11-21', 'A'))
        self.assertTrue(any('A 类' in r for r in result['reasons']))

    def test_same_category_in_two_projects(self):
        result = self.status(obs_rows=obs('2026-11-14', '甲项目', '画面饱满') + obs('2026-11-20', '乙项目', '画面饱满'))
        self.assertTrue(result['due'])
        self.assertIn('画面饱满', result['reasons'][0])

    def test_same_project_twice_or_handled_rows_do_not_promote(self):
        same = obs('2026-11-14', '甲项目', '节奏') + obs('2026-11-15', '甲项目', '节奏')
        handled = obs('2026-11-14', '甲项目', '配色') + obs('2026-11-20', '乙项目', '配色', '已晋升 → 链接')
        self.assertFalse(self.status(obs_rows=same + handled)['due'])

    def test_rows_above_the_separator_are_reported(self):
        header = '| 日期 | 任务 | 读了 | 结果 | 失败类型 | 涉及规则 | 说明 |\n'
        head = LOG_HEAD.replace(header, header + row('2026-11-20', 'A'))
        self.assertEqual(evolution.misplaced_rows(head, '日志'), 1)
        self.assertEqual(evolution.misplaced_rows(LOG_HEAD, '日志'), 0)

    def test_b_without_rule_link_is_listed(self):
        result = self.status(row('2026-11-20', 'B') + row('2026-11-21', 'B', RULE))
        self.assertEqual(len(result['unlinkedB']), 1)
        self.assertFalse(result['due'])

    def test_disputed_observation_needs_jianwei(self):
        result = self.status(obs_rows=obs('2026-11-21', '甲项目', '提示词框架', '冲突待定：和[某规则](x.md)打架'))
        self.assertFalse(result['due'])  # 等建委回答一个问题，不是升级仓库
        self.assertTrue(any('甲项目' in d for d in result['disputed']))
        self.assertIn('等建委定', evolution.reminder(result))
        self.assertNotIn('该升级', evolution.reminder(result))

    def test_byte_warnings_use_exact_thresholds(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            base = root / 'system/repository'
            base.mkdir(parents=True)
            (base / 'usage-log.md').write_text(LOG_HEAD, encoding='utf-8')
            (base / 'observations.md').write_text(OBS_HEAD, encoding='utf-8')
            (root / 'AGENTS.md').write_text('| 某任务（ | [方法](big.md) |', encoding='utf-8')
            for extra in (0, 1):
                (root / 'big.md').write_bytes(b'x' * (80000 + extra))
                (base / 'upgrade-history.md').write_bytes(b'x' * (40000 + extra))
                text = subprocess.check_output([sys.executable, '-B', str(ROOT / MAINTENANCE / 'evolution-status.py'),
                                                '--root', tmp, '--today', '2026-12-01'], encoding='utf-8')
                if extra:
                    self.assertIn('某任务（80,001 字节）', text)
                    self.assertIn('40,001 字节，超过 40,000 字节', text)
                else:
                    self.assertNotIn('必读太重', text)
                    self.assertNotIn('历次升级已有', text)

    def test_hook_is_silent_when_not_due_and_valid_json_when_due(self):
        script = ROOT / MAINTENANCE / 'evolution-status.py'
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp) / 'system/repository'
            base.mkdir(parents=True)
            (base / 'usage-log.md').write_text(LOG_HEAD, encoding='utf-8')
            (base / 'observations.md').write_text(OBS_HEAD, encoding='utf-8')
            quiet = subprocess.run([sys.executable, '-B', str(script), '--hook', '--root', tmp, '--today', '2026-12-01'],
                                   capture_output=True, text=True, encoding='utf-8')
            self.assertEqual((quiet.returncode, quiet.stdout), (0, ''))
            (base / 'usage-log.md').write_text(LOG_HEAD + row('2026-11-20', 'A') + row('2026-11-21', 'A'), encoding='utf-8')
            due = subprocess.run([sys.executable, '-B', str(script), '--hook', '--root', tmp, '--today', '2026-12-01'],
                                 capture_output=True, text=True, encoding='utf-8')
            payload = json.loads(due.stdout)
            self.assertEqual(payload['hookSpecificOutput']['hookEventName'], 'SessionStart')
            self.assertIn('仓库该升级了', payload['hookSpecificOutput']['additionalContext'])
            (base / 'usage-log.md').write_text(LOG_HEAD + row('2026-10-20'), encoding='utf-8')
            chore = subprocess.run([sys.executable, '-B', str(script), '--hook', '--root', tmp, '--today', '2026-12-01'],
                                   capture_output=True, text=True, encoding='utf-8')
            context = json.loads(chore.stdout)['hookSpecificOutput']['additionalContext']
            self.assertIn('按月归档', context)
            self.assertNotIn('该升级', context)

    def test_review_day_rolls_over_at_beijing_midnight(self):
        from datetime import datetime, timezone
        from unittest.mock import patch

        with tempfile.TemporaryDirectory() as tmp, patch.object(evolution, 'datetime') as clock:
            log = Path(tmp) / evolution.LOG
            log.parent.mkdir(parents=True)
            log.write_text(LOG_HEAD, encoding='utf-8')
            for hour, minute, expected in [(15, 59, '未知'), (16, 0, '2026-11-13')]:
                instant = datetime(2026, 11, 12, hour, minute, tzinfo=timezone.utc)
                clock.now.side_effect = instant.astimezone
                self.assertEqual(evolution.status(Path(tmp))['lastUpgrade'], expected)
            self.assertEqual(evolution.status(Path(tmp), today=fixed_date(2026, 11, 12))['lastUpgrade'], '未知')

    def test_real_log_and_observations_parse(self):
        result = evolution.status(ROOT)
        self.assertRegex(result['lastUpgrade'], r'^\d{4}-\d{2}-\d{2}$')
        self.assertNotEqual(result['lastUpgrade'], '0000-00-00')
        self.assertGreater(result['entries'], 0, '使用日志的“## 日志”表没解析出行，标题或表格格式可能改坏了')
        self.assertEqual(result['warnings'], [])
        observed = evolution.table_rows((ROOT / evolution.OBSERVATIONS).read_text(encoding='utf-8'), '观察')
        self.assertTrue(observed and all(len(cells) == 8 for cells in observed), '观察表没解析出 8 列的行')

    def test_agents_links_the_loop(self):
        agents = (ROOT / 'AGENTS.md').read_text(encoding='utf-8')
        for target in ('system/repository/evolution.md', 'system/repository/usage-log.md',
                       'system/repository/observations.md', 'evolution-status.py'):
            self.assertIn(target, agents)


class Demotion(unittest.TestCase):
    """evolution.md 四 · 常读、按需、冷存三层: candidates are listed, never acted on automatically."""
    USED = 'work/domains/x/used.md'
    IDLE = 'work/domains/y/idle.md'
    REQUIRED = 'work/domains/z/required.md'
    SEASONAL = 'work/domains/design/video/promo/competition/contest-rule.md'

    def status(self, log_rows, archive_rows='', today='2027-03-15', idle_text='# x\n', on_demand=None,
               extra_files=None, agents=None, busy=30):
        # `busy` tasks in January worked in the idle file's area and the contest file's area without reading them:
        # without such tasks an area is only having a quiet season, and nothing in it is idle.
        from datetime import date
        for n in range(busy):
            day = f'2027-01-{n % 28 + 1:02d}'
            archive_rows += self.read_row(day, 'work/domains/y/sibling.md') + self.read_row(day, 'work/domains/design/video/sibling.md')
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            base = root / 'system/repository'
            (base / 'maintenance').mkdir(parents=True)
            # The January area tasks were handled at an upgrade on 01-31, so they do not make a routine review due.
            (base / 'usage-log.md').write_text(LOG_HEAD.replace('2026-11-13', '2027-01-31', 1) + log_rows, encoding='utf-8')
            archive_head = ('# 归档\n\n## 日志\n\n| 日期 | 任务 | 读了 | 结果 | 失败类型 | 涉及规则 | 说明 |\n'
                            '|---|---|---|---|---|---|---|\n')
            (base / 'usage-log-archive.md').write_text(archive_head + archive_rows, encoding='utf-8')
            (base / 'observations.md').write_text(OBS_HEAD, encoding='utf-8')
            (base / 'maintenance/validation-policy.json').write_text(
                json.dumps({'onDemandFiles': on_demand or []}, ensure_ascii=False), encoding='utf-8')
            files = {self.USED: '# x\n', self.IDLE: idle_text, self.REQUIRED: '# x\n', 'work/domains/x/README.md': '# x\n',
                     'work/domains/x/case-a.md': '# x\n', 'brain/thinking.md': '# x\n', self.SEASONAL: '# x\n'}
            files.update(extra_files or {})
            for rel, text in files.items():
                (root / rel).parent.mkdir(parents=True, exist_ok=True)
                (root / rel).write_text(text, encoding='utf-8')
            (root / 'AGENTS.md').write_text(agents or f'[必读]({self.REQUIRED})\n', encoding='utf-8')
            return evolution.status(tmp, today=date.fromisoformat(today))

    def read_row(self, day, target, kind='无', rule='—'):
        return f'| {day} | 某单 | [方法](../../{target}) | 一次过 | {kind} | {rule} | 说明 |\n'

    def test_no_candidates_before_three_months_of_links(self):
        self.assertEqual(self.status(self.read_row('2026-12-02', self.USED), today='2027-02-27')['demotionCandidates'], [])

    def test_unused_file_is_a_candidate_but_never_makes_upgrade_due(self):
        result = self.status(self.read_row('2027-02-01', self.USED))
        self.assertEqual(result['demotionCandidates'], [self.IDLE])
        self.assertFalse(result['due'])

    def test_revisions_protect_old_links_from_demotion_without_counting_more_jobs(self):
        old = self.read_row('2026-11-11', self.IDLE)
        revised = old.replace('一次过', '返工 1 轮，最近更新 2027-02-11')
        result = self.status(revised)
        self.assertNotIn(self.IDLE, result['demotionCandidates'])
        self.assertEqual(result['entriesSinceUpgrade'], 0)
        self.assertEqual(self.status('', archive_rows=revised)['demotionCandidates'], [])
        self.assertEqual(self.status(revised.replace('02-11', '02-31'))['demotionCandidates'], [])
        self.assertIn(self.IDLE, self.status(revised.replace('2027-02-11', '2026-12-01'))['demotionCandidates'])
        # An old job with a new feedback date cannot be the fifteenth task of the period.
        feedback = revised.replace(self.IDLE, 'work/domains/y/sibling.md')
        self.assertEqual(self.status(feedback, busy=14)['demotionCandidates'], [])

    def test_revision_after_registration_protects_old_links_from_deletion(self):
        entry = {'path': self.IDLE, 'since': '2026-12-01', 'reason': '踩坑全集'}
        old = self.read_row('2026-11-11', self.IDLE)
        kwargs = dict(on_demand=[entry], today='2027-12-01')
        self.assertEqual(len(self.status(old, **kwargs)['deletionCandidates']), 1)
        revised = old.replace('一次过', '返工 1 轮；最近更新 2026-12-01')
        self.assertEqual(self.status(revised, **kwargs)['deletionCandidates'], [])
        self.assertEqual(self.status('', archive_rows=revised, **kwargs)['deletionCandidates'], [])

    def test_a_quiet_area_has_no_candidates(self):
        # Jianwei 2026-12-02: months of development work say nothing about the training files.
        self.assertEqual(self.status(self.read_row('2027-02-01', self.USED), busy=0)['demotionCandidates'], [])
        self.assertEqual(self.status(self.read_row('2027-02-01', self.USED), busy=14)['demotionCandidates'], [])
        self.assertEqual(self.status(self.read_row('2027-02-01', self.USED), busy=15)['demotionCandidates'], [self.IDLE])

    def test_deletion_waits_for_thirty_tasks_in_the_area(self):
        entry = {'path': self.IDLE, 'since': '2026-12-01', 'reason': '踩坑全集'}
        few = self.status(self.read_row('2027-02-01', self.USED), on_demand=[entry], today='2027-12-01', busy=29)
        self.assertEqual(few['deletionCandidates'], [])
        enough = self.status(self.read_row('2027-02-01', self.USED), on_demand=[entry], today='2027-12-01', busy=30)
        self.assertEqual(len(enough['deletionCandidates']), 1)

    def test_deletion_counts_tasks_in_the_files_own_folder(self):
        pit = 'work/domains/y/miaoda/pitfalls.md'
        entry = {'path': pit, 'since': '2026-12-01', 'reason': '踩坑全集'}
        # Thirty jobs in a sibling folder of the same domain never touched this folder: nothing to say about the file.
        elsewhere = ''.join(self.read_row(f'2027-01-{n % 28 + 1:02d}', 'work/domains/y/other/a.md') for n in range(30))
        far = self.status(elsewhere, on_demand=[entry], today='2027-12-01', busy=0, extra_files={pit: '# p\n'})
        self.assertEqual(far['deletionCandidates'], [])
        # The folder README being read does not count as using an on-demand file: those are searched, not read through.
        readme = ''.join(self.read_row(f'2027-01-{n % 28 + 1:02d}', 'work/domains/y/miaoda/README.md') for n in range(30))
        listed = self.status(readme, on_demand=[entry], today='2027-12-01', busy=0,
                             extra_files={pit: '# p\n', 'work/domains/y/miaoda/README.md': '# m\n'})
        self.assertEqual(len(listed['deletionCandidates']), 1)
        self.assertIn('其中 30 单读了文件夹 README', listed['deletionCandidates'][0])

    def test_area_is_the_domain_and_its_first_folder(self):
        # 培训、开发 are whole areas when Jianwei gives a task; 设计 splits into video, graphic (PPT) and common.
        self.assertEqual(evolution.category('work/domains/training/standards/course-design.md'), 'work/domains/training')
        self.assertEqual(evolution.category('work/domains/development/tools/miaoda/pitfalls.md'), 'work/domains/development')
        self.assertEqual(evolution.category('work/domains/design/graphic/ppt/README.md'), 'work/domains/design/graphic')
        self.assertEqual(evolution.category('work/domains/design/video/common/ae/x.md'), 'work/domains/design/video')
        self.assertEqual(evolution.category('work/domains/y/idle.md'), 'work/domains/y')

    def test_brain_and_projects_are_never_candidates(self):
        result = self.status(self.read_row('2027-02-01', self.USED))
        self.assertFalse(any(c.startswith(('brain/', 'work/projects/')) for c in result['demotionCandidates']))

    def test_contest_files_wait_a_year(self):
        # 2026-12-01 review: a once-a-year contest would swing between required and on-demand.
        result = self.status(self.read_row('2027-02-01', self.USED))
        self.assertNotIn(self.SEASONAL, result['demotionCandidates'])
        later = self.status(self.read_row('2027-11-01', self.USED), today='2027-12-15')
        self.assertIn(self.SEASONAL, later['demotionCandidates'])

    def test_a_folder_readme_in_use_keeps_its_files(self):
        readme = 'work/domains/y/README.md'
        result = self.status(self.read_row('2027-02-01', readme), extra_files={readme: '# y\n'})
        self.assertNotIn(self.IDLE, result['demotionCandidates'])
        # A sibling being used does not vouch for the file (2026-12-01 review: too wide).
        sibling = 'work/domains/y/sibling.md'
        result = self.status(self.read_row('2027-02-01', sibling), extra_files={sibling: '# s\n'})
        self.assertIn(self.IDLE, result['demotionCandidates'])

    def test_files_keeping_jianwei_words_are_never_candidates(self):
        result = self.status(self.read_row('2027-02-01', self.USED), idle_text='# x\n\n建委原话：“不要这样”\n')
        self.assertNotIn(self.IDLE, result['demotionCandidates'])
        self.assertTrue(evolution.protected('system/expression/corrections.md'))
        for quoted in ('建委：“这个太乱了”', '建委当时说：“不要隐藏页”', '建委原话见上'):
            self.assertTrue(evolution.JIANWEI_WORDS.search(quoted), quoted)
        self.assertFalse(evolution.JIANWEI_WORDS.search('建委的课件一般 20 页。'))

    def test_registration_date_comes_from_git(self):
        # A since typed years earlier is ignored, and an entry removed and added again counts from the later add.
        import shutil
        if not shutil.which('git'):
            self.skipTest('git not available')
        rel = 'work/a.md'
        with tempfile.TemporaryDirectory() as tmp:
            policy = Path(tmp) / 'system/repository/maintenance/validation-policy.json'
            policy.parent.mkdir(parents=True)
            git_env = clean_git_environment()
            subprocess.run(['git', 'init', '-q', tmp], check=True, env=git_env)

            def commit(day, entries):
                policy.write_text(json.dumps({'onDemandFiles': entries}, indent=2), encoding='utf-8')
                env = dict(git_env, GIT_AUTHOR_DATE=f'{day}T12:00:00', GIT_COMMITTER_DATE=f'{day}T12:00:00')
                subprocess.run(['git', '-C', tmp, 'add', '-A'], check=True, env=git_env)
                subprocess.run(['git', '-C', tmp, '-c', 'user.name=t', '-c', 'user.email=t@t', '-c', 'core.hooksPath=',
                                'commit', '-q', '-m', day], check=True, env=env)

            entry = {'path': rel, 'since': '2020-01-01', 'reason': 'x'}
            commit('2026-03-01', [entry])
            self.assertEqual(evolution.registered_on(tmp, rel, '2020-01-01'), '2026-03-01')
            commit('2026-04-01', [])
            commit('2026-09-01', [entry])
            self.assertEqual(evolution.registered_on(tmp, rel, '2020-01-01'), '2026-09-01')
            # Reordering the list moves lines in the diff but is not a new registration.
            other = {'path': 'work/b.md', 'since': '2026-09-01', 'reason': 'y'}
            commit('2026-09-02', [entry, other])
            commit('2026-10-01', [other, entry])
            commit('2026-10-02', [dict(other, reason='changed'), entry])
            from context_common import on_demand_added_dates
            self.assertEqual(on_demand_added_dates(tmp), {rel: '2026-09-01', 'work/b.md': '2026-09-02'})
            # Without git (staged snapshot) the typed date is all there is.
            self.assertEqual(evolution.registered_on(tmp, rel, '2020-01-01', {}), '2020-01-01')

    def test_archived_rows_still_count_as_use(self):
        result = self.status(self.read_row('2027-02-01', self.USED), archive_rows=self.read_row('2027-01-05', self.IDLE))
        self.assertNotIn(self.IDLE, result['demotionCandidates'])

    def test_use_older_than_the_window_does_not_count(self):
        result = self.status(self.read_row('2027-02-01', self.USED), archive_rows=self.read_row('2026-12-05', self.IDLE))
        self.assertEqual(result['demotionCandidates'], [self.IDLE])

    def test_registered_on_demand_file_is_not_a_demotion_candidate(self):
        entry = {'path': self.IDLE, 'since': '2026-12-01', 'reason': '踩坑全集'}
        result = self.status(self.read_row('2027-02-01', self.USED), on_demand=[entry])
        self.assertEqual(result['demotionCandidates'], [])

    def test_on_demand_file_unused_for_six_months_is_listed_for_deletion(self):
        entry = {'path': self.IDLE, 'since': '2026-12-01', 'reason': '踩坑全集'}
        early = self.status(self.read_row('2027-02-01', self.USED), on_demand=[entry], today='2027-05-01')
        self.assertEqual(early['deletionCandidates'], [])
        due = self.status(self.read_row('2027-02-01', self.USED), on_demand=[entry], today='2027-06-01')
        self.assertEqual(len(due['deletionCandidates']), 1)
        self.assertIn(self.IDLE, due['deletionCandidates'][0])
        self.assertFalse(due['due'], 'deletion candidates wait for Jianwei, they never make an upgrade due')
        used = self.status(self.read_row('2027-03-01', self.IDLE), on_demand=[entry], today='2027-06-01')
        self.assertEqual(used['deletionCandidates'], [])

    def test_protected_files_are_never_listed_for_deletion(self):
        entry = {'path': 'brain/thinking.md', 'since': '2026-12-01', 'reason': 'x'}
        result = self.status('', on_demand=[entry], today='2027-12-01')
        self.assertEqual(result['deletionCandidates'], [])

    def test_single_source_rule_comes_up_for_review(self):
        text = '# 方法\n\n## 某条规则（默认）\n<!-- single-source: 2026-12-01 -->\n做法。\n'
        quiet = self.status('', extra_files={'work/domains/w/rule.md': text}, today='2027-06-15')
        self.assertEqual(len(quiet['singleSourceDue']), 1)
        self.assertIn('work/domains/w/rule.md#某条规则默认', quiet['singleSourceDue'][0])
        cited = self.status(self.read_row('2027-03-01', 'work/domains/w/rule.md#某条规则默认'),
                            extra_files={'work/domains/w/rule.md': text}, today='2027-06-15')
        self.assertEqual(cited['singleSourceDue'], [])

    def test_rule_misfit_twice_makes_upgrade_due(self):
        rule = '[某规则](../../work/domains/x/used.md)'
        once = self.status(self.read_row('2026-12-05', self.USED, 'C-场合', rule))
        self.assertFalse(once['due'])
        twice = self.status(self.read_row('2026-12-05', self.USED, 'C-场合', rule) + self.read_row('2026-12-09', self.USED, 'C-场合', rule))
        self.assertTrue(any('用错场合' in r for r in twice['reasons']), twice['reasons'])

    def test_review_not_run_without_attempts_is_reported(self):
        bare = '| 2026-12-03 | 某单 | [m](../../x.md) | 独立审查没跑成 | 无 | — | 说明 |\n'
        partly = '| 2026-12-04 | 另一单 | [m](../../x.md) | 独立审查没跑成：试了①②，都报 HTTP 400 | 无 | — | 说明 |\n'
        tried = '| 2026-12-05 | 第三单 | [m](../../x.md) | 独立审查没跑成：①新开审查者报 HTTP 400；②做不到：只有这一个客户端；③自己按清单复看 | 无 | — | 说明 |\n'
        result = self.status(bare + partly + tried, today='2026-12-10')
        self.assertEqual(len(result['reviewRetriesUnrecorded']), 2)

    def test_heavy_task_row_is_reported(self):
        big = 'work/domains/z/big.md'
        agents = f'| 某任务 | [大文件]({big}) + [一节](work/domains/z/required.md#一节) |\n'
        result = self.status('', extra_files={big: 'x' * 90000}, agents=agents, today='2026-12-10')
        self.assertEqual(len(result['heavyRows']), 1)
        self.assertIn('某任务', result['heavyRows'][0])
        # A #section link still means reading the whole file (AGENTS: 表里的文件都要读完正文).
        anchored = f'| 另一任务 | [一节]({big}#一节) |\n'
        result = self.status('', extra_files={big: 'x' * 90000}, agents=anchored, today='2026-12-10')
        self.assertEqual(len(result['heavyRows']), 1)

    def test_records_conditional_links_and_accepted_rows_do_not_count(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            for rel in ('system/repository/usage-log.md', 'work/domains/z/big.md', 'work/domains/z/rare.md'):
                (root / rel).parent.mkdir(parents=True, exist_ok=True)
                (root / rel).write_text('x' * 50000, encoding='utf-8')
            policy = root / 'system/repository/maintenance/validation-policy.json'
            policy.parent.mkdir(parents=True, exist_ok=True)
            policy.write_text('{}', encoding='utf-8')

            def heavy(cell):
                (root / 'AGENTS.md').write_text(f'### 第 2 步\n\n| 某任务 | {cell} |\n\n### 第 3 步\n', encoding='utf-8')
                return evolution.heavy_rows(tmp)

            # The usage log is the record an upgrade works through, not a method to keep in mind.
            self.assertEqual(heavy('[方法](work/domains/z/big.md) + [日志](system/repository/usage-log.md)'), [])
            # A file read only for some tasks of the row (加读) is not part of every task's load.
            self.assertEqual(heavy('[方法](work/domains/z/big.md)；讲排错课加读[特定课型](work/domains/z/rare.md)'), [])
            self.assertEqual(len(heavy('[方法](work/domains/z/big.md) + [特定课型](work/domains/z/rare.md)')), 1)
            # Judged at an upgrade and accepted at this size: quiet until it grows past it.
            policy.write_text(json.dumps({'rowBudgetAccepted': [{'row': '某任务', 'maxBytes': 100500, 'since': '2026-12-02',
                                                                  'reason': 'x'}]}), encoding='utf-8')
            self.assertEqual(heavy('[方法](work/domains/z/big.md) + [特定课型](work/domains/z/rare.md)'), [])
            (root / 'work/domains/z/rare.md').write_text('x' * 60000, encoding='utf-8')
            self.assertEqual(len(heavy('[方法](work/domains/z/big.md) + [特定课型](work/domains/z/rare.md)')), 1)

    def test_plain_text_reads_are_reported(self):
        result = self.status('| 2026-12-03 | 某单 | used.md | 一次过 | 无 | — | 说明 |\n', today='2026-12-10')
        self.assertEqual(len(result['unlinkedReads']), 1)

    def test_real_repository_parses(self):
        result = evolution.status(ROOT)
        for key in ('demotionCandidates', 'deletionCandidates', 'singleSourceDue', 'heavyRows'):
            self.assertIn(key, result)


class RoutineCount(unittest.TestCase):
    marker = '<!-- reviewed-on-day: 2026-11-13 1 -->'
    head = LOG_HEAD.replace('## 历次升级', marker + '\n\n## 历次升级')

    def result(self, log, archive=LogComparison.head, observations=''):
        with tempfile.TemporaryDirectory() as tmp:
            for name, body in ((evolution.LOG, log), (evolution.ARCHIVE, archive),
                               (evolution.OBSERVATIONS, OBS_HEAD + observations)):
                path = Path(tmp) / name
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text(body, encoding='utf-8')
            return evolution.status(tmp, today=fixed_date(2026, 12, 1))

    def test_checkpoint_preserves_same_day_additions_and_boundary(self):
        old = self.head.replace('升级当天', '旧单改名').replace('待反馈', '无')
        recent = row('2026-11-13') * 10 + row('2026-11-14') * 9
        result = self.result(old + recent)
        self.assertEqual((result['entriesSinceUpgrade'], result['due'], result['warnings']), (19, False, []))
        moved = self.result(old, LogComparison.head + recent + row('2026-11-13'))
        self.assertEqual((moved['entriesSinceUpgrade'], moved['due']), (20, True))
        # A second review that same day replaces, not adds to, the previous count.
        updated = old.replace('11-13 1 -->', '11-13 11 -->')
        self.assertEqual(self.result(updated + row('2026-11-13'), LogComparison.head + recent)['entriesSinceUpgrade'], 10)
        self.assertEqual(self.result(LOG_HEAD + recent)['entriesSinceUpgrade'], 20)

    def test_ambiguous_checkpoint_never_suppresses_review(self):
        recent = self.head + row('2026-11-14') * 19
        for change in ('11-14 1', '11-13 2', '11-13 -1', '11-13 x', '11-13 1 -->\n' + self.marker):
            got = self.result(recent.replace('11-13 1', change))
            self.assertEqual((got['entriesSinceUpgrade'], got['due']), (20, True))
            self.assertTrue(got['warnings'])
        for archive in ('', LogComparison.head.replace('日期 |', '时间 |'),
                        LogComparison.head + row('2026-11-01').replace('原话', '原 | 话')):
            got = self.result(recent, archive)
            self.assertTrue(got['due'] and got['warnings'])
        for date in ('', '2026-11-40', '2026-12-02', '2026-11-13 --><!-- last-upgrade: 2026-11-13'):
            got = self.result(self.head.replace('last-upgrade: 2026-11-13', 'last-upgrade: ' + date) + row('2026-11-01') * 19)
            self.assertEqual((got['lastUpgrade'], got['entriesSinceUpgrade']), ('未知', 20))
            self.assertTrue(got['due'] and got['warnings'])

    def test_checkpoint_is_not_amnesty_for_open_issues(self):
        log = self.head.replace('11-13 1 -->', '11-13 5 -->')
        log += row('2026-11-13', 'A/B', RULE) + row('2026-11-13', 'B/C', RULE)
        log += row('2026-11-13', 'A') + row('2026-11-13', 'N/A')
        pending = obs('2026-10-01', '甲', '构图') + obs('2026-11-20', '乙', '构图')
        got = self.result(log, observations=pending)
        self.assertEqual(got['entriesSinceUpgrade'], 0)
        self.assertEqual(len(got['reasons']), 4, got['reasons'])
        self.assertIn('2 次该读', ''.join(got['reasons']))
        self.assertIn('被违反 2 次', ''.join(got['reasons']))
        self.assertFalse(self.result(self.head + ''.join(row('2026-11-13', k, RULE)
                                   for k in ('无 A/B 类', 'A/B/C 无', 'N/A', 'n/a')))['due'])

    def test_monthly_archive_does_not_reset_the_routine_count(self):
        # 2026-12-01 review: cutting rows to the archive every month would keep the 20-row trigger at zero.
        rows = ''.join(f'| 2026-11-{d:02d} | 单{d} | [m](../../x.md) | 一次过 | 无 | — | 说明 |\n' for d in range(14, 26))
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp) / 'system/repository'
            base.mkdir(parents=True)
            (base / 'usage-log.md').write_text(LOG_HEAD + rows[:0], encoding='utf-8')
            (base / 'usage-log-archive.md').write_text('# 归档\n\n## 日志\n\n| 日期 | 任务 | 读了 | 结果 | 失败类型 | 涉及规则 | 说明 |\n|---|---|---|---|---|---|---|\n' + rows, encoding='utf-8')
            (base / 'observations.md').write_text(OBS_HEAD, encoding='utf-8')
            result = evolution.status(tmp)
        # 12 archived rows plus the one row dated on the upgrade day still in the log.
        self.assertEqual(result['entriesSinceUpgrade'], 13)


class RedlineBudget(unittest.TestCase):
    def test_marks_are_counted(self):
        self.assertEqual(guards.redline_marks('## 一、先确认平台（红线）\n\n- **红线**：不编造。'), 2)
        self.assertEqual(guards.redline_marks('## 一、先确认平台（默认）\n\n```text\n红线：提示词里的\n```'), 0)

    def test_new_red_line_is_blocked(self):
        files = repo_files(ROOT)
        budget = guards.redline_budget()
        self.assertEqual([e for e in guards.check(ROOT, files) if '红线标记' in e], [])
        self.assertEqual(guards.redline_counts(ROOT, files), budget, '红线减少后请同步调低 redlineBudget')
        name = 'AGENTS.md'
        moved = dict(budget, **{name: budget[name] - 1})
        blocked = guards.check(ROOT, files, budget=moved)
        self.assertTrue(any('红线标记' in e and name in e and '建委' in e for e in blocked))

    def test_red_lines_in_projects_and_cases_are_counted(self):
        self.assertTrue(guards.redline_scope('work/projects/README.md'))
        self.assertTrue(guards.redline_scope('work/domains/design/case-a.md'))
        self.assertFalse(guards.redline_scope('system/repository/revisions/2026-11-13-x.md'))


if __name__ == '__main__':
    unittest.main()
