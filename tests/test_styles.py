import re
import tempfile
import unittest
from pathlib import Path

BASE = Path(__file__).resolve().parents[1] / "assets/resume-template.html"
from scripts.check_resume import check


class Styles(unittest.TestCase):
    def test_shared_editor_and_contact(self):
        script = BASE.read_text().split('<script>')[-1].split('</script>')[0]
        self.assertIn('btnSave', script)
        with tempfile.TemporaryDirectory() as tmp:
            doc = BASE.read_text()
            self.assertIn(script, doc)
            self.assertNotIn('counter(chapter', doc)
            path = Path(tmp) / 'resume.html'
            path.write_text(doc)
            result = check(path)
            self.assertFalse(result.fails, result.fails)
            self.assertFalse(any('缺少标签' in w for w in result.warns))

    def test_optional_location(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / 'contact.html'
            doc = BASE.read_text()
            start = doc.index('电话：')
            end = doc.index('</div>', start)
            self.assertNotIn('现居：', doc[start:end])
            for idx in (None, end, start):
                path.write_text(doc if idx is None else doc[:idx] + '现居：杭州 ' + doc[idx:])
                errors = check(path, strict=True).fails
                self.assertEqual(any('报头顺序' in e for e in errors), idx == start)

    def test_unlabelled_details(self):
        doc = re.sub(r'(<div class="contact edit"[^>]*>).*?</div>',
                     r'\1杭州 13800000000 first.last@example.org example.ink</div>', BASE.read_text())
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / 'invalid.html'
            path.write_text(doc.replace('>工作经历</h2>', '>01 工作经历</h2>'))
            fails = check(path, strict=True).fails
            self.assertEqual(sum('缺少标签' in w for w in fails), 3)
            self.assertTrue(any('城市' in w for w in fails))
            self.assertTrue(any('装饰性编号' in w for w in fails))
