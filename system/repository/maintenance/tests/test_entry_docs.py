"""Entry documents keep the structure other checks rely on.

Kept from the 2026-09-28 real-task regression when the keyword router was removed (2026-12-01):
these never depended on the router, only on the files AIs read.
"""
import json
import re
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from context_common import ROOT


class EntryDocs(unittest.TestCase):
    def test_every_agents_table_link_exists(self):
        text = (ROOT / 'AGENTS.md').read_text(encoding='utf-8')
        for target in re.findall(r'\]\(([^)#:]+\.md)\)', text):
            self.assertTrue((ROOT / target).is_file(), target)

    def test_brain_auto_distill_rule_has_one_home(self):
        home = (ROOT / 'system/repository/ingestion-workflow.md').read_text(encoding='utf-8')
        self.assertIn('### 建委大脑自动提炼', home)
        for rel in ['AGENTS.md', 'brain/README.md']:
            text = (ROOT / rel).read_text(encoding='utf-8')
            self.assertIn('ingestion-workflow.md#建委大脑自动提炼', text, rel)
            self.assertNotIn('先查重，已有就不写', text, rel)

    def test_expression_source_anchors_resolve(self):
        text = (ROOT / 'system/expression/corrections.md').read_text(encoding='utf-8')
        for heading in ['## 来源表', '### 外部表达参考', '## 好材料怎样提炼成可用方法']:
            self.assertIn('\n' + heading + '\n', text)
        for code in ['| T1 |', '| G1 |', '| O2 |', '| F8 |']:
            self.assertIn(code, text)

    def test_video_common_write_and_trigger_table_covers_every_folder(self):
        # 2026-11-24: 建委 asked every folder in video/common to have its write and trigger rules.
        # The example sentences in the last column live on in route-cases.json.
        base = 'work/domains/design/video/common/'
        text = (ROOT / base / 'README.md').read_text(encoding='utf-8')
        section = text.split('## 写入与触发', 1)[1].split('\n## ', 1)[0]
        rows = [line for line in section.splitlines() if line.startswith('| [')]
        folders = {re.match(r'\| \[([\w-]+)/\]', line).group(1) for line in rows}
        actual = {p.name for p in (ROOT / base).iterdir() if p.is_dir()}
        self.assertEqual(folders, actual, 'every folder needs one row, and only real folders')
        cases = json.loads((ROOT / 'system/repository/navigation/route-cases.json').read_text(encoding='utf-8'))
        tasks = {c['task'] for c in cases['cases']}
        for line in rows:
            examples = re.findall(r'“([^”]+)”', line.rstrip().rstrip('|').split('|')[-1])
            self.assertTrue(examples, line[:30])
            # The README says these examples are in the regression set; keep that claim true.
            for example in examples:
                self.assertIn(example, tasks, f'例句没收进 route-cases.json: {example}')


if __name__ == '__main__':
    unittest.main()
