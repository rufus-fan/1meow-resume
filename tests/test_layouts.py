import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class LayoutTest(unittest.TestCase):
    def test_model_instructions(self):
        for path in ('SKILL.md', 'references/html-output.md'):
            text = (ROOT / path).read_text()
            for term in ('简约', '苹果风', '深蓝双栏', '已保存简历全文', '最新经历库', '目标岗位', '另存'):
                self.assertIn(term, text)
            for term in ('v0', 'render_layout.py', '--source'):
                self.assertNotIn(term, text)

    def test_template_assets(self):
        guide = (ROOT / 'references/html-output.md').read_text()
        for name, selector in [('apple', '.masthead'), ('navy', '.rail')]:
            path = f'assets/layouts/{name}.css'
            self.assertIn(path, guide)
            self.assertIn(selector, (ROOT / path).read_text())
        self.assertIn('<aside class="rail">', guide)
        section = (ROOT / 'README.md').read_text().split('## 简历版式', 1)[1].split('\n## ', 1)[0]
        self.assertEqual(section.count('- **'), 3)
        for name in ('简约', '深蓝双栏', '苹果风'):
            self.assertIn(f'- **{name}**', section)
