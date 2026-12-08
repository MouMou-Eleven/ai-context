"""Content guards must block the ways a rule's single home gets bypassed."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from context_common import ROOT, load_module, repo_files

guards = load_module('content-guards')
RULE = '写入仓库前先搜索同一件事有没有已有正文，有就改那一处，不要在入口、领域说明和大脑里各写一遍，否则几个月后几处说法会互相矛盾。'


class Guards(unittest.TestCase):
    def test_repository_passes(self):
        self.assertEqual(guards.check(ROOT, repo_files(ROOT)), [])

    def test_local_path_in_method_is_caught(self):
        self.assertTrue(guards.local_paths('模板在 `F:\桌面文件\模板.pptx`，先实测。'))
        self.assertFalse(guards.local_paths('模板先实测，例：见[案例](case-a.md)。'))

    def test_long_brain_line_is_caught(self):
        self.assertTrue(guards.long_brain_lines('- ' + '原则' * 150))
        self.assertFalse(guards.long_brain_lines('- **短原则。** 执行见[链接](../x.md)。'))

    def test_long_agents_cell_is_caught(self):
        self.assertTrue(guards.long_agents_cells('| 任务 | ' + '细则' * 80 + ' |'))
        self.assertFalse(guards.long_agents_cells('| 任务 | [入口](a.md) |'))

    def test_long_usage_row_is_caught_only_after_the_cap(self):
        long_row = '| 2026-12-10 | 任务 | [x](y.md) | 返工 1 轮 | 待核 | — | ' + '说明' * 400 + ' |'
        self.assertTrue(guards.long_usage_rows(long_row))
        self.assertFalse(guards.long_usage_rows(long_row.replace('2026-12-10', '2026-12-08')))
        self.assertFalse(guards.long_usage_rows('| 2026-12-10 | 任务 | [x](y.md) | 返工 1 轮 | 待核 | — | 短说明 |'))

    def test_same_rule_in_two_files_is_caught(self):
        reworded = RULE.replace('写入仓库前', '往仓库写之前').replace('否则', '不然')
        self.assertTrue(guards.similar_paragraphs({'a.md': RULE, 'b.md': reworded}))
        self.assertFalse(guards.similar_paragraphs({'a.md': RULE, 'b.md': '规则见[写入规范](x.md)。'}))

    def test_retired_saying_is_caught_outside_history(self):
        register = (ROOT / guards.RETIRED).read_text(encoding='utf-8')
        terms = guards.retired_terms(register)
        self.assertIn('五问法', terms)
        self.assertTrue(guards.retired_hits('## 课上怎么讲\n\n先用五问法把要求说清楚。', terms))
        # 说明它已被取代的句子、来历小节里的记录，都不算复活
        self.assertFalse(guards.retired_hits('## 课上怎么讲\n\n以前的五问法已经拆进对照表。', terms))
        self.assertFalse(guards.retired_hits('## 来源与状态\n\n- 第 3 课用了五问法。', terms))

    def test_agents_entry_stays_under_codex_limit(self):
        size = len((ROOT / 'AGENTS.md').read_text(encoding='utf-8').encode('utf-8'))
        self.assertLessEqual(size, guards.AGENTS_MAX_BYTES)

    def test_on_demand_cap_counts_the_real_day_across_commits(self):
        # Five committed today plus one more in a second commit today is six on one day: blocked.
        from datetime import date
        from unittest import mock
        today = date.today().isoformat()
        registry = {f'work/domains/x/f{i}.md': {'path': f'work/domains/x/f{i}.md', 'since': f'2026-0{i % 9 + 1}-01', 'reason': 'r'}
                    for i in range(6)}
        committed = {name: today for name in list(registry)[:5]}
        with mock.patch.object(guards, 'added_on_demand_dates', return_value=(committed, today)):
            errors = guards.on_demand_errors(str(ROOT), [], registry)
        self.assertTrue(any('实际新登记了 6 个' in e for e in errors), errors)
        older = {name: '2026-01-01' for name in list(registry)[:5]}
        with mock.patch.object(guards, 'added_on_demand_dates', return_value=(older, today)):
            errors = guards.on_demand_errors(str(ROOT), [], registry)
        self.assertFalse(any('实际新登记' in e for e in errors), errors)

    def test_row_budget_acceptance_is_checked(self):
        import json
        import tempfile
        from unittest import mock
        with tempfile.TemporaryDirectory() as tmp:
            Path(tmp, 'AGENTS.md').write_text('| 写课件 | [a](a.md) |\n| 写课程大纲 | [b](b.md) |\n', encoding='utf-8')
            policy = Path(tmp, 'policy.json')

            def errors(entries):
                policy.write_text(json.dumps({'rowBudgetAccepted': entries}, ensure_ascii=False), encoding='utf-8')
                with mock.patch.object(guards, 'POLICY', policy):
                    return guards.row_budget_accepted_errors(tmp)

            good = {'row': '写课件', 'maxBytes': 84089, 'since': '2026-12-02', 'reason': '拆不动'}
            self.assertEqual(errors([good]), [])
            self.assertTrue(errors([dict(good, row='写课')]), 'a short name that silences two rows is refused')
            self.assertTrue(errors([dict(good, maxBytes=200000)]))
            self.assertTrue(errors([dict(good, reason='')]))
            self.assertTrue(errors([good] * 4))

    def test_on_demand_mark_must_be_registered(self):
        # 2026-12-01 review: the 按需搜 mark takes a file out of the demotion count, so it cannot be added in bulk.
        import tempfile
        name = 'work/domains/x/pitfalls.md'
        with tempfile.TemporaryDirectory() as tmp:
            (Path(tmp) / name).parent.mkdir(parents=True)
            (Path(tmp) / name).write_text('# 踩坑\n\n按需搜，不通读。\n', encoding='utf-8')
            errors = guards.on_demand_errors(tmp, [name], {})
            self.assertTrue(any('onDemandFiles' in e for e in errors), errors)
            entry = {'path': name, 'since': '2026-12-01', 'reason': '按症状查'}
            self.assertEqual(guards.on_demand_errors(tmp, [name], {name: entry}), [])
            (Path(tmp) / name).write_text('# 踩坑\n\n正文。\n', encoding='utf-8')
            errors = guards.on_demand_errors(tmp, [name], {name: entry})
            self.assertTrue(any('开头五行没写' in e for e in errors), errors)
            errors = guards.on_demand_errors(tmp, [name], {name: {'path': name}})
            self.assertTrue(any('since' in e for e in errors), errors)
            bulk = {f'work/domains/x/f{i}.md': {'path': f'work/domains/x/f{i}.md', 'since': '2027-03-01', 'reason': 'r'} for i in range(6)}
            for rel in bulk:
                (Path(tmp) / rel).write_text('# f\n按需搜。\n', encoding='utf-8')
            errors = guards.on_demand_errors(tmp, list(bulk), bulk)
            self.assertTrue(any('每天最多' in e for e in errors), errors)


if __name__ == '__main__':
    unittest.main()
