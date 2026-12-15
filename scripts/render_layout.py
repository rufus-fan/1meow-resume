"""Apply a bundled layout to the base template or an existing 1meow resume."""
import argparse
import re
from pathlib import Path

ASSETS = Path(__file__).resolve().parents[1] / "assets"
BASE = ASSETS / "resume-template.html"


LAYOUTS = ("classic", "business", "timeline", "executive", "swiss", "doodle", "navy", "apple", "clean")
SECTION = r'<section class="sec"[^>]*>.*?</section>'


def structure(main, layout):
    # Keep positions in the document so edits survive a round trip.
    rail = re.search(r'<aside class="rail">(.*?)</aside>', main, re.S)
    if rail:
        header, _, body = rail[1].partition("</header>")
        blocks = re.findall(SECTION, body, re.S)
        main = main.replace(rail[0], header + "</header>", 1)
        for index, block in enumerate(blocks):
            marker = f"<!--rail-{index}-->"
            if marker in main:
                main = main.replace(marker, block, 1)
            else:
                main = main.replace("</main>", block + "</main>")
        main = re.sub(r'<!--rail-\d+-->', '', main)
    main = main.replace('<div class="brief">', '').replace('<!--end-brief--></div>', '')
    if layout == "executive":
        return re.sub(SECTION, lambda m: '<div class="brief">' + m[0] +
                      '<!--end-brief--></div>' if '>个人总结</h2>' in m[0] else m[0], main, flags=re.S)
    if layout not in ("swiss", "navy"):
        return main
    header = re.search(r'<header class="masthead">.*?</header>', main, re.S)
    if not header:
        raise ValueError("双栏模板需要标准 masthead 报头")
    side = []

    def move(match):
        opening = match[0].split(">", 1)[0]
        titles = {"教育经历", "教育背景", "专业技能", "技能特长", "语言能力"}
        if layout == "swiss":
            titles.add("个人总结")
        title = re.search(r'<h2[^>]*>(.*?)</h2>', match[0], re.S)
        default_side = title and title[1].strip() in titles
        if 'data-column="main"' in opening or (
                'data-column="side"' not in opening and not default_side):
            return match[0]
        side.append(match[0])
        return f"<!--rail-{len(side)-1}-->"

    main = re.sub(SECTION, move, main, flags=re.S)
    return main.replace(header[0], '<aside class="rail">' + header[0] + ''.join(side) + '</aside>', 1)


def render(layout, source=BASE):
    shell = BASE.read_text(encoding="utf-8")
    content = source.read_text(encoding="utf-8")
    content = re.sub(r'<main class="page" style="(?:zoom:[^"]*)?">', '<main class="page">', content)
    for pattern in (r'<main class="page">.*?</main>', r'<title>.*?</title>'):
        matches = re.findall(pattern, content, re.S)
        if len(matches) != 1:
            raise ValueError("需要标准 1meow 简历，含一个 main.page 和一个 title")
        shell = re.sub(pattern, lambda _: structure(matches[0], layout) if pattern.startswith("<main") else matches[0], shell, count=1, flags=re.S)
    if layout == "classic":
        return shell
    if layout not in LAYOUTS:
        raise ValueError(layout)
    css = (ASSETS / "layouts" / (layout + ".css")).read_text(encoding="utf-8")
    return shell.replace("</style>", css + "</style>", 1).replace(
        "想要米色纸面：勾选「背景图形」；不勾选就是纯白纸面", "请勾选「背景图形」保留侧栏或报头底色" if layout in ("navy", "apple") else "白底版式，无需开启「背景图形」")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--layout", choices=LAYOUTS, required=True)
    parser.add_argument("--source", type=Path, default=BASE)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    html = render(args.layout, args.source)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("x", encoding="utf-8") as dest:
        dest.write(html)
