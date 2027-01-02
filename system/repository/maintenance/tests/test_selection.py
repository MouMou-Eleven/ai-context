"""检验入口和证据处理的行为，不用说法回归答案，不计作真实任务。"""
import io
import json
from pathlib import Path
import sys
import tempfile
import unittest
from contextlib import redirect_stdout, redirect_stderr
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from context_common import ROOT, load_module

route = load_module('route-check')
review = load_module('review-evidence')
DESIGN = 'work/domains/design/'
BASE = DESIGN + 'common/design-principles/README.md'
VIDEO = DESIGN + 'video/'
CRAFT = VIDEO + 'common/video-craft/'
COMP = VIDEO + 'promo/competition/'
LESSON = 'work/domains/self-media/recorded-courses/'
DEV = 'work/domains/development/experience/'
STYLE = 'work/domains/training/standards/courseware-style.md'


class Selection(unittest.TestCase):
    def setUp(self):
        self.graph = route.Graph()

    def plan(self, tags, **kw):
        return self.graph.plan(tags.split(), **kw)

    def test_script_and_review_are_distinct(self):
        for tag in ['只写稿', '审稿', '回改']:
            d = self.plan('录播 '+tag)
            self.assertFalse(any(x.startswith(DESIGN) for x in d['now']))
            self.assertFalse(d['questions'])
        self.assertIn(LESSON+'review-prompt.md', self.plan('录播 审稿')['now'])
        self.assertTrue(self.plan('录播')['questions'])
        self.assertTrue(self.plan('录播 只写稿 出片 视频代码')['conflicts'])

    def test_review_without_making(self):
        d = self.plan('录播 审片')
        expected = {BASE, LESSON+'review-prompt.md', CRAFT+'layout-and-sizing.md',
                    CRAFT+'motion-and-verification.md', CRAFT+'verification.md'}
        self.assertLessEqual(expected, set(d['now']))
        self.assertFalse(any('code-generation/' in p or p.startswith(COMP) for p in d['now']))
        self.assertFalse(d['questions'])

    def test_simulation_review_uses_visual_criteria_without_rendering(self):
        d = self.plan('录播 审片 模拟操作')
        workflow = VIDEO+'common/code-generation/workflow.md'
        self.assertIn(LESSON+'code-rendered-demo.md',d['now'])
        self.assertIn(DESIGN+'common/design-principles/aesthetic-vocabulary.md',d['now'])
        self.assertNotIn(workflow,d['now'])
        self.assertFalse(d['conflicts'] or d['questions'])
        self.assertIn(workflow,self.plan('录播 出片 模拟操作')['now'])
        self.assertTrue(self.plan('审片 出片 剪辑')['conflicts'])

    def test_film_selection_is_bounded_and_deferred(self):
        tags = '录播 出片 视频代码 模拟操作 代码叠加'
        d = self.plan(tags, proposed=[LESSON+'README.md', COMP+'README.md'])
        self.assertIn(BASE, d['missing'])
        self.assertIn(LESSON+'code-rendered-demo.md', d['now'])
        self.assertIn(VIDEO+'common/code-generation/footage-overlay/README.md', d['now'])
        self.assertNotIn(LESSON+'review-prompt.md', d['now'])
        self.assertIn(LESSON+'review-prompt.md', d['later'])
        self.assertEqual(len(d['gated']), 1)
        self.assertGreaterEqual(len(d['now'][BASE]), 2)
        self.assertEqual(self.plan(tags, stage='交付')['now'].keys(), d['now'].keys() | d['later'].keys())
        self.assertTrue(self.plan('出片')['questions'])
        self.assertTrue(self.plan(tags, proposed=[LESSON+'review-prompt.md'])['early'])

    def test_choice_is_scoped(self):
        self.assertTrue(self.plan('视频 比赛')['questions'])
        self.assertTrue(self.plan('视频 创赛 非创赛')['conflicts'])
        self.assertTrue(self.plan('出片 视频代码 仅提示')['conflicts'])
        self.assertIn(COMP+'README.md', self.plan('视频 比赛 创赛')['now'])
        self.assertNotIn(CRAFT+'README.md', self.plan('仅提示')['now'])
        self.assertIn(CRAFT+'README.md', self.plan('出片 AE模板')['now'])
        self.assertIn(BASE, self.plan('PPT')['now'])
        self.assertFalse(self.plan('出片 视频代码 Blender')['conflicts'])
        d = self.plan('出片 非创赛 剪辑', proposed=[COMP+'ae-template-layout.md'])
        self.assertEqual(len(d['gated']), 1)

    def test_methods_can_combine_except_explicit_conflicts(self):
        mixed = self.plan('出片 视频代码 AE')
        self.assertFalse(mixed['conflicts'] or mixed['questions'])
        self.assertIn(VIDEO+'common/code-generation/workflow.md', mixed['now'])
        self.assertIn(VIDEO+'common/ae/ai-ae-collaboration.md', mixed['now'])
        template = self.plan('出片 视频代码 AE模板', proposed=[])
        self.assertTrue(template['conflicts'])
        self.assertFalse(template['additions'])

    def test_competition_scope_tracks_the_handoff(self):
        catalog = COMP+'template-catalog.md'
        workflow = COMP+'ai-code-ae-pipeline.md'
        specific = COMP+'ae-template-layout.md'
        info = self.plan('视频 创赛')
        self.assertNotIn(catalog,info['now'])
        self.assertNotIn(workflow,info['now'])
        prep = self.plan('视频 创赛 已配模板')
        self.assertIn(catalog,prep['now'])
        self.assertNotIn(workflow,prep['now'])
        self.assertNotIn(specific,prep['now'])
        self.assertNotIn(CRAFT+'README.md',prep['now'])
        self.assertTrue(self.plan('创赛 AE模板')['questions'])
        self.assertTrue(self.plan('创赛 AE模板 已配模板 自选模板')['conflicts'])
        make = self.plan('创赛 AE模板 已配模板')
        self.assertLessEqual({workflow,specific,catalog},set(make['now']))
        self.assertFalse(make['questions'])
        self.assertNotIn(catalog,self.plan('创赛 AE模板 自选模板')['now'])
        self.assertIn(workflow,self.plan('创赛 剪辑')['now'])
        self.assertNotIn(specific,self.plan('创赛 剪辑')['now'])
        self.assertNotIn(workflow,self.plan('录播 审片')['now'])
        self.assertNotIn(workflow,self.plan('AE模板 宣传片 非创赛')['now'])
        self.assertNotIn(workflow,self.plan('创赛 仅提示')['now'])

    def test_ambiguous_labels_do_not_choose_a_specialty(self):
        self.assertTrue(self.plan('课件')['questions'])
        self.assertFalse(self.plan('课件')['now'])
        self.assertNotIn(STYLE,self.plan('课件 PPT')['now'])
        self.assertIn(STYLE,self.plan('培训课件 技术概念')['now'])
        self.assertIn('work/domains/training/standards/technical-explanation.md',
                      self.plan('培训课件 技术概念')['now'])
        self.assertTrue(self.plan('代码')['questions'])
        self.assertNotIn(CRAFT+'README.md',self.plan('编程 代码 无界面')['now'])
        self.assertNotIn(COMP+'README.md',self.plan('路演')['now'])

    def test_proposed_paths_are_checked_before_additions(self):
        name = 'work/domains/design/promo/competition/competition-promo-basics.md'
        d = self.plan('视频 创赛', proposed=[name])
        self.assertEqual(d['suggestions'][name],COMP+'competition-promo-basics.md')
        self.assertFalse(d['additions'])
        self.assertIsNone(route.path_hint('x/item/README.md',['y/item/README.md','z/item/README.md']))
        self.assertIsNone(route.path_hint('x/item/README.md',['y/different/README.md']))
        for labels, paths in [('出片',[]),('录播 审片',[COMP+'README.md']),
                              ('录播 只写稿',[LESSON+'review-prompt.md']),
                              ('PPT',['personal/README.md']),('编程 无界面 界面',[])]:
            with self.subTest(labels=labels):
                r = self.plan(labels,proposed=paths)
                self.assertTrue(r['missing'])
                self.assertFalse(r['additions'])
        ready = self.plan('录播 审片', proposed=[LESSON+'README.md'])
        self.assertIn(BASE,ready['additions'])
        self.assertEqual(ready['additions'],ready['missing'])

    def test_web_and_program(self):
        self.assertIn(BASE, self.plan('编程 界面')['now'])
        self.assertIn(DEV+'frontend-ui-quality-standards.md', self.plan('秒哒 界面 改功能')['now'])
        d = self.plan('编程 无界面 后端 改功能')
        self.assertIn(DEV+'delivery-and-testing.md', d['now'])
        self.assertNotIn(BASE, d['now'])
        self.assertTrue(self.plan('编程 界面 无界面')['conflicts'])
        self.assertIn(DEV+'backend-auth-payment.md', d['now'])
        self.assertTrue(self.plan('编程')['questions'])

    def test_rows_projects_and_proposal(self):
        d = self.graph.plan(rows=['个人简介'], project='paid-community-course')
        self.assertIn('work/projects/paid-community-course/README.md', d['now'])
        self.assertIn('personal/README.md', d['now'])
        self.assertIn('system/repository/usage-log.md', self.plan('维护')['now'])
        self.assertEqual(len(self.plan('PPT', proposed=['missing/test.md','personal/README.md'])['review']), 2)
        with self.assertRaises(ValueError):
            self.plan('录播', project='unknown-project')
        with self.assertRaises(ValueError):
            self.graph.plan(rows=['写'])
        for invalid in ['*', '有可能是录播', '录播 不存在的做法', '视频代码']:
            with self.assertRaises(ValueError, msg=invalid):
                self.plan(invalid)

    def test_stages_retain_whole_original(self):
        parts = [self.plan('培训课件', stage=x)['sections'][STYLE] for x in route.STAGES]
        body = (ROOT / STYLE).read_text(encoding='utf-8')
        self.assertLess(parts[0]['bytes'], parts[1]['bytes'])
        self.assertLess(parts[1]['bytes'], parts[2]['bytes'])
        self.assertEqual(parts[2]['bytes'], len(body.encode()))
        self.assertEqual(parts[2]['next'], [])
        self.assertEqual(body.splitlines()[parts[0]['through']+1][:5], '## 三、')
        self.assertTrue(body.splitlines()[parts[1]['through']+1].startswith('## 五、改已有'))
        with self.assertRaises(ValueError):
            route.sections(body.replace('<!--起读 交付', '<!--取消 交付'), '起步')

    def test_middle_entry_keeps_readable_ranges_and_returns_to_full(self):
        path = LESSON+'production-workflow.md'
        body = (ROOT/path).read_text(encoding='utf-8')
        script = self.plan('录播 只写稿')['sections'][path]
        build = self.plan('录播 出片 视频代码')['sections'][path]
        final = self.plan('录播 出片 视频代码',stage='交付')['sections'][path]
        self.assertEqual(script['start'],1)
        self.assertTrue(body.splitlines()[script['through']].startswith('## 按实际录音'))
        self.assertTrue(body.splitlines()[build['start']-1].startswith('## 录前试讲'))
        self.assertGreater(script['through'],build['start'])
        self.assertEqual((final['start'],final['through'],final['next']),(1,len(body.splitlines()),[]))
        self.assertEqual(final['bytes'],len(body.encode()))
        with self.assertRaises(ValueError):
            route.focus(body,'起步',[('按实际录音做画面默认','录前试讲和交稿默认')])
        with self.assertRaises(ValueError):
            route.focus(body.replace('## 按实际录音做画面','## 已移走'),'起步',
                        [('按实际录音做画面默认','交付和复验默认')])

    def test_other_full_requirement_wins_over_both_early_ranges(self):
        path = LESSON+'production-workflow.md'
        for name in ['录播 只写稿', '录播 出片 视频代码']:
            self.assertIn(path, self.plan(name)['sections'])
            with patch.object(self.graph, 'edges', self.graph.edges+[('录播','依赖',[path])]):
                plan = self.plan(name)
                self.assertIn(path, plan['now'])
                self.assertNotIn(path, plan['sections'])
        combined = self.plan('录播 只写稿 审稿')
        self.assertIn(path, combined['now'])
        self.assertNotIn(path, combined['sections'])
        with patch.object(self.graph, 'edges', self.graph.edges+[('培训课件','依赖',[STYLE])]):
            self.assertNotIn(STYLE, self.plan('培训课件')['sections'])
        self.assertIn(STYLE, self.plan('培训课件')['sections'])

    def test_review_reference_does_not_shorten_full_design(self):
        path = DESIGN+'common/design-principles/aesthetic-vocabulary.md'
        lines = (ROOT/path).read_text(encoding='utf-8').splitlines()
        for stage in ('起步','交付'):
            plan = self.plan('录播 审片',stage=stage)
            item = plan['sections'][path]
            self.assertTrue(item['reference'])
            self.assertFalse(item['next'])
            self.assertTrue(lines[item['start']-1].startswith('## 防止生搬硬套'))
            self.assertTrue(lines[item['through']].startswith('## 八类词汇'))
            self.assertNotIn(path,self.plan('录播 出片 视频代码',stage=stage)['sections'])
            self.assertNotIn(path,self.plan('审片 设计',stage=stage)['sections'])
        with self.assertRaises(ValueError):
            list(route.rules('README.md','[词](look.md)\n<!--选读\n审片 查节 词\n-->'))

    def test_current_section_and_future_whole_keep_earliest_deadline(self):
        path = DESIGN+'common/design-principles/aesthetic-vocabulary.md'
        for stages, earliest in [(('交付',), '交付'), (('制作',), '制作'),
                                 (('交付','制作'), '制作'), (('制作','交付'), '制作')]:
            more = [('审片', stage, [path]) for stage in stages]
            with self.subTest(stages=stages), patch.object(self.graph, 'edges', self.graph.edges+more):
                first = self.plan('录播 审片')
                self.assertIn(path, first['now'])
                self.assertNotIn(path, first['later'])
                part = first['sections'][path]
                self.assertFalse(part['reference'])
                self.assertEqual(part['next'], [
                    f"{earliest}前补 1–{part['start']-1}",
                    f"{earliest}前补 {part['through']+1}–{part['total']}"])
                with redirect_stdout(io.StringIO()) as out:
                    route.display(first)
                self.assertIn(part['next'][0], out.getvalue())
                for stage in route.STAGES[route.STAGES.index(earliest):]:
                    ready = self.plan('录播 审片',stage=stage)
                    self.assertIn(path, ready['now'])
                    self.assertNotIn(path, ready['sections'])

    def test_optional_navigation_and_full_ppt_workflow(self):
        path = DESIGN+'graphic/README.md'
        workflow = DESIGN+'graphic/ppt/ai-assisted-design/workflow.md'
        doc = self.plan('PPT')
        self.assertIn(workflow,doc['now'])
        self.assertNotIn(path,doc['now'])
        choices = [path]+[k for k in doc['now'] if k!=workflow]
        d = self.plan('PPT',proposed=choices)
        self.assertEqual(d['via'],[path])
        self.assertEqual(d['additions'],[workflow])
        self.assertFalse(self.plan('设计',proposed=[path])['via'])
        self.assertFalse(self.plan('PPT',proposed=[VIDEO+'README.md'])['via'])
        read = self.graph.read
        for missing in (DESIGN+'README.md', path):
            def changed(p):
                return '# 无直链' if p == missing else read(p)
            d = route.Graph(ROOT,changed).plan(['PPT'],proposed=choices)
            self.assertFalse(d['via'])
            self.assertEqual(d['review'],[path])
            self.assertFalse(d['additions'])

    def test_independent_deliveries_and_globals(self):
        article = self.plan('录播 只写稿')
        preview = self.plan('录播 审片')
        together = article['now'].keys() | preview['now'].keys()
        self.assertIn(BASE, together)
        self.assertIn('system/expression/voice-samples.md', together)
        self.assertEqual(len([p for p in together if p == LESSON+'README.md']), 1)
        extra = ['AGENTS.md', 'system/repository/observations.md','system/repository/execution-checks.md',
                 'system/repository/usage-log.md','brain/preferences.md']
        self.assertFalse(self.plan('录播 审片', proposed=list(preview['now'])+extra)['review'])
        self.assertTrue(self.plan('项目')['questions'])

    def test_supplements_are_not_a_complete_plan(self):
        g = self.graph
        for row in g.rows:
            d = g.plan(rows=[row],proposed=[])
            self.assertTrue(d['now'] or d['questions'],row)
            if row not in g.primary:
                self.assertTrue(d['questions'],row)
                self.assertFalse(d['additions'],row)
        self.assertTrue(g.plan(rows=['培训课件里需要'])['questions'])
        self.assertTrue(g.plan(rows=['自媒体内容讲'])['questions'])
        self.assertTrue(g.plan(['外发'])['questions'])
        self.assertFalse(g.plan(['PPT','外发'])['questions'])
        self.assertFalse(g.plan(['培训课件'],rows=['任何有画面'])['questions'])

    def test_catalog_and_named_conditions(self):
        self.assertIn('模拟操作', self.graph.catalog()[LESSON+'README.md'])
        source = '<!--选读\n普通_任务 带上 特定_方法\n特定_方法 相斥 另一个_方法\n-->'
        self.assertEqual(list(route.rules('README.md', source))[0], ('普通 任务','带上',['特定 方法']))
        for kind in ['选定','相斥','带上']:
            with patch.object(self.graph, 'edges', self.graph.edges+[('录播',kind,['误写的条件'])]):
                with self.assertRaisesRegex(ValueError,'未定义'):
                    self.graph.catalog()

    def test_misspelled_condition_is_not_a_new_label(self):
        def read(path):
            value = self.graph.read(path)
            if path == LESSON+'README.md':
                return value.replace('审片 先读 ', '审片X 先读 ')
            return value
        broken = route.Graph(ROOT,read)
        with self.assertRaisesRegex(ValueError,'审片X'):
            broken.catalog()
        with self.assertRaisesRegex(ValueError,'审片X'):
            broken.plan(['录播','审片'])
        with patch.object(self.graph,'edges',self.graph.edges+[('审片X','共用',[BASE])]):
            with self.assertRaisesRegex(ValueError,'审片X'):
                self.graph.catalog()

    def test_unreported_work_cannot_be_deduced_from_the_plan(self):
        # 实际需要包装，却只上报写稿。原清单自洽仍然看不到设计。
        paths = list(self.plan('录播 只写稿')['now'])
        too_narrow = self.plan('录播 只写稿', proposed=paths)
        self.assertFalse(too_narrow['missing'] or too_narrow['questions'])
        self.assertNotIn(BASE,too_narrow['now'])
        accurate = self.plan('录播 出片 视频代码', proposed=paths)
        self.assertIn(BASE,accurate['missing'])
        self.assertIn(CRAFT+'motion-and-verification.md',accurate['missing'])

    def test_gate_cannot_be_bypassed_by_another_edge(self):
        path = COMP+'README.md'
        for kind in ['共用','交付']:
            with patch.object(self.graph, 'edges', self.graph.edges+[('视频',kind,[path])]):
                d = self.plan('视频')
                self.assertNotIn(path,d['now'])
                self.assertNotIn(path,d['later'])
                self.assertTrue(d['gated'])
        self.graph.rows[self.graph.labels['视频']][0].add(path)
        self.assertNotIn(path,self.plan('视频')['now'])
        self.assertIn(path,self.plan('视频 创赛')['now'])

    def test_cut_template_prompt_and_production(self):
        trim = self.plan('出片 纯剪接')
        self.assertNotIn(CRAFT+'layout-and-sizing.md', trim['now'])
        self.assertIn(BASE, trim['now'])
        self.assertIn(CRAFT+'motion-and-verification.md', trim['now'])
        self.assertIn(CRAFT+'verification.md', trim['now'])
        self.assertIn(CRAFT+'layout-and-sizing.md', self.plan('出片 剪辑')['now'])
        template = VIDEO+'common/ae/ae-template-design.md'
        self.assertNotIn(template, self.plan('AE')['now'])
        self.assertIn(template, self.plan('AE模板')['now'])
        self.assertTrue(self.plan('AE模板 视频代码')['conflicts'])
        self.assertTrue(self.plan('录播 出片 生成')['conflicts'])
        self.assertTrue(self.plan('录播 只写稿 模拟操作')['conflicts'])
        self.assertIn(VIDEO+'common/code-generation/workflow.md',self.plan('录播 出片 模拟操作')['now'])
        prompt = self.plan('仅提示 从想法写')
        self.assertIn(VIDEO+'common/ai-generation/seedance/practical-workflow.md',prompt['now'])
        self.assertIn(VIDEO+'common/ai-generation/seedance/prompt-templates.md',prompt['now'])
        self.assertNotIn(CRAFT+'README.md',prompt['now'])

    def test_no_answer_key_or_whole_tree(self):
        opened = []
        def read(name):
            opened.append(name)
            return (ROOT / name).read_text(encoding='utf-8-sig')
        route.Graph(ROOT, read).plan(['录播','出片','视频代码'], proposed=[COMP+'README.md','personal/README.md'])
        self.assertEqual(len(opened), len(set(opened)))
        self.assertTrue(all(x in ('AGENTS.md', LESSON+'production-workflow.md') or x.endswith('/README.md') for x in opened))
        self.assertNotIn('system/repository/navigation/methods.json',opened)

    def test_reject_broken_marker_and_escape(self):
        for body in ['<!--选读\n词 依赖 不存在\n-->', '<!--选读\n词 随便 文字\n-->', '<!--选读\n词 依赖 A']:
            with self.assertRaises(ValueError):
                list(route.rules('README.md', body))
        with self.assertRaises(ValueError):
            self.plan('录播', proposed=['../outside.md'])

    def test_auto_index_does_not_define_rules_or_hide_original_prose(self):
        first = '[原文](one.md)\n<!--选读\n演示 依赖 原文\n-->\n'
        last = '\n下方正文与引用\n'
        body = first + '<!-- generated-methods:start -->\n' + '[原文](unrelated.md)\n'*5000 + '<!-- generated-methods:end -->' + last
        indexes = {}
        result = list(route.rules('README.md',body,indexes=indexes))
        self.assertEqual(result,[('演示','依赖',['one.md'])])
        retained = ''.join(''.join(body.splitlines(keepends=True)[a-1:b]) for a,b in indexes['README.md']['body'])
        self.assertEqual(retained,first+last.lstrip('\n'))
        with self.assertRaises(ValueError):
            route.manual('README.md',body.replace('<!-- generated-methods:end -->',''))

    def test_link_cache_last_for_one_validation_only(self):
        checker = route.entry
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            cases = root/checker.ROUTE_CASES
            cases.parent.mkdir(parents=True)
            (root/'AGENTS.md').write_text('### 第 2 步\n| 测试入口 | [入口](entry.md) |\n### 第 3 步',encoding='utf-8')
            page = root/'entry.md'
            page.write_text('[做法](guide.md)',encoding='utf-8')
            (root/'guide.md').write_text('原文',encoding='utf-8')
            rows = [dict(task=str(i),agentsRow='测试入口',mustRead=['guide.md']) for i in range(3)]
            cases.write_text(json.dumps(dict(schemaVersion=1,cases=rows)),encoding='utf-8')
            with patch.object(checker,'markdown_links',wraps=checker.markdown_links) as links:
                self.assertEqual(checker.check_route_cases(root),[])
                self.assertEqual(sum(c.args[1]=='entry.md' for c in links.call_args_list),1)
                page.write_text('入口链接已撤下',encoding='utf-8')
                errors = checker.check_route_cases(root)
                self.assertEqual(sum('到不了' in error for error in errors),3)
                self.assertEqual(sum(c.args[1]=='entry.md' for c in links.call_args_list),2)

    def test_changes_to_relations_still_run_tests(self):
        hook = load_module('pre-commit')
        paths = [LESSON+'README.md', LESSON+'production-workflow.md', VIDEO+'README.md', CRAFT+'README.md',
                 DEV+'README.md', STYLE, COMP+'README.md', 'work/domains/training/README.md',
                 DESIGN+'common/design-principles/README.md', DESIGN+'common/design-principles/aesthetic-vocabulary.md',
                 DESIGN+'graphic/ppt/ai-assisted-design/README.md', DESIGN+'README.md', DESIGN+'graphic/README.md',
                 'system/repository/navigation/projects.json']
        for path in paths:
            with self.subTest(path=path), patch.dict(hook.os.environ, AI_CONTEXT_FULL_TESTS='0'), \
                 patch.object(hook, 'git', return_value=path+'\n'):
                self.assertTrue(hook.needs_tests())

    def test_cli(self):
        for args, code in [(['培训课件','--json'],0), (['--list'],0), (['录播'],1),
                           (['PPT','--plan'],1), (['未知任务'],2)]:
            with patch.object(sys, 'argv', ['route-check.py', *args]), redirect_stdout(io.StringIO()) as out, redirect_stderr(io.StringIO()):
                self.assertEqual(route.main(), code)
                if '--json' in args:
                    self.assertIn(STYLE,json.loads(out.getvalue())['now'])


class Evidence(unittest.TestCase):
    def setUp(self):
        self.need = {'clip':'page','window':[100,150], 'target':'line2','frame':'outline','safe':[5,5,95,95]}
        self.frame = {'clip':'page','version':'b','ms':110,
                      'boxes':{'line1':[15,10,75,30],'line2':[15,55,80,70],'outline':[10,50,90,76]}}

    def audit(self,*samples):
        return review.audit({'version':'b','needs':[self.need],'samples':list(samples)})

    def test_other_version_or_boundary_is_not_proof(self):
        for sample in [dict(self.frame, version='a'),dict(self.frame,ms=150),dict(self.frame,clip='else')]:
            self.assertEqual(self.audit(sample)['sampled'], 0)
        self.assertEqual(self.audit(dict(self.frame,ms=100))['flags'], [])
        self.assertEqual(len(self.audit()['flags']), 1)

    def test_ambiguous_ids_and_two_endpoints_are_not_proof(self):
        for bad in [dict(version=' b '),dict(clip='demo ')]:
            with self.subTest(bad=bad), self.assertRaisesRegex(ValueError,'首尾空白'):
                self.audit(dict(self.frame,**bad))
        with self.assertRaisesRegex(ValueError,'首尾空白'):
            review.group([dict(clip='demo',type='zone',version=' b')])
        ends = self.audit(dict(self.frame,ms=100),dict(self.frame,ms=149))
        self.assertFalse(ends['flags'] or ends['insufficient'])
        self.assertIs(ends['fullReviewProven'],False)

    def test_still_and_movement_are_distinguishable(self):
        lone = self.audit(self.frame,self.frame)
        self.assertEqual(lone['insufficient'],[1])
        self.assertEqual(lone['flags'],[])
        self.assertEqual(lone['status'],'取样证据不足')
        self.assertEqual(self.audit()['insufficient'],[1])
        self.assertEqual(self.audit(self.frame,dict(self.frame,ms=149))['insufficient'],[])
        for ver in ('',None,'  ',True,42,[]):
            with self.subTest(ver=ver), self.assertRaises(ValueError):
                self.audit(dict(self.frame,version=ver))
        self.need['window'] = [110,111]
        self.assertFalse(self.audit(self.frame)['insufficient'])
        almost = dict(self.frame,boxes=dict(self.frame['boxes'],outline=[44,60,53,64]))
        # 只包住中心的一小块也不会触发“未含中心”，不能据此确认整行覆盖。
        self.assertFalse(self.audit(almost)['flags'])

    def test_wrong_word_and_one_bad_intermediate(self):
        bad = dict(self.frame,ms=125,boxes=dict(self.frame['boxes'],outline=[10,8,80,40]))
        result = self.audit(self.frame,bad,dict(self.frame,ms=149))
        self.assertEqual(len(result['flags']), 1)
        self.assertIn('未含指定目标',result['flags'][0]['type'])
        self.assertEqual(result['flags'][0]['ms'],125)
        self.assertEqual(len(self.audit(dict(bad,boxes={}))['flags']),1)

    def test_only_nominated_layers_are_checked_for_collision(self):
        self.need = dict(clip='page',window=[100,150],target='caption',avoid='paper')
        def at(t, x):
            return dict(self.frame, ms=t, boxes={'caption':[x,10,x+25,30], 'paper':[25,5,75,80]})
        r = self.audit(at(100,0), at(119,20), at(149,75))
        self.assertEqual([f['ms'] for f in r['flags']],[119])
        self.assertIn('相交',r['flags'][0]['type'])
        self.assertIn('避让对象无坐标',self.audit(dict(self.frame,boxes={'caption':[0,0,2,2]}))['flags'][0]['type'])
        self.need.pop('avoid')
        self.assertEqual(self.audit(at(119,20))['flags'],[])

    def test_safe_and_target_absent(self):
        bad = dict(self.frame,boxes={'line2':[15,2,90,27]})
        self.assertEqual(len(self.audit(bad)['flags']),2)
        self.need = {'clip':'page','window':[100,111]}
        self.assertEqual(self.audit(self.frame)['sampled'],1)

    def test_missing_target_identifies_the_window(self):
        for key, value in [('frame','mark'),('avoid','paper'),('safe',[1,2,30,40])]:
            self.need = {'clip':'page','window':[100,150],key:value}
            with self.subTest(key=key), self.assertRaisesRegex(ValueError,'第 1 个窗口.*target'):
                self.audit(self.frame)

    def test_invalid_input_cannot_pass(self):
        for change in [{'window':[2,1]},{'target':'outline'},{'safe':[0,1,2,float('nan')]},{'typo':1}]:
            with self.subTest(change=change),patch.dict(self.need,change),self.assertRaises(ValueError):
                self.audit(self.frame)
        with self.assertRaises(ValueError):
            review.audit(dict(version='a',needs=[],samples=[]))
        with self.assertRaises(ValueError):
            self.audit(dict(self.frame,ms=True))

    def test_no_merging_versions_or_duplicate_coordinates(self):
        one = dict(clip='a',type='zone',comp='nav')
        grouped = review.group([dict(one,version='v1'),dict(one,version='v2'),one])
        self.assertEqual([g['version'] for g in grouped], ['v1','v2',None])
        self.assertEqual(self.audit(self.frame,self.frame)['singleInstantWindows'], [1])
        self.assertFalse(self.audit(self.frame,dict(self.frame,ms=111))['singleInstantWindows'])
        with self.assertRaises(ValueError):
            json.loads('{"target":"a","target":"b"}',object_pairs_hook=review.unique)

    def test_evidence_cli(self):
        options = [([], dict(version='b',needs=[dict(self.need,window=[110,111])],samples=[self.frame]),0),
                   ([], dict(version='b',needs=[self.need],samples=[self.frame]),1),
                   ([], dict(version='b',needs=[self.need],samples=[]),1),
                   (['--alerts'],[dict(clip='a',type='word')],1),([],{},2)]
        for args, doc, code in options:
            with patch.object(sys, 'argv', ['review-evidence.py','example.json','--json',*args]), \
                 patch.object(Path, 'read_text',return_value=json.dumps(doc)), \
                 redirect_stdout(io.StringIO()) as out, redirect_stderr(io.StringIO()):
                self.assertEqual(review.main(),code)
                if code!=2:
                    self.assertIn('scope', json.loads(out.getvalue()))
                    self.assertIs(json.loads(out.getvalue())['fullReviewProven'],False)

    def test_group_keeps_every_source(self):
        issues = [dict(clip='a',type='zone',comp='nav'),dict(clip='b',type='zone',comp='nav'),
                  dict(clip='a',type='overlap',comp='nav')]
        result = review.group(issues)
        self.assertEqual(len(result),2)
        self.assertEqual(result[0]['clips'],['a','b'])
        self.assertEqual(result[0]['rows'],[1,2])
        self.assertEqual(result[1]['rows'],[3])
        with self.assertRaises(ValueError):
            review.group(None)


if __name__ == '__main__':
    unittest.main()
