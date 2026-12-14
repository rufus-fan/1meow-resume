"""Apply a bundled layout to the base template or an existing 1meow resume."""
import argparse
import re
from pathlib import Path

ASSETS = Path(__file__).resolve().parents[1] / "assets"
BASE = ASSETS / "resume-template.html"


def render(layout, source=BASE):
    shell = BASE.read_text(encoding="utf-8")
    content = source.read_text(encoding="utf-8")
    for pattern in (r'<main class="page">.*?</main>', r'<title>.*?</title>'):
        matches = re.findall(pattern, content, re.S)
        if len(matches) != 1:
            raise ValueError("需要标准 1meow 简历，含一个 main.page 和一个 title")
        shell = re.sub(pattern, lambda _: matches[0], shell, count=1, flags=re.S)
    if layout == "classic":
        return shell
    if layout not in ("business", "timeline"):
        raise ValueError(layout)
    css = (ASSETS / "layouts" / (layout + ".css")).read_text(encoding="utf-8")
    return shell.replace("</style>", css + "</style>", 1).replace(
        "想要米色纸面：勾选「背景图形」；不勾选就是纯白纸面", "白底版式，无需开启「背景图形」")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--layout", choices=["classic", "business", "timeline"], required=True)
    parser.add_argument("--source", type=Path, default=BASE)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    html = render(args.layout, args.source)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("x", encoding="utf-8") as dest:
        dest.write(html)
