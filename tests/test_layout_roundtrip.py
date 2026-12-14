import re
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from render_layout import BASE, render


class LayoutRoundTrip(unittest.TestCase):
    def test_switch_without_losing_edits_or_stacking_styles(self):
        original = BASE.read_text(encoding="utf-8").replace("林知远", "测试姓名")
        with tempfile.TemporaryDirectory() as folder:
            source = Path(folder) / "edited.html"
            source.write_text(original, encoding="utf-8")
            for name in ("business", "timeline", "business", "classic"):
                output = render(name, source)
                self.assertEqual(re.findall(r"<main.*?</main>|<title>.*?</title>", output, re.S),
                                 re.findall(r"<main.*?</main>|<title>.*?</title>", original, re.S))
                self.assertEqual(output, render(name).replace("林知远", "测试姓名"))
                source.write_text(output, encoding="utf-8")
            self.assertEqual(output, original)


if __name__ == "__main__":
    unittest.main()
