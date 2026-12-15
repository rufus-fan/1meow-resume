import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class LayoutTest(unittest.TestCase):
    def test_round_trip(self):
        with tempfile.TemporaryDirectory() as folder:
            source = ROOT / 'assets/resume-template.html'
            original = source.read_text(encoding='utf-8')
            for layout in ('business', 'swiss', 'executive', 'swiss', 'timeline', 'doodle', 'classic'):
                dest = Path(folder) / (source.stem + layout + '.html')
                cmd = [sys.executable, ROOT / 'scripts/render_layout.py',
                       '--source', source, '--layout', layout, dest]
                subprocess.run(cmd, check=True)
                html = dest.read_text(encoding='utf-8')
                if layout == 'swiss':
                    rail, rest = html.split('</aside>')
                    self.assertIn('<aside class="rail">', rail)
                    self.assertIn('教育经历</h2>', rail)
                    self.assertIn('工作经历</h2>', rest)
                elif layout == 'executive':
                    self.assertIn('<div class="brief">', html)
                    self.assertNotIn('<aside', html)
                else:
                    self.assertEqual(original.split('<main')[1].split('</main>')[0],
                                 html.split('<main')[1].split('</main>')[0])
                if layout == 'classic':
                    self.assertEqual(original, html)
                else:
                    css = ROOT / 'assets/layouts' / (layout + '.css')
                    self.assertIn(css.read_text(encoding='utf-8'), html)
                self.assertNotEqual(subprocess.run(cmd, capture_output=True).returncode, 0)
                source = dest


if __name__ == '__main__':
    unittest.main()
