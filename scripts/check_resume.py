#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""简历 HTML 结构检查。

用法：
    python3 scripts/check_resume.py 简历/张三-示例科技.html
    python3 scripts/check_resume.py --strict 简历/张三-示例科技.html
    python3 scripts/check_resume.py --strict --json 简历/张三-示例科技.html

基于标准库 html.parser 解析 DOM，检查：
- 模板标识与 main.page 唯一性
- 工具栏控件与黑/蓝改色按钮
- @page A4 与打印隐藏 .bar
- 可编辑块、无外部脚本/样式依赖、无禁用内联样式、无 <ul>/<li>
- 板块顺序、空板块/乱码拦截、实习/个人项目单列、正文加粗统计与非阻断提醒、空 .ctx 行
- 早期公司要点条数（≤3）、日期格式、窄栏行长/总结长度与大段 .keep 推页风险提示
- 模板示例残留、照片路径与页面标题

--strict 用于交付前门禁：模板示例残留、未替换标题、早期公司超 3 条会直接失败；
普通模式只提示，方便边写边查。--json 输出不含个人正文的机读摘要，便于可追溯留档。

退出码：0 = 通过（可有警告）；1 = 有必须修复的问题；2 = 用法/文件错误。
"""

from datetime import datetime, timezone
from html.parser import HTMLParser
import json
import re
import sys
from pathlib import Path
from typing import Dict, List, Optional, Tuple

VERSION = "2.1"
NARROW_TEMPLATES = {"business-blue"}
NARROW_SUMMARY_CHAR_LIMIT = 160
NARROW_ROLE_CHAR_LIMIT = 24
LARGE_KEEP_CHAR_LIMIT = 260
LARGE_KEEP_BULLET_LIMIT = 4
KNOWN_TEMPLATES = {
    "classic-single",
    "apple-clean",
    "business-blue",
    "swiss-grid",
    "ribbon-blue",
    "mono-terminal",
}

REQUIRED_IDS = [
    "bar",
    "btnSave",
    "btnDownload",
    "btnPrint",
    "btnUndo",
    "btnRedo",
    "btnBold",
    "btnItalic",
    "btnIndent",
    "btnOutdent",
    "showPhoto",
    "cropper",
    "btnZoom",
    "status",
    "btnDiscard",
]

PLACEHOLDERS = [
    "林知远",
    "示例科技",
    "示例网络",
    "示例大学",
    "13800000000",
    "lin.zhiyuan@example.com",
]

TEMPLATE_SAMPLES = [
    "智能补货助手",
    "缺货率由 12% 降至 6%",
    "库存周转由 1.8 次提升至 2.4 次",
    "月活用户提升 40%",
    "服务 800+ 家门店",
    "8 万+ 新用户",
    "籍贯杭州",
    "example.com",
    "核心接口 P99 耗时由 420ms 降至 45ms",
]

VOID_TAGS = {
    "area",
    "base",
    "br",
    "col",
    "embed",
    "hr",
    "img",
    "input",
    "link",
    "meta",
    "param",
    "source",
    "track",
    "wbr",
}

FORBIDDEN_INLINE_CSS = re.compile(
    r"(?:^|;)\s*(?:font-size|font-family|line-height|letter-spacing|margin|padding|color|font-weight|text-decoration)\s*:",
    re.I,
)
INTERN_ROLE_RE = re.compile(r"(?:实习生(?:\s*[（(][^）)]*[）)])?|[（(]实习[)）]|/实习|实习)$")
PERSONAL_PROJECT_RE = re.compile(r"个人项目")


class Node:
    def __init__(self, tag: str, attrs: Dict[str, str]) -> None:
        self.tag = tag
        self.attrs = attrs
        self.classes = set((attrs.get("class") or "").split())
        self.children: List["Node"] = []
        self.contents: List[object] = []

    def append_child(self, child: "Node") -> None:
        self.children.append(child)
        self.contents.append(child)

    def append_text(self, s: str) -> None:
        self.contents.append(s)

    def full_text(self) -> str:
        buf: List[str] = []
        for item in self.contents:
            if isinstance(item, str):
                buf.append(item)
            else:
                buf.append(item.full_text())
        return "".join(buf)

    def find_all(self, tag: Optional[str] = None, cls: Optional[str] = None) -> List["Node"]:
        res: List[Node] = []
        for ch in self.children:
            if (tag is None or ch.tag == tag) and (cls is None or cls in ch.classes):
                res.append(ch)
            res.extend(ch.find_all(tag, cls))
        return res

    def find_first(self, tag: Optional[str] = None, cls: Optional[str] = None) -> Optional["Node"]:
        for ch in self.children:
            if (tag is None or ch.tag == tag) and (cls is None or cls in ch.classes):
                return ch
            hit = ch.find_first(tag, cls)
            if hit is not None:
                return hit
        return None


class DOMBuilder(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.root = Node("document", {})
        self.stack: List[Node] = [self.root]
        self.comments: List[str] = []
        self.styles: List[str] = []
        self.all_nodes: List[Node] = []
        self._in_style = False
        self._style_buf: List[str] = []

    def handle_starttag(self, tag: str, attrs: List[Tuple[str, Optional[str]]]) -> None:
        t = tag.lower()
        attr_map = {k.lower(): (v if v is not None else "") for k, v in attrs}
        node = Node(t, attr_map)
        self.stack[-1].append_child(node)
        self.all_nodes.append(node)
        if t == "style":
            self._in_style = True
            self._style_buf = []
        if t not in VOID_TAGS:
            self.stack.append(node)

    def handle_startendtag(self, tag: str, attrs: List[Tuple[str, Optional[str]]]) -> None:
        t = tag.lower()
        attr_map = {k.lower(): (v if v is not None else "") for k, v in attrs}
        node = Node(t, attr_map)
        self.stack[-1].append_child(node)
        self.all_nodes.append(node)

    def handle_endtag(self, tag: str) -> None:
        t = tag.lower()
        if t == "style" and self._in_style:
            self.styles.append("".join(self._style_buf))
            self._in_style = False
            self._style_buf = []
        for idx in range(len(self.stack) - 1, 0, -1):
            if self.stack[idx].tag == t:
                del self.stack[idx:]
                break

    def handle_data(self, data: str) -> None:
        if self._in_style:
            self._style_buf.append(data)
        self.stack[-1].append_text(data)

    def handle_comment(self, data: str) -> None:
        self.comments.append(data.strip())


def extract_media_blocks(css_text: str, media_query: str) -> List[str]:
    clean = re.sub(r"/\*.*?\*/", "", css_text, flags=re.S)
    blocks: List[str] = []
    for m in re.finditer(rf"@media\s+{media_query}\s*\{{", clean, re.I):
        depth = 1
        i = m.end()
        while i < len(clean) and depth > 0:
            if clean[i] == "{":
                depth += 1
            elif clean[i] == "}":
                depth -= 1
            i += 1
        blocks.append(clean[m.end() : i - 1])
    return blocks


# Only mask bounded names. Never exempt an entire class, tag or paragraph.
LABEL_PREFIX = re.compile(r"^\s*([^：:\n　]{1,24}?)(?:[：:]|　+)")
PRODUCT_NAME = re.compile(r"「([^「」\n]{1,24})」")
RESULT_SIGNAL = re.compile(
    r"(?:^|\s)\d+(?:[.,]\d+)?\s*$|[,，。；;！!？?：:%％↑↓→+＝=]|\d[\d,.]*\s*(?:万|亿|千|元|倍|人|家|单|天|小时|分钟|次|个|款|套|项|秒|年)"
    r"|提升|提高|降低|下降|缩短|减少|增加|翻倍|减半|翻番|达成|通过.{0,8}验收|获批|投入使用|正式投产|突破|节省|节约|实现|达到|超过|落地成功|成功上线|已上线|按时交付|完成交付|顺利交付|扭亏|节支|增收|获奖"
    r"|(?:增长|覆盖|新增|服务|累计|完成|转化|上线|带来|营收|盈利|创收|降本|提效)\s*[约近超数百千万亿一二三四五六七八九十两\d]"
)


def is_short_name(text: str) -> bool:
    text = text.strip()
    return (0 < len(text) <= 24 and bool(re.search(r"[A-Za-z一-龥]", text))
            and not RESULT_SIGNAL.search(text))


def body_emphasis(p_node: Node) -> Tuple[str, List[str]]:
    """Return body text and emphasized runs, excluding structural names."""
    parts = []
    mask = []

    def visit(node, bold=False):
        bold = bold or node.tag in ("b", "strong") or bool(re.search(
            r"font-weight\s*:\s*(?:bold|[6-9]00)", node.attrs.get("style", ""), re.I))
        if node.tag == "br":
            parts.append("\n")
            mask.append(False)
        for item in node.contents:
            if isinstance(item, str):
                parts.append(item)
                mask.extend([bold] * len(item))
            else:
                visit(item, bold)

    visit(p_node)
    text = "".join(parts)
    chars = list(text)

    def exclude(start, end):
        chars[start:end] = [" "] * (end - start)
        mask[start:end] = [False] * (end - start)

    prefix = LABEL_PREFIX.match(text)
    if (prefix and is_short_name(prefix[1])
            and (not any(mask[:prefix.end()]) or
                 all(mask[i] for i in range(*prefix.span(1)) if not text[i].isspace()))):
        exclude(0, prefix.end())
    elif ("plain" in p_node.classes and is_short_name(text) and "\n" not in text.strip()
          and (not any(mask) or all(b for c, b in zip(text, mask) if not c.isspace()))):
        return "", []
    for match in PRODUCT_NAME.finditer(text):
        if is_short_name(match[1]):
            exclude(*match.span())
    marked = "".join(c if b else "\0" for c, b in zip(chars, mask))
    runs = [part.strip() for part in marked.split("\0") if part.strip()]
    return "".join(chars).strip(), runs


def has_bold_marker(p_node: Node) -> bool:
    return bool(body_emphasis(p_node)[1])


class Result:
    def __init__(self, strict: bool) -> None:
        self.strict = strict
        self.template_id = "unknown"
        self.bold_points = 0
        self.fails: List[str] = []
        self.warns: List[str] = []
        self.passes: List[str] = []

    def fail(self, msg: str) -> None:
        self.fails.append(msg)

    def warn(self, msg: str) -> None:
        self.warns.append(msg)

    def gate(self, msg: str) -> None:
        if self.strict:
            self.fails.append(msg)
        else:
            self.warns.append(msg)

    def ok(self, msg: str) -> None:
        self.passes.append(msg)


def review_emphasis(root: Node, result: Result) -> None:
    seen = {}
    unmarked = []
    for index, story in enumerate(root.find_all("div", "story"), 1):
        has_body = has_emphasis = False
        for row, p in enumerate(story.children, 1):
            if p.tag != "p":
                continue
            body, runs = body_emphasis(p)
            has_body |= bool(body)
            if not runs:
                continue
            result.bold_points += 1
            has_emphasis = True
            location = f"正文块 {index} 第 {row} 段"
            total = len(re.sub(r"\s", "", body))
            marked = len(re.sub(r"\s", "", "".join(runs)))
            # Local visual cues only. These ratios are not writing targets.
            if marked == total:
                result.warn(f"{location}整段粗体，检查能否将背景和解释恢复常规，保留完整贡献")
            elif marked >= total * 0.65:
                result.warn(f"{location}局部过密，检查能否缩短强调范围，保留结果及必要口径")
            for run in runs:
                key = re.sub(r"\s", "", run).strip("，。；、")
                if re.fullmatch(r"[+\-\d.,%％万亿倍]+", key):
                    result.warn(f"{location}可能仅突出数字，请连同指标对象和变化一起复核")
                if len(key) >= 4:
                    if key in seen:
                        result.warn(f"{location}与{seen[key]}强调重复，检查是否仅保留证据更强处")
                    else:
                        seen[key] = location
        if has_body and not has_emphasis:
            unmarked.append(str(index))
    if unmarked:
        result.warn(f"正文块 {'、'.join(unmarked)} 无正文强调，请检查是否漏突出关键贡献，次要内容可保持常规")
    result.ok(f"含加粗的要点 {result.bold_points} 条（仅统计，不评分）")


def detect_template(dom: DOMBuilder, pages: List[Node]) -> str:
    if pages and pages[0].attrs.get("data-template"):
        return pages[0].attrs["data-template"].strip()
    for c in dom.comments:
        m = re.match(r"template\s*:\s*([a-z0-9_-]+)", c, re.I)
        if m:
            return m.group(1).lower()
    return "classic-single"


def check_contacts(page: Node, css: str, html: str, result: Result) -> None:
    contacts = page.find_all(cls="contact")
    if len(contacts) != 1:
        result.gate("报头应有一个联系方式区 .contact")
        return
    contact = contacts[0]
    if not contact.children or any(isinstance(x, str) and x.strip() for x in contact.contents):
        result.gate("报头字段应分组到 .contact-row")
    for row in contact.children:
        parts = row.children
        if ("contact-row" not in row.classes or len(parts) % 2 != 1
                or any(isinstance(x, str) and x for x in row.contents)
                or (result.template_id == "business-blue" and len(parts) != 1)):
            result.gate("报头行结构错误，商务蓝每行一项，其他行不得有悬空分隔符")
            continue
        for i, part in enumerate(parts):
            value = part.full_text()
            if i % 2:
                if ("sep" not in part.classes or value != " ｜ " or part.children
                        or "hidden" in part.attrs or "new-line" in part.classes):
                    result.gate("报头同行字段之间必须为全角竖线，两侧各一个普通空格")
            elif ("field" not in part.classes or part.attrs.get("contenteditable") != "true"
                  or not value.strip() or re.search(r"[｜|\r\n\u200b]|\s·\s", value)
                  or any(n.tag in {"br", "wbr", "div", "p"} for n in part.find_all())):
                result.gate("报头每项须独立可编辑，内部不得插入断行或分隔符")
    if (not re.search(r"\.contact-row\s+\.field[^{}]*\{[^}]*white-space\s*:\s*(?:pre|nowrap)\s*[;}]", css)
            or "function layoutContacts(" not in html or "'.contact-row'" not in html
            or "addEventListener('beforeprint',layoutContacts)" not in html):
        result.gate("报头缺少整项防拆行样式或打印重排逻辑")


def check(path: Path, strict: bool = False) -> Result:
    r = Result(strict)
    text = path.read_text(encoding="utf-8")

    dom = DOMBuilder()
    dom.feed(text)
    dom.close()

    plain = dom.root.full_text()

    # 1. 只有一个 main.page 与模板识别
    pages = [n for n in dom.all_nodes if n.tag == "main" and "page" in n.classes]
    if len(pages) == 1:
        r.ok("只有一个 main.page")
    elif not pages:
        r.fail('找不到 <main class="page">；这不是模板生成的文件')
    else:
        r.fail(f"发现 {len(pages)} 个 main.page；只应保留一个")

    template_id = detect_template(dom, pages)
    r.template_id = template_id
    if template_id in KNOWN_TEMPLATES:
        r.ok(f"模板标识：{template_id}")
    else:
        r.warn(f"未识别的模板标识：{template_id}；按默认规则检查")

    # 1b. 乱码替换字符检测
    if "\ufffd" in plain:
        r.fail("正文检测到编码乱码字符（U+FFFD）；请检查文件编码并修复")

    # 2. 工具栏控件
    ids_present = {n.attrs["id"] for n in dom.all_nodes if "id" in n.attrs}
    missing = [i for i in REQUIRED_IDS if i not in ids_present]
    if missing:
        r.fail("缺少工具栏控件：" + "、".join(missing))
    else:
        r.ok("工具栏控件齐全")

    color_buttons = {
        n.attrs.get("data-color")
        for n in dom.all_nodes
        if n.attrs.get("data-color") in ("ink", "blue")
    }
    if {"ink", "blue"}.issubset(color_buttons):
        r.ok("黑/蓝改色按钮存在")
    else:
        r.warn("没有同时找到黑/蓝改色按钮；模板可能被改动")

    # 3. A4 与打印隐藏工具栏
    all_css = "\n".join(dom.styles)
    clean_css = re.sub(r"/\*.*?\*/", "", all_css, flags=re.S)
    if pages:
        check_contacts(pages[0], clean_css, text, r)
    if re.search(r"@page\s*\{[^}]*size\s*:\s*A4", clean_css, re.I | re.S):
        r.ok("存在 @page A4")
    else:
        r.fail("找不到 @page { size: A4 }；打印尺寸会不对")

    print_css = "\n".join(extract_media_blocks(all_css, "print"))
    if re.search(r"\.bar\s*\{[^}]*display\s*:\s*none", print_css, re.I | re.S):
        r.ok("打印时隐藏工具栏")
    else:
        r.fail("打印 CSS 没有隐藏 .bar；PDF 会带工具栏")

    # 4. 可编辑块
    editable = sum(1 for n in dom.all_nodes if n.attrs.get("contenteditable") == "true")
    edit_class = sum(1 for n in dom.all_nodes if "edit" in n.classes)
    if editable >= 5 and edit_class >= 5:
        r.ok(f"可编辑块 {editable} 个")
    else:
        r.fail(f"可编辑块过少（contenteditable={editable}, .edit={edit_class}）；模板可能被改坏")

    # 5. 外部依赖
    ext_scripts = [n for n in dom.all_nodes if n.tag == "script" and "src" in n.attrs]
    ext_links = [
        n
        for n in dom.all_nodes
        if n.tag == "link" and "stylesheet" in (n.attrs.get("rel") or "").lower()
    ]
    if ext_scripts or ext_links:
        r.fail("存在外部 <script src> 或外部样式表；交付物应为自包含单文件")
    else:
        r.ok("没有外部脚本或样式依赖")

    # 6. 内联字号/字体/颜色/加粗等样式
    inline_bad = [
        n
        for n in dom.all_nodes
        if "style" in n.attrs and FORBIDDEN_INLINE_CSS.search(n.attrs["style"])
    ]
    if inline_bad:
        r.warn(f"发现 {len(inline_bad)} 处内联字号/字体/间距/颜色样式；设计规范要求用模板类或工具栏")
    else:
        r.ok("没有禁用内联样式")

    # 7. 旧式列表
    if any(n.tag in ("ul", "li") for n in dom.all_nodes):
        r.warn("发现 <ul>/<li>；模板用 .story p 做条目，换标签可能破坏横杠/缩进")
    else:
        r.ok("条目使用模板的 .story p 结构")

    # 8. 板块提取（支持 section 多类名与双栏布局）
    root_scope = pages[0] if pages else dom.root
    sec_nodes = root_scope.find_all("section", "sec")
    section_blocks: List[Tuple[str, Node]] = []
    for sec in sec_nodes:
        h2 = sec.find_first("h2", "sec-h")
        if h2 is not None:
            section_blocks.append((h2.full_text().strip(), sec))
    section_names = [name for name, _ in section_blocks]

    if "个人总结" in section_names:
        r.ok("包含个人总结")
    else:
        r.warn("缺少“个人总结”；本版要求任何情况都写（2–3 行）")

    if "工作经历" in section_names:
        r.ok("包含工作经历")
    elif any(s in section_names for s in ("实习经历", "个人项目", "关键项目", "项目经历", "校园经历", "志愿经历")):
        r.warn("没有“工作经历”板块；学生/应届结构可以，确认用户确实没有正式工作")
    else:
        r.fail("缺少“工作经历/实习经历/个人项目/关键项目/项目经历/校园经历”板块")

    if any(s in section_names for s in ("关键项目", "项目经历")) and "工作经历" in section_names:
        r.ok("已拆分为“工作经历 + 关键项目/项目经历”双模块（注意核对两处无重复）")

    if section_names:
        r.ok("板块：" + " / ".join(section_names))

    # 8-0. 空板块（孤标题）检测
    empty_sections: List[str] = []
    for name, sec in section_blocks:
        body_text = sec.full_text().replace(name, "", 1).strip()
        if not body_text:
            empty_sections.append(name)
    if empty_sections:
        r.fail("发现无正文的空板块/孤标题：" + "、".join(empty_sections) + "；不需要的板块请整体删除")

    # 8a. 实习、个人项目必须单列
    intern_heads: List[str] = []
    personal_heads: List[str] = []
    for name, sec in section_blocks:
        if name != "工作经历":
            continue
        for entry in sec.find_all("article"):
            head = entry.find_first("div", "head")
            if head is None:
                continue
            head_text = head.full_text().strip()
            role_node = head.find_first("span", "role")
            role_text = role_node.full_text().strip() if role_node else head_text
            if INTERN_ROLE_RE.search(role_text):
                intern_heads.append(head_text)
            if PERSONAL_PROJECT_RE.search(head_text):
                personal_heads.append(head_text)

    if intern_heads:
        r.fail(
            "工作经历里出现实习职位（"
            + "、".join(intern_heads[:3])
            + "）；实习必须单列“实习经历”板块，不能并进工作经历"
        )
    elif "实习经历" in section_names:
        r.ok("包含“实习经历”单列板块")

    if personal_heads:
        r.fail(
            "工作经历里出现个人项目（"
            + "、".join(personal_heads[:3])
            + "）；个人项目必须单列“个人项目”板块，不能写进工作经历"
        )
    elif "个人项目" in section_names:
        r.ok("包含“个人项目”单列板块")

    # 顺序检查：在双栏模式下只检查主栏内的板块顺序
    if template_id == "business-blue":
        order_secs = [ch for ch in root_scope.children if ch.tag == "section" and "sec" in ch.classes]
    else:
        order_secs = root_scope.find_all("section", "sec")
    order_names = [
        s.find_first("h2", "sec-h").full_text().strip()
        for s in order_secs
        if s.find_first("h2", "sec-h") is not None
    ]
    if "工作经历" in order_names and "实习经历" in order_names:
        if order_names.index("实习经历") < order_names.index("工作经历"):
            r.warn("“实习经历”排在工作经历之前；应放在工作经历之后、教育经历之前")
    if "工作经历" in order_names and "个人项目" in order_names:
        if order_names.index("个人项目") < order_names.index("工作经历"):
            r.warn("“个人项目”排在工作经历之前；应放在工作经历之后")

    # 8b. No scoring or gating. Keep extracted text out of reports.
    review_emphasis(root_scope, r)

    # 8c. 空的业务背景/技术栈行
    empty_ctx = [
        p
        for p in root_scope.find_all("p", "ctx")
        if not p.full_text().strip()
    ]
    if empty_ctx:
        r.warn(
            f"发现 {len(empty_ctx)} 处空的 .ctx 行；没有内容就删掉整个 <p>，不要留 <br> 占位"
        )
    else:
        r.ok("没有空的 .ctx 行")

    # 9. 每段条目数量 & 9b. 早期公司不超过 3 条
    for entry in root_scope.find_all("article"):
        org = entry.find_first("span", "org")
        label = org.full_text().strip() if org else "未命名条目"
        bullets = 0
        for story in entry.find_all("div", "story"):
            bullets += sum(1 for p in story.children if p.tag == "p" and "plain" not in p.classes)
        if bullets > 7:
            r.warn(f"“{label}”有 {bullets} 条要点，可能一段经历写得太满；考虑合并/删减")

    work_entries: List[Tuple[int, str, int]] = []
    bad_dates: List[str] = []
    for name, sec in section_blocks:
        if name != "工作经历":
            continue
        for entry in sec.find_all("article"):
            when_node = entry.find_first("span", "when")
            org_node = entry.find_first("span", "org")
            if when_node is None:
                continue
            when = when_node.full_text().strip()
            label = org_node.full_text().strip() if org_node else "未命名"

            std_dates = re.findall(r"(\d{4})\.(\d{2})", when)
            flex_dates = re.findall(r"(\d{4})[./-](\d{1,2})", when)
            if "至今" in when:
                end_key = 999912
                if flex_dates and not std_dates:
                    bad_dates.append(f"{label}({when})")
            elif std_dates:
                y, mth = std_dates[-1]
                end_key = int(y) * 100 + int(mth)
            elif flex_dates:
                y, mth = flex_dates[-1]
                end_key = int(y) * 100 + int(mth)
                bad_dates.append(f"{label}({when})")
            else:
                bad_dates.append(f"{label}({when})")
                continue

            bullets = 0
            for story in entry.find_all("div", "story"):
                bullets += sum(1 for p in story.children if p.tag == "p" and "plain" not in p.classes)
            work_entries.append((end_key, label, bullets))

    if bad_dates:
        r.warn("日期格式建议使用 YYYY.MM（如 2024.09 – 至今）：" + "、".join(bad_dates[:3]))

    work_entries.sort(reverse=True)
    for _, label, bullets in work_entries[2:]:
        if bullets > 3:
            r.gate(f"“{label}”是早期经历，有 {bullets} 条要点；早期公司一家不超过 3 条，只留核心")

    # 9c. 窄栏模板容量风险提示（不硬卡合法自然续页）
    if template_id in NARROW_TEMPLATES:
        for name, sec in section_blocks:
            if name == "个人总结":
                summary_text = re.sub(r"\s+", "", sec.full_text().replace("个人总结", "", 1))
                if len(summary_text) > NARROW_SUMMARY_CHAR_LIMIT:
                    r.warn(
                        f"双栏主栏较窄，“个人总结”约 {len(summary_text)} 字（建议控制在 2–3 行 / ≤{NARROW_SUMMARY_CHAR_LIMIT} 字），避免拉长首屏"
                    )
            if name == "工作经历":
                for entry in sec.find_all("article"):
                    role_node = entry.find_first("span", "role")
                    if role_node is not None:
                        role_text = role_node.full_text().strip()
                        if len(role_text) > NARROW_ROLE_CHAR_LIMIT:
                            r.warn(
                                f"双栏主栏较窄，职位标题偏长（{len(role_text)} 字），打印前请核对是否出现单字悬行断字"
                            )
                            break

    # 9d. 大段 .keep 整块避分页推页风险提示
    large_keep_count = 0
    for entry in root_scope.find_all("article"):
        if "keep" not in entry.classes:
            continue
        entry_text = re.sub(r"\s+", "", entry.full_text())
        bullets = 0
        for story in entry.find_all("div", "story"):
            bullets += sum(1 for p in story.children if p.tag == "p" and "plain" not in p.classes)
        if len(entry_text) > LARGE_KEEP_CHAR_LIMIT or bullets > LARGE_KEEP_BULLET_LIMIT:
            large_keep_count += 1
    if large_keep_count:
        r.warn(
            f"发现 {large_keep_count} 个较长条目使用 .keep 整块避分页；跨页时可能整块推至下一页形成大块留白或末页孤尾，请在 A4 打印预览中复核"
        )

    # 10. 模板示例残留
    leftovers = [p for p in PLACEHOLDERS if p in text or p in plain]
    samples = [p for p in TEMPLATE_SAMPLES if p in text or p in plain]
    if leftovers:
        r.gate("发现模板示例身份：" + "、".join(leftovers) + "；交付前必须全部替换")
    if samples:
        r.gate("发现模板示例要点：" + "、".join(samples) + "；确认是否残留")
    if not leftovers and not samples:
        r.ok("没有模板示例残留")

    # 11. 照片
    photo = root_scope.find_first("img", "photo")
    if photo is not None:
        val = photo.attrs.get("src", "")
        if not val:
            r.ok("照片没有 src，页面会隐藏头像")
        elif val.startswith("data:"):
            r.ok("照片为内嵌图片")
        elif val.startswith(("/", "file:", "~")) or re.match(r"^[A-Za-z]:[\\/]", val):
            r.fail("照片使用了绝对路径/file URL；HTML 移动或发给别人会缺图，请用 assets/photo.jpg 或 base64")
        elif val.startswith("assets/"):
            photo_path = path.parent / val
            if photo_path.exists():
                r.ok("照片文件存在")
            else:
                r.ok(f"没有照片文件（{val}），页面会自动隐藏头像")
        else:
            r.warn("照片使用自定义相对路径，请人工确认可访问")
    else:
        r.ok("没有照片，成品为无头像简历")

    # 12. 标题
    title_node = dom.root.find_first("title")
    if title_node is not None and "简历模板" in title_node.full_text():
        r.gate("页面标题仍是“简历模板”；改成用户姓名/公司")
    else:
        r.ok("页面标题已替换")

    return r


def main() -> int:
    raw_args = sys.argv[1:]
    strict = "--strict" in raw_args
    as_json = "--json" in raw_args
    args = [a for a in raw_args if a not in ("--strict", "--json")]
    if len(args) != 1:
        print(__doc__.strip())
        return 2
    path = Path(args[0])
    if not path.exists():
        print(f"找不到文件：{path}")
        return 2

    r = check(path, strict=strict)
    exit_code = 1 if r.fails else 0

    if as_json:
        summary = {
            "tool": "check_resume.py",
            "version": VERSION,
            "timestamp": datetime.now(timezone.utc).isoformat(timespec="seconds"),
            "file": path.name,
            "template": r.template_id,
            "strict": strict,
            "exit_code": exit_code,
            "verification": {
                "structure_passed": exit_code == 0,
                "print_verified": False,
                "semantic_verified": False,
            },
            "counts": {
                "bold_points": r.bold_points,
                "passes": len(r.passes),
                "warns": len(r.warns),
                "fails": len(r.fails),
            },
            "warns": r.warns,
            "fails": r.fails,
        }
        print(json.dumps(summary, ensure_ascii=False, indent=2))
        return exit_code

    print(f"简历结构检查：{path}\n")
    for msg in r.passes:
        print(f"  ✓ {msg}")
    for msg in r.warns:
        print(f"  ! {msg}")
    for msg in r.fails:
        print(f"  ✗ {msg}")

    print()
    if r.fails:
        print(f"有 {len(r.fails)} 个必须修复的问题。")
        return 1
    if r.warns:
        print(f"通过（结构校验）；{len(r.warns)} 个提醒需要人工确认。交付前建议加 --strict 复查。")
    else:
        print("通过（结构校验）；没有需要人工确认的提醒。")
    print("注：本脚本仅验证 HTML 结构与门禁；A4 打印分页/孤尾及指标语义口径需另行核验。")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
