import hashlib
import json
from pathlib import Path
import sys
import tempfile
import unittest
import zipfile

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from context_common import load_module

checker = load_module('check-deliverable')


class DeliverableChecks(unittest.TestCase):
    def test_tianjin_review_link_requires_complete_appid(self):
        base = 'https://aiagent.tjtc.edu.cn/chat-temp/test-link'
        for url in [base, base+'?appid=', base+'?appid=123', base+'?appid=1-2&appid=3-4']:
            self.assertIn('contest-review-link-appid', {x['rule'] for x in checker.inspect(url, 'competition')})
        for url in [base+'?appid=1-2', base+'?other=yes&appid=1-2&keep=value']:
            self.assertEqual(checker.tianjin_review_links(url), [])
        self.assertEqual(checker.inspect(base, 'general'), [])

    def test_verified_link_list_catches_truncated_and_unlisted_links(self):
        full = 'https://platform.example.cn/chat-temp/abc?appid=1638-1639&t=9'
        with tempfile.TemporaryDirectory() as directory:
            links = Path(directory)/'links.txt'
            links.write_text('# 平台原样复制\n' + full + '\n', encoding='utf-8')
            draft = Path(directory)/'draft.txt'
            draft.write_text(f'专家体验链接：{full}。\n', encoding='utf-8')
            self.assertEqual(checker.check(draft, 'general', links=links)['findings'], [])
            draft.write_text('专家体验链接：https://platform.example.cn/chat-temp/abc\n另见 https://other.example.com/x\n', encoding='utf-8')
            found = {x['rule']: x for x in checker.check(draft, 'general', links=links)['findings']}
            self.assertEqual(set(found), {'link-incomplete', 'link-unverified'})
            self.assertEqual(found['link-incomplete']['expected'], full)
            # A Word hyperlink target that drops parameters is caught even when the visible text is right.
            ns = 'http://schemas.openxmlformats.org/wordprocessingml/2006/main'
            docx = Path(directory)/'review.docx'
            with zipfile.ZipFile(docx, 'w') as z:
                z.writestr('word/document.xml', f'<w:document xmlns:w="{ns}"><w:body><w:p><w:r><w:t>{full.replace("&", "&amp;")}</w:t></w:r></w:p></w:body></w:document>')
                z.writestr('word/_rels/document.xml.rels', '<Relationships><Relationship Type="test/hyperlink" Target="https://platform.example.cn/chat-temp/abc?appid=1638" TargetMode="External"/></Relationships>')
            self.assertEqual({x['rule'] for x in checker.check(docx, 'general', links=links)['findings']}, {'link-incomplete'})

    def test_tianjin_review_link_checks_split_runs_and_hidden_target(self):
        ns = 'http://schemas.openxmlformats.org/wordprocessingml/2006/main'
        base = 'https://aiagent.tjtc.edu.cn/chat-temp/test-link'
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory)/'review.docx'
            with zipfile.ZipFile(path, 'w') as z:
                z.writestr('word/document.xml', f'<w:document xmlns:w="{ns}"><w:body><w:p><w:r><w:t>{base[:30]}</w:t></w:r><w:r><w:t>{base[30:]}?appid=1-2</w:t></w:r></w:p></w:body></w:document>')
                z.writestr('word/_rels/document.xml.rels', f'<Relationships><Relationship Type="test/hyperlink" Target="{base}" TargetMode="External"/></Relationships>')
            self.assertEqual({x['rule'] for x in checker.check(path, 'competition')['findings']}, {'contest-review-link-appid'})

    def test_tianjin_review_link_display_and_target_must_match(self):
        ns = 'http://schemas.openxmlformats.org/wordprocessingml/2006/main'
        rn = 'http://schemas.openxmlformats.org/officeDocument/2006/relationships'
        base = 'https://aiagent.tjtc.edu.cn/chat-temp/test-link'
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory)/'review.docx'
            with zipfile.ZipFile(path, 'w') as z:
                z.writestr('word/document.xml', f'<w:document xmlns:w="{ns}" xmlns:r="{rn}"><w:body><w:p><w:hyperlink r:id="rId1"><w:r><w:t>{base}?appid=1-2</w:t></w:r></w:hyperlink></w:p></w:body></w:document>')
                z.writestr('word/_rels/document.xml.rels', f'<Relationships><Relationship Id="rId1" Type="test/hyperlink" Target="{base}?appid=3-4" TargetMode="External"/></Relationships>')
            self.assertEqual({x['rule'] for x in checker.check(path, 'competition')['findings']}, {'contest-review-link-target'})

    def test_external_proposal_rejected_fragments(self):
        fragments = ['以公开真实材料为基础，以可核验的工作成果为落点。',
                     '本方案为课程设计文件', '两场授课的分工', '各配置的内容边界',
                     '整体时长联动', '每个案例使用同一条操作路径',
                     '现场不预设AI一定出错。若当次输出正确，继续检查。',
                     '公开政策与案例来源', '案例与演示的证据范围', '工具依据与使用说明',
                     '原文中的事项', '应当保留的判断边界', 'https://example.org/policy']
        for fragment in fragments:
            self.assertTrue(checker.inspect(fragment, 'external-proposal'), fragment)
            self.assertEqual(checker.inspect(fragment, 'instructor'), [])

    def test_external_proposal_legitimate_content_is_not_banned(self):
        text = '组织单位：济南市总工会\n培训时长：3小时，实操1.5—2小时\n讲师：黄宏伟、杨建委\n课程介绍：政策研读、群众诉求分析、信息脱敏与安全使用。'
        self.assertEqual(checker.inspect(text, 'external-proposal'), [])

    def test_docx_split_runs_hidden_links_and_inherited_title_alignment(self):
        ns = 'http://schemas.openxmlformats.org/wordprocessingml/2006/main'
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory)/'proposal.docx'
            def make(align='center', text='培训方案', hyperlink=False, title=True):
                with zipfile.ZipFile(path, 'w') as z:
                    style = '<w:pStyle w:val="Title"/>' if title else ''
                    z.writestr('word/document.xml', f'<w:document xmlns:w="{ns}"><w:body><w:p><w:pPr>{style}</w:pPr><w:r><w:t>{text[:2]}</w:t></w:r><w:r><w:t>{text[2:]}</w:t></w:r></w:p></w:body></w:document>')
                    z.writestr('word/styles.xml', f'<w:styles xmlns:w="{ns}"><w:style w:styleId="Base"><w:pPr><w:jc w:val="{align}"/></w:pPr></w:style><w:style w:styleId="Title"><w:basedOn w:val="Base"/></w:style></w:styles>')
                    if hyperlink:
                        z.writestr('word/_rels/document.xml.rels', '<Relationships><Relationship Type="test/hyperlink" Target="https://example.org" TargetMode="External"/></Relationships>')
            make()
            self.assertEqual(checker.check(path,'external-proposal','gov-enterprise-word')['findings'], [])
            make('left','两场授课的分工',True)
            rules = {x['rule'] for x in checker.check(path,'external-proposal','gov-enterprise-word')['findings']}
            self.assertEqual(rules, {'internal-design','proposal-hyperlink','word-title-center'})
            make(title=False)
            self.assertEqual(checker.check(path,'external-proposal','gov-enterprise-word')['findings'][0]['rule'], 'word-title-missing')
            path.write_bytes(b'not a docx')
            with self.assertRaises(zipfile.BadZipFile):
                checker.check(path, 'external-proposal')

    def test_competition_profile_flags_prompts_clarifications_and_contest_layout(self):
        for text in ['姓名由真实参与者确认并填写', '本作品由技术人员代做', '真实课堂效果还需要进一步验证', '我问，周长和面积怎么区分']:
            self.assertTrue(checker.inspect(text, 'competition'), text)
        self.assertEqual(checker.inspect('学生打开链接就能用，智能体先追问再讲解。', 'competition'), [])
        ns = 'http://schemas.openxmlformats.org/wordprocessingml/2006/main'
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory)/'report.docx'
            def make(theme=True, caption='left', duty=''):
                fonts = '<w:rFonts w:asciiTheme="majorHAnsi" w:eastAsiaTheme="majorEastAsia"/>' if theme else '<w:rFonts w:ascii="黑体" w:hAnsi="黑体" w:eastAsia="黑体"/>'
                cell = lambda t: f'<w:tc><w:p><w:r><w:t>{t}</w:t></w:r></w:p></w:tc>'
                with zipfile.ZipFile(path, 'w') as z:
                    z.writestr('word/document.xml', f'<w:document xmlns:w="{ns}"><w:body>'
                               f'<w:p><w:pPr><w:pStyle w:val="Title"/></w:pPr><w:r><w:rPr><w:rFonts w:ascii="黑体" w:hAnsi="黑体" w:eastAsia="黑体"/></w:rPr><w:t>技术报告</w:t></w:r></w:p>'
                               f'<w:p><w:pPr><w:jc w:val="{caption}"/></w:pPr><w:r><w:t>图1 功能流程</w:t></w:r></w:p>'
                               f'<w:tbl><w:tr>{cell("职责")}{cell("姓名")}{cell("工作内容")}</w:tr><w:tr>{cell("平台搭建")}{cell("")}{cell(duty)}</w:tr></w:tbl>'
                               '</w:body></w:document>')
                    z.writestr('word/styles.xml', f'<w:styles xmlns:w="{ns}"><w:style w:styleId="Title"><w:name w:val="Title"/><w:rPr>{fonts}</w:rPr></w:style></w:styles>')
            make()
            rules = {x['rule'] for x in checker.check(path, 'competition', 'tianjin-contest-word')['findings']}
            self.assertEqual(rules, {'contest-heading-theme-font', 'contest-caption-center', 'contest-team-duty-blank'})
            make(theme=False, caption='center', duty='配置智能体与工作流')
            self.assertEqual(checker.check(path, 'competition', 'tianjin-contest-word')['findings'], [])
            with zipfile.ZipFile(path, 'w') as z:
                para = lambda t, jc='': f'<w:p><w:pPr>{jc}</w:pPr><w:r><w:t xml:space="preserve">{t}</w:t></w:r></w:p>'
                z.writestr('word/document.xml', f'<w:document xmlns:w="{ns}"><w:body>'
                           + para('数学助手技术说明与验证报告') + para('大赛　赛道二', '<w:jc w:val="center"/>')
                           + para('四 知识库 图片与记录') + para('          项目详细介绍', '<w:jc w:val="center"/>')
                           + '</w:body></w:document>')
                z.writestr('word/styles.xml', f'<w:styles xmlns:w="{ns}"/>')
            rules = {x['rule'] for x in checker.check(path, 'competition', 'tianjin-contest-word')['findings']}
            self.assertEqual(rules, {'contest-title-center', 'contest-space-separator', 'contest-number-punctuation', 'contest-project-name-blank'})

    def test_original_failure_excerpt_is_detected(self):
        # Actual headings/callout fragments from the 2026-09-13 draft; no model facts.
        text = '<h1>两小时怎么讲：先给结果，再用案例证明</h1><h1>先把结论讲在前面</h1><table><tr><th>现场重点看什么</th></tr></table><callout><p>现场使用建议：不要从头到尾连续播。</p></callout>'
        findings = checker.inspect(text, markup=True)
        self.assertEqual(len(findings), 5)
        self.assertEqual({f['rule'] for f in findings}, {'teaching-time', 'meta-instruction', 'instructor-cue'})

    def test_student_exercise_and_role_facts_are_not_banned(self):
        self.assertEqual(checker.inspect('请用10分钟完成练习。\n讲师账号和学员账号的权限不同。\n普通人也可能是调查对象。\n本次课程总时长两小时。'), [])

    def test_explicit_instructor_draft_is_not_learner_linted(self):
        self.assertEqual(checker.inspect('讲师提醒：先检查投影。两小时怎么讲', 'instructor'), [])

    def test_quoted_counterexample_remains_a_review_signal(self):
        findings = checker.inspect('错误示例：“现场重点看什么”不适合作为本页表头。')
        self.assertTrue(findings)
        self.assertIn('引用', findings[0]['action'])

    def test_split_xml_text_and_entities_are_checked(self):
        self.assertTrue(checker.inspect('<p>讲师<b>提醒</b>&#xff1a;播放视频</p>', markup=True))
        self.assertEqual(checker.inspect('<p>练习</p><img alt="讲师提醒" src="private-token"/>', markup=True), [])

    def test_screenshot_annotations_are_measured_not_estimated(self):
        # 2026-12-08: boxes estimated from a shrunken preview were off by tens of pixels and labels sat on body
        # text or on another box, after the rule already asked for measured coordinates. The check reads pixels.
        from PIL import Image, ImageDraw
        with tempfile.TemporaryDirectory() as directory:
            folder = Path(directory)
            image = Image.new('RGB', (400, 200), 'white')
            draw = ImageDraw.Draw(image)
            draw.rectangle([50, 50, 149, 89], fill=(30, 90, 200))          # the button to point at
            draw.rectangle([250, 120, 349, 159], fill=(30, 160, 60))       # a second button
            for x in range(200, 300, 4):                                    # a line of "text"
                draw.rectangle([x, 60, x + 2, 75], fill='black')
            image.save(folder/'shot.png')

            def annotate(boxes, band=0):
                done = Image.new('RGB', (400, 200 + band), 'white')
                done.paste(image, (0, 0))
                pen = ImageDraw.Draw(done)
                for x1, y1, x2, y2 in boxes:
                    pen.rectangle([x1, y1, x2 - 1, y2 - 1], outline=(255, 0, 0), width=2)
                done.save(folder/'done.png')

            def run(marks, crops=None, annotated=True, **extra):
                spec = {'image': 'shot.png', 'marks': marks, **extra}
                if annotated:
                    spec['annotated'] = 'done.png'
                (folder/'spec.json').write_text(json.dumps(spec), encoding='utf-8')
                return checker.check(folder/'spec.json', 'annotations', crops=crops)

            rules = lambda r: {x['rule'] for x in r['findings']}
            # Darkening the whole picture is not drawing a box: with the box colour given, the edges must be red.
            from PIL import ImageEnhance
            ImageEnhance.Brightness(image).enhance(0.5).save(folder/'done.png')
            self.assertIn('annotation-box-not-drawn', {x['rule'] for x in run([{'find': [40, 40, 160, 100], 'box': [48, 48, 152, 92]}], color=[255, 0, 0])['findings']})
            image.resize((800, 400)).save(folder/'done.png')
            self.assertIn('annotation-scaled', {x['rule'] for x in run([{'find': [40, 40, 160, 100], 'box': [48, 48, 152, 92]}])['findings']})
            # A pale card on white: the default threshold finds the text inside, a per-mark threshold finds the card.
            card = Image.new('RGB', (200, 100), 'white')
            ImageDraw.Draw(card).rectangle([40, 30, 159, 69], fill=(240, 240, 240))
            ImageDraw.Draw(card).rectangle([70, 45, 129, 54], fill='black')
            card.save(folder/'card.png')
            (folder/'spec.json').write_text(json.dumps({'image': 'card.png', 'marks': [{'find': [30, 20, 170, 80], 'box': [40, 30, 160, 70], 'threshold': 15}]}), encoding='utf-8')
            self.assertEqual(checker.check(folder/'spec.json', 'annotations')['marks'][0]['target'], [40, 30, 160, 70])
            annotate([(48, 48, 152, 92)], band=40)
            good = run([{'name': '1', 'find': [40, 40, 160, 100], 'box': [48, 48, 152, 92],
                         'labels': [[50, 120, 150, 140], [50, 205, 200, 235]]}],     # second label sits in the blank band
                       crops=folder/'crops')
            self.assertEqual(good['findings'], [])
            self.assertEqual(good['marks'][0]['target'], [50, 50, 150, 90])
            self.assertTrue(Path(good['crops'][0]).is_file())
            self.assertFalse(good['approved'])
            # Shifted by 20 px, as when read off a preview: the box misses the target on every side.
            annotate([(70, 70, 170, 110)])
            self.assertEqual(rules(run([{'find': [40, 40, 160, 100], 'box': [70, 70, 170, 110]}])), {'annotation-box-off-target'})
            # The spec says one box, the picture has another: a hand-copied target and box agree but the drawing does not.
            annotate([(70, 70, 170, 110)])
            hand = run([{'target': [50, 50, 150, 90], 'box': [50, 50, 150, 90]}])
            self.assertEqual(rules(hand), {'annotation-box-not-drawn'})
            self.assertEqual(hand['handMeasured'], ['1'])
            # A label on the text line; a label on another mark's button.
            annotate([(48, 48, 152, 92), (248, 118, 352, 162)])
            marks = [{'name': '1', 'find': [40, 40, 160, 100], 'box': [48, 48, 152, 92], 'labels': [[210, 55, 260, 80]]},
                     {'name': '2', 'find': [240, 110, 360, 170], 'box': [248, 118, 352, 162]}]
            self.assertEqual(rules(run(marks)), {'annotation-label-covers-content'})
            marks[0]['labels'] = [[260, 125, 300, 150]]
            self.assertEqual(rules(run(marks)), {'annotation-label-on-mark'})
            self.assertEqual(rules(run([{'find': [320, 10, 390, 40], 'box': [320, 10, 390, 40]}])) - {'annotation-box-not-drawn'},
                             {'annotation-target-not-found'})
            self.assertIn('annotation-outside-image', rules(run([{'target': [350, 150, 450, 199], 'box': [350, 150, 450, 199]}])))
            self.assertIn('annotation-no-annotated-image', rules(run([{'find': [40, 40, 160, 100], 'box': [48, 48, 152, 92]}], annotated=False)))
            Image.new('RGB', (200, 100), 'white').save(folder/'done.png')
            self.assertIn('annotation-size-mismatch', rules(run([{'find': [40, 40, 160, 100], 'box': [48, 48, 152, 92]}])))
            for bad in ([], ['1'], [{'box': [1, 1, 0, 0], 'target': [1, 1, 2, 2]}]):
                with self.assertRaises(ValueError):
                    run(bad)
            with self.assertRaises(ValueError):
                run([{'find': [40, 40, 160, 100], 'box': [48, 48, 152, 92]}], crops=Path(__file__).resolve().parents[4]/'tmp-crops')

    def test_empty_or_script_only_is_not_success(self):
        for content, markup in [('', False), ('<script>讲师提醒</script>', True)]:
            with self.assertRaises(ValueError):
                checker.inspect(content, markup=markup)

    def test_hash_changes_and_no_findings_never_mean_approval(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory)/'draft.md'
            path.write_text('先比较两种操作的结果。', encoding='utf-8')
            first = checker.check(path)
            self.assertFalse(first['approved'])
            self.assertIn('semantic_review', first['status'])
            self.assertEqual(first['sha256'], hashlib.sha256(path.read_bytes()).hexdigest())
            path.write_text('讲师提醒：先比较结果。', encoding='utf-8')
            second = checker.check(path)
            self.assertNotEqual(first['sha256'], second['sha256'])
            self.assertTrue(second['findings'])

    def test_question_marks_and_no_patterns_do_not_certify_reader_value(self):
        # Rejected opening from the actual promotion draft. It contains no learner-lint pattern.
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / 'promotion.md'
            path.write_text('你想做的事，能不能不再卡在“我不会”这一步？', encoding='utf-8')
            result = checker.check(path)
            self.assertEqual(result['findings'], [])
            self.assertFalse(result['approved'])
            self.assertIn('semantic_review', result['status'])


if __name__ == '__main__':
    unittest.main()
