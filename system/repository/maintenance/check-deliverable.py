"""Read-only audience and optional Word layout checks; no finding is not approval."""
import argparse
import hashlib
import io
from html.parser import HTMLParser
import json
from pathlib import Path
import re
import sys
import zipfile
from xml.etree import ElementTree as ET
from urllib.parse import urlsplit, parse_qs

if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8')


class VisibleText(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.parts = []
        self.hidden = 0

    def handle_starttag(self, tag, attrs):
        if tag in {'script', 'style'}:
            self.hidden += 1
        if tag in {'p', 'h1', 'h2', 'h3', 'h4', 'li', 'tr', 'callout', 'title'}:
            self.parts.append('\n')
        if tag in {'td', 'th'}:
            self.parts.append(' | ')

    def handle_endtag(self, tag):
        if tag in {'script', 'style'}:
            self.hidden = max(0, self.hidden - 1)
        if tag in {'p', 'h1', 'h2', 'h3', 'h4', 'li', 'tr', 'callout', 'title'}:
            self.parts.append('\n')

    def handle_data(self, data):
        if not self.hidden:
            self.parts.append(data)


PATTERNS = [
    ('teaching-time', r'(?:两|二|2)\s*(?:个)?小时(?:怎么|如何)(?:去)?讲|授课时间安排|讲课时间规划|(?:时间|时长)分配表'),
    ('instructor-cue', r'现场重点看什么|现场使用建议|讲师(?:提醒|备注|提示|动作)|课堂要看什么|演示准备|转场提醒'),
    ('meta-instruction', r'先把结论(?:讲|放)在前面|每讲一个能力.{0,12}挑一条|不要从头到尾连续播'),
]

PROPOSAL_PATTERNS = [
    ('internal-design', r'以公开真实材料为基础|以可核验的工作成果为落点|本方案为课程设计文件|两场授课的分工|两位讲师在课前|各配置的内容边界|整体时长联动'),
    ('internal-procedure', r'每个案例使用同一条操作路径|现场不预设AI一定出错|若当次输出正确|讲师(?:提醒|备注|提示|动作)|(?:课前|演示)彩排|预录流程|操作路径|输入.{0,8}处理.{0,8}输出.{0,8}人工复核位置'),
    ('internal-evidence', r'公开政策与案例来源|案例与演示的证据范围|工具依据与使用说明|原文中的事项|应当保留的判断边界|清单记载'),
    ('proposal-url', r'https?://[^\s<>]+|www\.[^\s<>]+'),
]

COMPETITION_PATTERNS = [
    ('fill-in-prompt', r'(?:请|由|待|需|交由|留给).{0,12}(?:填写|填报|补充|补填|确认后填)|(?:真实参与者|客户|老师|教师|申报单位).{0,8}(?:确认|填写|补充)|此处(?:填写|留空)|（?待定）?$'),
    ('ghostwriting', r'代做|代写|代填|代为(?:制作|开发|填写)|由(?:我们|开发者|技术人员)(?:代|帮)'),
    ('over-clarification', r'尚未(?:在|经|进行|完成).{0,12}(?:课堂|学校|真实|实际).{0,6}(?:验证|试用|应用|评估)|(?:有待|还需|仍需|需要进一步).{0,8}(?:验证|检验|评估)|仅为(?:模拟|测试|演示)|均为(?:模拟|测试)数据|不代表(?:真实|实际)|不能(?:据此)?(?:说明|证明|宣称)'),
    ('narration-written', r'^我问[，,]|(?:先|再)看(?:正常|一个|下)?.{0,4}[：:。]|如下所示|综上所述|值得注意的是|其中[，,]'),
    ('audience-mismatch', r'给(?:老师|教师)看|教师(?:可|请)自行|老师自己(?:再)?填'),
]

W = '{http://schemas.openxmlformats.org/wordprocessingml/2006/main}'


def docx_content(data, layout=None):
    """Extract visible paragraphs, including split runs, tables, headers and footers."""
    import io
    with zipfile.ZipFile(io.BytesIO(data)) as package:
        document = ET.fromstring(package.read('word/document.xml'))
        roots = [document]
        for name in sorted(package.namelist()):
            if re.fullmatch(r'word/(?:header|footer)\d+\.xml', name):
                roots.append(ET.fromstring(package.read(name)))
        content = '\n'.join(''.join(node.text or '' for node in p.iter(W+'t'))
                            for root in roots for p in root.iter(W+'p'))
        extra = []
        for name in package.namelist():
            if name.startswith('word/') and name.endswith('.rels'):
                for rel in ET.fromstring(package.read(name)):
                    if rel.get('Type', '').endswith('/hyperlink') and rel.get('TargetMode') == 'External':
                        extra.append({'rule': 'proposal-hyperlink', 'match': rel.get('Target', ''),
                                      'action': '对外方案不默认携带网站链接；核对是否为用户明确要求。'})
        layout_findings = []
        if layout == 'gov-enterprise-word':
            styles = ET.fromstring(package.read('word/styles.xml'))
            by_id = {s.get(W+'styleId'): s for s in styles.findall(W+'style')}

            def inherited(style_id, child, seen=None):
                seen = set() if seen is None else seen
                if style_id in seen or style_id not in by_id:
                    return None
                seen.add(style_id)
                style = by_id[style_id]
                found = style.find(child)
                if found is not None:
                    return found.get(W+'val')
                base = style.find(W+'basedOn')
                return inherited(base.get(W+'val'), child, seen) if base is not None else None

            titles = []
            for p in document.iter(W+'p'):
                style = p.find(W+'pPr/'+W+'pStyle')
                sid = style.get(W+'val') if style is not None else ''
                sname = inherited(sid, W+'name') or ''
                if sid == 'Title' or sname.lower() in {'title', '标题'}:
                    titles.append(p)
                    jc = p.find(W+'pPr/'+W+'jc')
                    align = jc.get(W+'val') if jc is not None else inherited(sid, W+'pPr/'+W+'jc')
                    if align != 'center':
                        layout_findings.append({'rule': 'word-title-center', 'action': '政企Word主标题应居中；检查段落与样式继承。'})
            if not titles:
                layout_findings.append({'rule': 'word-title-missing', 'action': '未识别原生Title主标题；人工确认主标题样式及居中。'})
        if layout == 'tianjin-contest-word':
            layout_findings.extend(contest_layout(package, document))
        link_findings = tianjin_review_links(content)
        main_relationships = {}
        if 'word/_rels/document.xml.rels' in package.namelist():
            main_relationships = {r.get('Id'): r.get('Target', '') for r in ET.fromstring(package.read('word/_rels/document.xml.rels'))}
        relationship_ns = '{http://schemas.openxmlformats.org/officeDocument/2006/relationships}'
        for hyperlink in document.iter(W+'hyperlink'):
            displayed = ''.join(t.text or '' for t in hyperlink.iter(W+'t')).strip()
            target = main_relationships.get(hyperlink.get(relationship_ns+'id'), '')
            if displayed.startswith('https://aiagent.tjtc.edu.cn/chat-temp/') and target != displayed:
                link_findings.append({'rule': 'contest-review-link-target', 'match': displayed,
                                      'action': 'Word显示的评审地址与实际超链接目标不同；两者都应逐字匹配平台复制的完整链接。'})
        for name in package.namelist():
            if name.startswith('word/') and name.endswith(('.xml', '.rels')):
                root = ET.fromstring(package.read(name))
                for node in root.iter():
                    for value in node.attrib.values():
                        link_findings.extend(tianjin_review_links(value))
                    if node.tag in (W+'instrText', W+'fldSimple') and node.text:
                        link_findings.extend(tianjin_review_links(node.text))
        # Deduplicate links found in visible text and their backing relationship.
        seen = set()
        for finding in link_findings:
            key = (finding['rule'], finding['match'])
            if key not in seen:
                seen.add(key)
                extra.append(finding)
        return content, extra, layout_findings


def contest_layout(package, document):
    """Tianjin contest Word rules: 黑体 headings without theme fonts, centered captions, team table."""
    findings = []
    styles = ET.fromstring(package.read('word/styles.xml'))
    by_id = {s.get(W+'styleId'): s for s in styles.findall(W+'style')}

    def chain(sid):
        seen = []
        while sid in by_id and sid not in seen:
            seen.append(sid)
            base = by_id[sid].find(W+'basedOn')
            sid = base.get(W+'val') if base is not None else None
        return [by_id[x] for x in seen]

    def fonts(node):
        f = node.find(W+'rPr/'+W+'rFonts') if node is not None else None
        return dict((k.split('}')[1], v) for k, v in f.attrib.items()) if f is not None else {}

    def heading(p):
        st = p.find(W+'pPr/'+W+'pStyle')
        sid = st.get(W+'val') if st is not None else ''
        names = [(s.find(W+'name').get(W+'val') if s.find(W+'name') is not None else '').lower() for s in chain(sid)]
        return sid, any(n == 'title' or n.startswith('heading') or n.startswith('标题') for n in names)

    reported = set()
    in_table = {id(x) for t in document.iter(W+'tbl') for x in t.iter(W+'p')}
    for p in document.iter(W+'p'):
        text = ''.join(t.text or '' for t in p.iter(W+'t')).strip()
        if not text:
            continue
        sid, is_heading = heading(p)
        if is_heading:
            for style in chain(sid):
                f = fonts(style)
                if any(k.endswith('Theme') or k == 'cstheme' for k in f if k != 'cstheme') or (f and not f.get('ascii')):
                    key = style.get(W+'styleId')
                    if key not in reported:
                        reported.add(key)
                        findings.append({'rule': 'contest-heading-theme-font', 'match': key,
                                         'action': '标题样式仍用主题字体（显示为Cambria/Calibri等英文字体）；样式与每个run的ascii/hAnsi/eastAsia都显式设为黑体。'})
            for r in p.iter(W+'r'):
                f = fonts(r)
                bad = [v for k, v in f.items() if k in ('ascii', 'hAnsi', 'eastAsia') and v != '黑体']
                if bad or any(k in ('asciiTheme', 'hAnsiTheme', 'eastAsiaTheme') for k in f):
                    findings.append({'rule': 'contest-heading-font', 'match': text[:30],
                                     'action': '标题文字的中西文字体都应为黑体，不能是主题字体或Times New Roman。'})
                    break
        if id(p) not in in_table and re.match(r'^(?:图|表)\s*\d{1,2}(?!\d)', text) and len(text) < 120:
            jc = p.find(W+'pPr/'+W+'jc')
            align = jc.get(W+'val') if jc is not None else None
            if align is None:
                for style in chain(sid):
                    j = style.find(W+'pPr/'+W+'jc')
                    if j is not None:
                        align = j.get(W+'val')
                        break
            if align != 'center':
                findings.append({'rule': 'contest-caption-center', 'match': text[:30], 'action': '图注、表注应居中。'})
    findings.extend(contest_structure(document, chain, heading, in_table))
    for table in document.iter(W+'tbl'):
        rows = [[''.join(t.text or '' for t in c.iter(W+'t')).strip() for c in r.findall(W+'tc')] for r in table.findall(W+'tr')]
        if not rows or '姓名' not in rows[0]:
            continue
        head = rows[0]
        duty = [i for i, h in enumerate(head) if h in ('职责', '分工', '工作内容', '实际贡献', '主要贡献')]
        for row in rows[1:]:
            if any(i < len(row) and not row[i] for i in duty):
                findings.append({'rule': 'contest-team-duty-blank', 'match': ' | '.join(row),
                                 'action': '团队表只有姓名留空；职责和工作内容按作品实际分工写好。'})
                break
    return findings


def contest_structure(document, chain, heading, in_table):
    """Alignment, numbering, spacing and filled project-name rules shared by contest documents."""
    findings = []
    hanzi_gap = re.compile(r'[一-鿿][ 　]+[一-鿿]')
    caption = re.compile(r'^(?:图|表)\s*\d')

    def style_name(style):
        name = style.find(W+'name')
        return (name.get(W+'val') if name is not None else '').lower()

    def align(p, sid):
        jc = p.find(W+'pPr/'+W+'jc')
        if jc is not None:
            return jc.get(W+'val')
        for style in chain(sid):
            j = style.find(W+'pPr/'+W+'jc')
            if j is not None:
                return j.get(W+'val')
        return None

    def indented(p, sid):
        for node in [p] + chain(sid):
            ind = node.find(W+'pPr/'+W+'ind')
            if ind is not None and any(ind.get(W+k) not in (None, '0') for k in ('firstLine', 'firstLineChars')):
                return True
        return False

    paragraphs = []
    for p in document.iter(W+'p'):
        text = ''.join(t.text or '' for t in p.iter(W+'t')).strip()
        st = p.find(W+'pPr/'+W+'pStyle')
        sid = st.get(W+'val') if st is not None else ''
        paragraphs.append((p, text, sid, id(p) in in_table, p.find('.//'+W+'drawing') is not None))
    body = [x for x in paragraphs if not x[3]]
    filled = [x for x in body if x[1]]
    report = bool(filled) and '技术说明与验证报告' in filled[0][1]
    if report:
        for p, text, sid, _, _ in filled[:2]:
            if len(text) < 80 and align(p, sid) != 'center':
                findings.append({'rule': 'contest-title-center', 'match': text[:30], 'action': '主标题和副标题行居中。'})
    unindented, blanks, pending = 0, 0, 0
    for index, (p, text, sid, _, drawing) in enumerate(body):
        if not text and not drawing:
            pending += 1
            continue
        blanks, pending = blanks + pending, 0
        is_heading = heading(p)[1]
        level_one = any(style_name(s) == 'heading 1' for s in chain(sid))
        if report and level_one and not re.match(r'^(?:[一二三四五六七八九十]+、|附)', text):
            findings.append({'rule': 'contest-heading-number', 'match': text[:30], 'action': '一级标题用“一、二、三……”编号。'})
        if re.match(r'^(?:[一二三四五六七八九十]+|\d+)[ 　]+\S', text):
            findings.append({'rule': 'contest-number-punctuation', 'match': text[:30], 'action': '编号后用顿号或点号，不用空格。'})
        if hanzi_gap.search(text) and not caption.match(text):
            findings.append({'rule': 'contest-space-separator', 'match': text[:30], 'action': '汉字之间不用空格分隔：并列用顿号，前后两部分用冒号或逗号。'})
        if caption.match(text) and hanzi_gap.search(re.sub(r'^(?:图|表)\s*\d+\s*', '', text)):
            findings.append({'rule': 'contest-space-separator', 'match': text[:30], 'action': '图注编号后空一格，标题内部用冒号或逗号，不再用空格分隔。'})
        if text == '项目详细介绍' or text == '项目名称：':
            findings.append({'rule': 'contest-project-name-blank', 'match': text, 'action': '作品内容的空要填项目名称（写在原下划线上）；只有人员身份字段留空。'})
        if (report and not is_heading and not drawing and len(text) > 40 and not caption.match(text)
                and align(p, sid) != 'center' and not indented(p, sid)):
            unindented += 1
    for p, text, sid, inside, _ in paragraphs:
        if inside and hanzi_gap.search(text):
            findings.append({'rule': 'contest-space-separator', 'match': text[:30], 'action': '表格里的并列词也用顿号，不用空格。'})
    if unindented:
        findings.append({'rule': 'contest-body-indent', 'match': f'{unindented}段', 'action': '正文段落首行缩进2字、两端对齐。'})
    if report and blanks >= 3:
        findings.append({'rule': 'contest-empty-spacing', 'match': f'{blanks}个空段落', 'action': '用段前段后控制间距，删除用来撑间距的空段落。'})
    return findings


def tianjin_review_links(content):
    """Check full Tianjin temporary URLs without claiming platform access was tested."""
    findings = []
    for match in re.finditer(r'https://aiagent\.tjtc\.edu\.cn/chat-temp/[^\s<>"\u0027，。；（）)\]}]+', content):
        url = match.group().replace('&amp;', '&')
        values = parse_qs(urlsplit(url).query).get('appid', [])
        if len(values) != 1 or not re.fullmatch(r'\d+-\d+', values[0]):
            findings.append({'rule': 'contest-review-link-appid', 'match': url,
                             'action': '天津临时评审链接必须保留平台复制的完整查询参数及唯一appid；回读登录可用未勾选、有效期为空，并在未登录状态验证。'})
    return findings


URL_PATTERN = re.compile(r'https?://[^\s<>"\'，。；、（）()\[\]{}【】]+')


def docx_hyperlink_targets(data):
    """Return external hyperlink targets stored in a DOCX package."""
    targets = []
    with zipfile.ZipFile(io.BytesIO(data)) as package:
        for name in package.namelist():
            if name.startswith('word/') and name.endswith('.rels'):
                for rel in ET.fromstring(package.read(name)):
                    if rel.get('Type', '').endswith('/hyperlink') and rel.get('TargetMode') == 'External':
                        targets.append(rel.get('Target', ''))
    return targets


def expected_link_findings(texts, expected):
    """Every URL in the deliverable must equal one verified URL copied from the platform."""
    findings, seen = [], set()
    for text in texts:
        for match in URL_PATTERN.finditer(text.replace('&amp;', '&')):
            url = match.group().rstrip('.,;:!?')
            if url in expected or url in seen:
                continue
            seen.add(url)
            base = url.split('?', 1)[0].split('#', 1)[0]
            related = [e for e in expected if e.startswith(url) or e.split('?', 1)[0].split('#', 1)[0] == base]
            if related:
                findings.append({'rule': 'link-incomplete', 'match': url, 'expected': related[0],
                                 'action': '这条链接和核对文件里的不一致（被截断、少了参数或改过）；从核对文件整条复制替换，正文和超链接目标都要改。'})
            else:
                findings.append({'rule': 'link-unverified', 'match': url,
                                 'action': '核对文件里没有这条链接；确认来源后整条加入核对文件，或从成品里删除。'})
    return findings


def inspect(content, profile='learner', markup=False):
    if markup:
        parser = VisibleText()
        parser.feed(content)
        content = ''.join(parser.parts)
    if not content.strip():
        raise ValueError('No visible draft text; provide the actual deliverable, not an empty export.')
    findings = []
    if profile in {'learner', 'external-proposal', 'competition'}:
        table = {'learner': PATTERNS, 'external-proposal': PROPOSAL_PATTERNS, 'competition': COMPETITION_PATTERNS}[profile]
        for number, line in enumerate(content.splitlines(), 1):
            for rule, pattern in table:
                match = re.search(pattern, line)
                if match:
                    findings.append({'rule': rule, 'textLine': number, 'match': match.group(),
                                     'excerpt': line[max(0, match.start()-35):match.end()+90],
                                     'action': {'learner': '核对是否为讲师指令；是则移出学员正文。引用、反例或用户明确要求需逐项说明。',
                                                'external-proposal': '核对是否为内部设计或来源说明；对外方案应写课程主题、应用场景与学习价值。引用或用户明确要求需逐项复核。',
                                                'competition': '评审成品只写给评委看：删掉填写提示、代做字样和非必须的澄清；“存在不足”栏目按字数要求简要写。'}[profile]})
    if profile == 'competition':
        findings.extend(tianjin_review_links(content))
    return findings


def _rect(value, name):
    if not (isinstance(value, (list, tuple)) and len(value) == 4 and all(isinstance(v, (int, float)) for v in value)):
        raise ValueError(f'{name} must be [x1, y1, x2, y2] in original-image pixels.')
    x1, y1, x2, y2 = (int(round(v)) for v in value)
    if x2 <= x1 or y2 <= y1:
        raise ValueError(f'{name} must have x2 > x1 and y2 > y1: {value}')
    return x1, y1, x2, y2


def _overlap(a, b):
    return a[0] < b[2] and a[2] > b[0] and a[1] < b[3] and a[3] > b[1]


def _clip(rect, width, height):
    x1, y1, x2, y2 = max(0, rect[0]), max(0, rect[1]), min(width, rect[2]), min(height, rect[3])
    return (x1, y1, x2, y2) if x2 > x1 and y2 > y1 else None


def _differs(pixel, base, threshold):
    return sum(abs(a - b) for a, b in zip(pixel[:3], base[:3])) > threshold


def _median(pixels):
    return tuple(sorted(p[i] for p in pixels)[len(pixels) // 2] for i in range(3))


def find_target(image, window, threshold=40):
    """Measure an element instead of estimating it from a shrunken preview: the bounding box of the pixels in
    `window` that differ from the colour of the window's border (courseware-style.md · 截图标注)."""
    x1, y1, x2, y2 = window
    px = image.load()
    base = _median([px[x, y] for x in range(x1, x2) for y in (y1, y2 - 1)] + [px[x, y] for y in range(y1, y2) for x in (x1, x2 - 1)])
    hits = [(x, y) for x in range(x1, x2) for y in range(y1, y2) if _differs(px[x, y], base, threshold)]
    if not hits:
        return None
    xs, ys = [h[0] for h in hits], [h[1] for h in hits]
    return min(xs), min(ys), max(xs) + 1, max(ys) + 1


def covered_share(image, rect, threshold=40):
    """Share of pixels under a label that are content (differ from the label area's own median colour).
    A label wholly on one flat colour (a dark title bar, a button) passes; label-on-mark catches marked ones."""
    x1, y1, x2, y2 = rect
    px = image.load()
    pixels = [px[x, y] for x in range(x1, x2) for y in range(y1, y2)]
    base = _median(pixels)
    return sum(_differs(p, base, threshold) for p in pixels) / len(pixels)


def drawn_edges(original, annotated, box, offset, threshold=40, band=3, colour=None):
    """Which edges of the declared box are not visibly drawn on the finished image (fewer than half of the pixels
    in a thin band along that edge changed from the original)."""
    po, pa = original.load(), annotated.load()
    dx, dy = offset
    x1, y1, x2, y2 = box
    edges = {'left': [(x, y) for x in range(x1 - band, x1 + band + 1) for y in range(y1, y2)],
             'right': [(x, y) for x in range(x2 - 1 - band, x2 + band) for y in range(y1, y2)],
             'top': [(x, y) for y in range(y1 - band, y1 + band + 1) for x in range(x1, x2)],
             'bottom': [(x, y) for y in range(y2 - 1 - band, y2 + band) for x in range(x1, x2)]}
    missing = []
    for edge, points in edges.items():
        lines, hit = {}, {}
        for x, y in points:
            if not (0 <= x < original.width and 0 <= y < original.height):
                continue
            key = y if edge in ('left', 'right') else x
            lines[key] = True
            drawn = pa[x + dx, y + dy]
            if _differs(po[x, y], drawn, threshold) and (colour is None or not _differs(drawn, colour, 120)):
                hit[key] = True
        if not lines or len(hit) < len(lines) / 2:
            missing.append(edge)
    return missing


def check_annotations(path, crops=None, tolerance=4, threshold=40, content_share=0.02):
    """Screenshot annotation spec (JSON): {"image": original screenshot, "annotated": finished image,
    "offset": [dx, dy] where the original sits inside the finished image (default [0, 0]), "marks": [{"name",
    "find" or "target", "box", "labels": [...]}]}; every rectangle is [x1, y1, x2, y2] in original-image pixels,
    labels may lie outside the original (a blank band added around it). Checks that each box is drawn where the
    spec says and hugs its measured target within `tolerance` px, and that no label sits on content of the original
    or on any mark; with crops, writes each box enlarged three times for the by-eye look that still has to follow."""
    from PIL import Image, ImageDraw
    spec_path = Path(path)
    spec = json.loads(spec_path.read_text(encoding='utf-8-sig'))
    if not isinstance(spec, dict) or 'image' not in spec:
        raise ValueError('Spec must be a JSON object with "image" (the original screenshot) and "marks".')
    image_path = (spec_path.parent / spec['image']).resolve()
    original = Image.open(image_path).convert('RGB')
    width, height = original.size
    annotated, annotated_path = None, None
    offset = tuple(int(v) for v in spec.get('offset', [0, 0]))
    if spec.get('annotated'):
        annotated_path = (spec_path.parent / spec['annotated']).resolve()
        annotated = Image.open(annotated_path).convert('RGB')
    marks = spec.get('marks') or []
    if not isinstance(marks, list) or not marks or not all(isinstance(m, dict) for m in marks):
        raise ValueError('Spec "marks" must be a non-empty list of objects, one per box drawn on the screenshot.')
    if crops:
        repo = Path(__file__).resolve().parents[3]
        out = Path(crops).resolve()
        if out == repo or repo in out.parents:
            raise ValueError('Crops are enlarged screenshots that may show accounts and paths; write them outside the repository.')
    findings, measured, written, unmeasured, unmatched_colour = [], [], [], [], []
    if annotated is not None and offset == (0, 0) and annotated.width >= 1.5 * width and annotated.height >= 1.5 * height:
        findings.append({'rule': 'annotation-scaled', 'size': [annotated.width, annotated.height], 'original': [width, height],
                         'message': '成图像是把原图整体放大过：先在原尺寸上标，或者把 image 换成同样放大后的未标注图，坐标按它写。'})
        annotated = None
    if annotated is not None and (offset[0] < 0 or offset[1] < 0 or annotated.width < width + offset[0] or annotated.height < height + offset[1]):
        findings.append({'rule': 'annotation-size-mismatch', 'size': [annotated.width, annotated.height], 'original': [width, height],
                         'offset': list(offset), 'message': '成图装不下原图：成图被缩放过，或 offset 写错；坐标要按原图像素写。'})
        annotated = None
    if annotated is None and not any(f['rule'] in ('annotation-size-mismatch', 'annotation-scaled') for f in findings):
        findings.append({'rule': 'annotation-no-annotated-image', 'message': '没给标好的成图（annotated），核不了实际画的框和说明文件是否一致。'})
    entries, mark_colours = [], {}
    for i, mark in enumerate(marks, 1):
        name = str(mark.get('name') or i)
        colour = mark.get('color', spec.get('color'))
        if colour is not None:
            if not (isinstance(colour, list) and len(colour) == 3 and all(isinstance(v, int) for v in colour)):
                raise ValueError(f'{name}.color must be [r, g, b].')
            mark_colours[name] = tuple(colour)
        else:
            unmatched_colour.append(name)
        box = _rect(mark.get('box'), f'{name}.box')
        labels = [_rect(r, f'{name}.labels') for r in mark.get('labels', [])]
        if 'find' in mark:
            window = _rect(mark['find'], f'{name}.find')
            inside = _clip(window, width, height)
            if inside != window:
                findings.append({'rule': 'annotation-outside-image', 'mark': name, 'what': 'find', 'rect': list(window),
                                 'message': f'find 窗口超出原图 {width}×{height}：坐标多半是从缩小的预览图上估的。'})
            target = find_target(original, inside, int(mark.get('threshold', threshold))) if inside else None
            if target is None:
                if inside:
                    findings.append({'rule': 'annotation-target-not-found', 'mark': name,
                                     'message': 'find 窗口里找不到和底色不同的像素：窗口没框到目标，或目标和底色太接近，改用原图网格读数后手填 target。'})
                continue
        else:
            target = _rect(mark.get('target'), f'{name}.target')
            unmeasured.append(name)
        entries.append((name, target, box, labels))
        measured.append({'mark': name, 'target': list(target), 'box': list(box), 'measuredBy': 'find' if 'find' in mark else 'hand'})
    for name, target, box, labels in entries:
        for rect, what in ((target, 'target'), (box, 'box')):
            if _clip(rect, width, height) != rect:
                findings.append({'rule': 'annotation-outside-image', 'mark': name, 'what': what, 'rect': list(rect),
                                 'message': f'{what} 超出原图 {width}×{height}：坐标多半是从缩小的预览图上估的。'})
        gaps = {'left': target[0] - box[0], 'top': target[1] - box[1], 'right': box[2] - target[2], 'bottom': box[3] - target[3]}
        off = {k: v for k, v in gaps.items() if abs(v) > tolerance}
        if off:
            findings.append({'rule': 'annotation-box-off-target', 'mark': name, 'pixels': off,
                             'message': f'框的边离目标边缘超过 {tolerance} 像素（正数是往外，负数是往里切进目标）：往外会压到相邻的行、跑到卡片外，往里会切掉目标。'})
        if annotated is not None:
            colour = mark_colours.get(name)
            missing = drawn_edges(original, annotated, box, offset, threshold, colour=colour)
            if missing:
                findings.append({'rule': 'annotation-box-not-drawn', 'mark': name, 'edges': missing,
                                 'message': '成图上这几条边没有画框：实际画的框和说明文件里的 box 对不上，说明文件里的数不是画图用的那组数。'})
        for rect in labels:
            for other, o_target, o_box, o_labels in entries:
                hits = [w for w, r in (('target', o_target), ('box', o_box)) if _overlap(rect, r)]
                hits += ['label' for r in o_labels if r is not rect and _overlap(rect, r)]
                if hits:
                    findings.append({'rule': 'annotation-label-on-mark', 'mark': name, 'rect': list(rect), 'on': f'{other}:{"/".join(sorted(set(hits)))}',
                                     'message': '编号或说明压在框、目标或别的标签上。'})
            inside = _clip(rect, width, height)
            if inside:
                share = covered_share(original, inside, threshold)
                if share > content_share:
                    findings.append({'rule': 'annotation-label-covers-content', 'mark': name, 'rect': list(rect), 'share': round(share, 3),
                                     'message': '编号或说明放在原图有内容的地方，会压住字：挪到空白处或图外的空白带。'})
    if crops:
        out.mkdir(parents=True, exist_ok=True)
        for item in measured:
            if annotated is not None:
                canvas, (dx, dy) = annotated.copy(), offset
            else:
                canvas, (dx, dy) = original.copy(), (0, 0)
                ImageDraw.Draw(canvas).rectangle([item['box'][0], item['box'][1], item['box'][2] - 1, item['box'][3] - 1], outline=(255, 0, 0), width=2)
            x1, y1, x2, y2 = item['box']
            area = (max(0, x1 + dx - 40), max(0, y1 + dy - 40), min(canvas.width, x2 + dx + 40), min(canvas.height, y2 + dy + 40))
            crop = canvas.crop(area)
            crop = crop.resize((crop.width * 3, crop.height * 3), Image.NEAREST)
            target_file = out / f'{spec_path.stem}-{item["mark"]}.png'
            crop.save(target_file)
            written.append(str(target_file))
    return {'artifact': str(spec_path), 'image': str(image_path), 'sha256': hashlib.sha256(image_path.read_bytes()).hexdigest(),
            'annotatedSha256': hashlib.sha256(annotated_path.read_bytes()).hexdigest() if annotated_path else None,
            'profile': 'annotations', 'marks': measured, 'handMeasured': unmeasured, 'noColour': unmatched_colour, 'crops': written,
            'status': 'needs_revision_or_review' if findings else 'no_pattern_found_requires_semantic_review',
            'findings': findings, 'approved': False,
            'note': '只核对坐标：框画在说明文件写的位置、贴住目标、标签不压字不压框。手填 target 的（handMeasured）脚本无法确认量得对；没写框颜色的（noColour）只核到边上像素变了，整图压暗、调色会被当成画了框；框的是不是该讲的那一个、成图好不好看，仍要逐张看 crops。'}


def check(path, profile='learner', layout=None, links=None, crops=None):
    if profile == 'annotations':
        return check_annotations(path, crops)
    data = Path(path).read_bytes()
    suffix = Path(path).suffix.lower()
    extra, layout_findings = [], []
    if suffix == '.docx':
        content, extra, layout_findings = docx_content(data, layout)
    else:
        if layout:
            raise ValueError('Word layout checking requires a .docx artifact.')
        content = data.decode('utf-8-sig')
    findings = inspect(content, profile, suffix in {'.xml', '.html', '.htm'})
    if profile == 'external-proposal':
        findings.extend(f for f in extra if f['rule'] == 'proposal-hyperlink')
    if profile == 'competition':
        for f in extra:
            if f['rule'].startswith('contest-review-link') and not any(x['rule'] == f['rule'] and x.get('match') == f.get('match') for x in findings):
                findings.append(f)
    findings.extend(layout_findings)
    if links is not None:
        expected = {line.strip() for line in Path(links).read_text(encoding='utf-8-sig').splitlines()
                    if line.strip() and not line.strip().startswith('#')}
        if not expected:
            raise ValueError('Link list is empty; put each verified URL on its own line.')
        texts = [content] + (docx_hyperlink_targets(data) if suffix == '.docx' else [])
        findings.extend(expected_link_findings(texts, expected))
    return {'artifact': str(path), 'sha256': hashlib.sha256(data).hexdigest(), 'profile': profile,
            'status': 'needs_revision_or_review' if findings else 'no_pattern_found_requires_semantic_review',
            'findings': findings, 'approved': False,
            'note': 'textLine为抽取正文行号；需核对原稿。未检测事实、媒体、目标位置或语义完整性；不得据此宣称交付合格。'}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('artifact', type=Path)
    parser.add_argument('--profile', choices=['learner', 'instructor', 'general', 'external-proposal', 'competition', 'annotations'], default='learner')
    parser.add_argument('--layout', choices=['gov-enterprise-word', 'tianjin-contest-word'])
    parser.add_argument('--links', type=Path, help='verified URL list, one per line; every URL in the artifact must match one exactly')
    parser.add_argument('--crops', type=Path, help='annotations profile: folder for each box enlarged three times')
    args = parser.parse_args()
    try:
        result = check(args.artifact, args.profile, args.layout, args.links, args.crops)
        print(json.dumps(result, ensure_ascii=False, indent=2))
        raise SystemExit(1 if result['findings'] else 0)
    except (OSError, UnicodeError, ValueError, KeyError, TypeError, zipfile.BadZipFile, ET.ParseError) as exc:
        print(json.dumps({'status': 'unreadable', 'approved': False, 'error': str(exc)}, ensure_ascii=False))
        raise SystemExit(2)
