#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""简历 HTML 结构检查。

用法：
    python3 scripts/check_resume.py 简历/张三-示例科技.html
    python3 scripts/check_resume.py --strict 简历/张三-示例科技.html

检查模板结构、工具栏、打印 CSS、可编辑块、残留示例内容、默认板块、实习/个人项目单列、照片、加粗预算和早期公司条目数。
这不是浏览器，不能替代打印预览；它只拦结构性错误。

--strict 用于交付前：模板示例残留、未替换标题会直接失败；
普通模式只提示，方便边写边查。

退出码：0 = 通过（可有警告）；1 = 有必须修复的问题；2 = 用法/文件错误。
"""

import html as html_lib
import re
import sys
from pathlib import Path

BOLD_LIMIT = 8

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
    "btnZoom",
    "status",
    "btnDiscard",
]

# 必须替换的虚构身份
PLACEHOLDERS = [
    "林知远",
    "示例科技",
    "示例网络",
    "示例大学",
    "13800000000",
    "lin.zhiyuan@example.com",
]

# 模板示例里比较具体的句子/数字；换掉姓名但忘了换示例要点时，用这些提示
TEMPLATE_SAMPLES = [
    "智能补货助手",
    "缺货率由 12% 降至 6%",
    "库存周转由 1.8 次提升至 2.4 次",
    "月活用户提升 40%",
    "服务 800+ 家门店",
    "8 万+ 新用户",
    "籍贯杭州",
    "example.com",
]


class Result:
    def __init__(self, strict: bool) -> None:
        self.strict = strict
        self.fails = []
        self.warns = []
        self.passes = []

    def fail(self, msg: str) -> None:
        self.fails.append(msg)

    def warn(self, msg: str) -> None:
        self.warns.append(msg)

    def gate(self, msg: str) -> None:
        """交付门禁：严格模式失败，普通模式提醒。"""
        if self.strict:
            self.fails.append(msg)
        else:
            self.warns.append(msg)

    def ok(self, msg: str) -> None:
        self.passes.append(msg)


def scan_ranges(markup):
    """只列候选。语义、是否保留和统计口径由作者复核。"""
    num = r"\d+(?:,\d{3})*(?:\.\d+)?"
    unit = r"(?:万亿|万元|万人|小时|分钟|个月|工作日|ms|[%％万亿千百元人天秒单家次个倍年月款项套件分kw])?"
    rx = re.compile(fr"{num}\s*{unit}\s*(?:[-—–~～−－﹣]|至|到)\s*{num}\s*{unit}", re.I)
    date = r"(?:19|20)\d{2}(?:年(?:\d{1,2}月)?|[./-]\d{1,2}(?:[./-]\d{1,2})?)?"
    dates = re.compile(fr"(?<![\d.,]){date}\s*[-—–~～至到]\s*(?:{date}|至今|现在)(?![\d万亿人次元单%％])|(?<!\d)(?:19|20)\d{{2}}-\d{{1,2}}(?:-\d{{1,2}})?(?!\d)")
    for body in re.findall(r"<main\b[^>]*>(.*?)</main>", markup, re.S|re.I):
        body = re.sub(r"</(?:p|div|h[1-6]|article|section)>|<br\s*/?>", "\n", body, flags=re.I)
        for line in html_lib.unescape(re.sub(r"<[^>]+>", "", body)).splitlines():
            clean = dates.sub(lambda m: " " * len(m[0]), line)
            for m in rx.finditer(clean):
                yield m[0].strip(), line[max(0,m.start()-24):m.end()+24].strip()


def check(path: Path, strict: bool = False) -> Result:
    r = Result(strict)
    text = path.read_text(encoding="utf-8")
    # 去掉标签后的纯文本，用于匹配被 <span> 拆开的示例要点
    plain = html_lib.unescape(re.sub(r"<[^>]+>", "", text))

    # 只检查简历中可见的报头与标题，排除脚本、日期和业绩数字。
    for contact in re.findall(r'<div\b[^>]*class="[^"]*\bcontact\b[^"]*"[^>]*>(.*?)</div>', text, re.S):
        fields = html_lib.unescape(re.sub(r"<[^>]+>", " ", contact)).strip()
        # 仅比较已填写的字段，不要求提供现居地。
        order = []
        for rank, names in enumerate(("电话|手机|联系方式|Tel|Phone", "邮箱|邮件|E-?mail",
                                      "个人网站|网站|主页|网址|作品集|博客|GitHub|LinkedIn|Portfolio|Website",
                                      "年龄|籍贯", "现居地?|所在地|居住地")):
            order.extend((m.start(), rank) for m in re.finditer(
                r"(?:" + names + r")\s*[:：]", fields, re.I))
        ranks = [rank for _, rank in sorted(order)]
        if ranks != sorted(ranks):
            r.gate("报头顺序应为电话、邮箱、网站或作品集、其他信息，现居地可省略或放最后")
        labels = (
            (r"(?<!\d)1[3-9](?:[ -]?\d){9}(?!\d)", r"电话|手机|联系方式|Tel|Phone", "电话"),
            (r"[\w.+-]+@[\w.-]+", r"邮箱|邮件|E-?mail", "邮箱"),
            (r"(?<![@\w.-])(?:https?://)?(?:[\w-]+\.)+[a-z]{2,}", r"网站|主页|网址|作品集|博客|GitHub|LinkedIn|Portfolio|Website", "网站或作品集"),
        )
        for value, label, name in labels:
            # 邮箱的用户名也可能形如 first.last，不能把它当成域名。
            subject = fields if name == "邮箱" else re.sub(r"[\w.+-]+@[\w.-]+", " ", fields)
            for match in re.finditer(value, subject, re.I):
                if not re.search(r"(?:" + label + r")\s*[:：]?\s*(?:\+86\s*)?$", subject[:match.start()], re.I):
                    r.gate("联系方式缺少标签：" + name)
                    break
        if re.match(r"^[\u4e00-\u9fff]{2,8}\s+(?:[·|｜]\s*)?(?:1\d{10}|电话|手机|邮箱)", fields):
            r.gate("请为报头中的城市标注现居或所在地")
    for heading in re.findall(r'<(?:h2|span|div)\b[^>]*class="(?:sec-h|org|target)\b[^"]*"[^>]*>(.*?)</(?:h2|span|div)>', text, re.S):
        if re.match(r"^0[1-9](?:\s+|[.、|｜·])", re.sub(r"<[^>]+>", "", heading).strip()):
            r.gate("请移除标题开头的装饰性编号")

    # 1. 只有一个 .page
    pages = re.findall(r"<main\b[^>]*class=\"[^\"]*\bpage\b", text)
    if len(pages) == 1:
        r.ok("只有一个 main.page")
    elif not pages:
        r.fail("找不到 <main class=\"page\">；这不是模板生成的文件")
    else:
        r.fail(f"发现 {len(pages)} 个 main.page；只应保留一个")

    # 2. 工具栏按钮
    missing = [i for i in REQUIRED_IDS if f'id="{i}"' not in text]
    if missing:
        r.fail("缺少工具栏控件：" + "、".join(missing))
    else:
        r.ok("工具栏控件齐全")

    color_buttons = re.findall(r'data-color="(ink|blue)"', text)
    if {"ink", "blue"}.issubset(set(color_buttons)):
        r.ok("黑/蓝改色按钮存在")
    else:
        r.warn("没有同时找到黑/蓝改色按钮；模板可能被改动")

    # 3. A4 与打印隐藏工具栏
    page_rule = re.search(r"@page\s*\{[^}]*size\s*:\s*A4", text, re.I | re.S)
    if page_rule:
        r.ok("存在 @page A4")
    else:
        r.fail("找不到 @page { size: A4 }；打印尺寸会不对")

    print_blocks = re.findall(r"@media\s+print\s*\{(.*?)\n\}", text, re.S)
    if not print_blocks:
        print_blocks = re.findall(r"@media\s+print\s*\{(.*)", text, re.S)
    print_css = "\n".join(print_blocks)
    if re.search(r"\.bar\s*\{[^}]*display\s*:\s*none", print_css):
        r.ok("打印时隐藏工具栏")
    else:
        r.fail("打印 CSS 没有隐藏 .bar；PDF 会带工具栏")

    # 4. 可编辑块
    editable = len(re.findall(r'contenteditable="true"', text))
    edit_class = len(re.findall(r"class=\"[^\"]*\bedit\b", text))
    if editable >= 5 and edit_class >= 5:
        r.ok(f"可编辑块 {editable} 个")
    else:
        r.fail(f"可编辑块过少（contenteditable={editable}, .edit={edit_class}）；模板可能被改坏")

    # 5. 外部依赖
    if re.search(r"<script\b[^>]*\bsrc\s*=", text):
        r.fail("存在外部 <script src>；模板应为内联脚本，交付物不应依赖外部脚本")
    else:
        r.ok("没有外部脚本依赖")

    # 6. 内联字号/字体（会破坏设计规范）
    inline_bad = re.findall(
        r"style=\"[^\"]*(?:font-size|font-family|line-height|letter-spacing|margin|padding)[^\"]*\"",
        text,
        re.I,
    )
    if inline_bad:
        r.warn(f"发现 {len(inline_bad)} 处内联字号/字体/间距样式；设计规范要求用模板样式")
    else:
        r.ok("没有内联字号/字体/间距")

    # 7. 旧式列表
    if re.search(r"<ul\b|<li\b", text):
        r.warn("发现 <ul>/<li>；模板用 .story p 做条目，换标签可能破坏横杠/缩进")
    else:
        r.ok("条目使用模板的 .story p 结构")

    # 8. 板块
    sections = re.findall(
        r'<h2\b[^>]*class="[^"]*sec-h[^"]*"[^>]*>(.*?)</h2>', text, re.S
    )
    sections = [re.sub(r"<[^>]+>", "", s).strip() for s in sections]
    if "个人总结" in sections:
        r.ok("包含个人总结")
    else:
        r.warn("缺少“个人总结”；本版要求任何情况都写（2–3 行）")
    if "工作经历" in sections:
        r.ok("包含工作经历")
    elif any(s in sections for s in ("实习经历", "个人项目", "项目经历", "校园经历", "志愿经历")):
        r.warn("没有“工作经历”板块；学生/应届结构可以，确认用户确实没有正式工作")
    else:
        r.fail("缺少“工作经历/实习经历/个人项目/项目经历/校园经历”板块")

    # 项目板块：只有同时存在工作经历时，才提醒确认是否真的要拆；学生简历以项目为主是正常的
    if "项目经历" in sections and "工作经历" in sections:
        r.warn("同时有“工作经历”和“项目经历”；默认工作里的项目写在对应工作里，确认用户要求拆分后再保留")
    if sections:
        r.ok("板块：" + " / ".join(sections))

    # 8a. 实习、个人项目必须单列：工作经历里出现对应标记，说明被并进了正式工作
    section_blocks = []
    for m in re.finditer(r'<section class="sec"[^>]*>(.*?)</section>', text, re.S):
        h2m = re.search(
            r'<h2\b[^>]*class="[^"]*sec-h[^"]*"[^>]*>(.*?)</h2>', m.group(1), re.S
        )
        if h2m:
            section_blocks.append(
                (re.sub(r"<[^>]+>", "", h2m.group(1)).strip(), m.group(1))
            )
    section_names = [name for name, _ in section_blocks]
    work_heads = []
    for name, block in section_blocks:
        if name != "工作经历":
            continue
        for hm in re.finditer(r'<div class="head">(.*?)</div>', block, re.S):
            work_heads.append(re.sub(r"<[^>]+>", "", hm.group(1)).strip())
    intern_heads = [h for h in work_heads if "实习" in h]
    personal_heads = [h for h in work_heads if "个人项目" in h]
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
    if "工作经历" in section_names and "实习经历" in section_names:
        if section_names.index("实习经历") < section_names.index("工作经历"):
            r.warn("“实习经历”排在工作经历之前；默认应放在工作经历之后、教育经历之前")
    if "工作经历" in section_names and "个人项目" in section_names:
        if section_names.index("个人项目") < section_names.index("工作经历"):
            r.warn("“个人项目”排在工作经历之前；默认应放在工作经历之后")

    # 8b. 加粗预算：只统计正文/总结里“含加粗的要点”，结构标签和小节标题不算
    bold_sections = {"个人总结", "工作经历", "项目经历", "实习经历", "个人项目"}
    bold_points = []
    for sec_block in re.findall(r'<section class="sec"[^>]*>(.*?)</section>', text, re.S):
        h2m = re.search(r'<h2\b[^>]*class="[^"]*sec-h[^"]*"[^>]*>(.*?)</h2>', sec_block, re.S)
        if not h2m:
            continue
        h2 = re.sub(r"<[^>]+>", "", h2m.group(1)).strip()
        if h2 not in bold_sections:
            continue
        for pm in re.finditer(r'<p\b([^>]*)>(.*?)</p>', sec_block, re.S):
            attrs, inner = pm.groups()
            if re.search(r'class="[^"]*\bplain\b', attrs):
                continue  # 分组标签不计
            if re.search(r'<b\b|font-weight\s*:\s*(?:bold|[6-9]00)', inner, re.I):
                bold_points.append(re.sub(r"<[^>]+>", "", inner).strip()[:40])
    if len(bold_points) > BOLD_LIMIT:
        r.gate(f"含加粗的要点 {len(bold_points)} 条，超过 {BOLD_LIMIT} 条上限；只保留最重要的业务成果/JD 强相关内容")
    else:
        r.ok(f"含加粗的要点 {len(bold_points)} 条（上限 {BOLD_LIMIT}）")

    # 8c. 空的业务背景行：不打印内容，但会多一道空行
    empty_ctx = re.findall(
        r'<p\b[^>]*class="[^"]*\bctx\b[^"]*"[^>]*>\s*(?:<br\s*/?>)?\s*</p>', text
    )
    if empty_ctx:
        r.warn(
            f"发现 {len(empty_ctx)} 处空的业务背景行（.ctx）；"
            "没有内容就删掉整个 <p>，不要留 <br> 占位"
        )
    else:
        r.ok("没有空的业务背景行")

    # 9. 每段条目数量（粗查）
    for m in re.finditer(r"<article\b[^>]*>(.*?)</article>", text, re.S):
        block = m.group(1)
        org = re.search(r'class="[^"]*\borg\b[^"]*"[^>]*>(.*?)</span>', block, re.S)
        label = re.sub(r"<[^>]+>", "", org.group(1)).strip() if org else "未命名条目"
        paras = len(re.findall(r"<p\b", block))
        plain_paras = len(re.findall(r'<p\b[^>]*class="[^"]*\bplain\b', block))
        ctx_paras = len(re.findall(r'<p\b[^>]*class="[^"]*\bctx\b', block))
        bullets = paras - plain_paras - ctx_paras
        if bullets > 7:
            r.warn(f"“{label}”有 {bullets} 条要点，可能一段经历写得太满；考虑合并/删减")

    # 9b. 早期公司一家不超过 3 条：按结束时间取最近两段，其余视为早期
    work_entries = []
    for sec_block in re.findall(r'<section class="sec"[^>]*>(.*?)</section>', text, re.S):
        h2m = re.search(r'<h2\b[^>]*class="[^"]*sec-h[^"]*"[^>]*>(.*?)</h2>', sec_block, re.S)
        if not h2m or re.sub(r"<[^>]+>", "", h2m.group(1)).strip() != "工作经历":
            continue
        for am in re.finditer(r'<article\b[^>]*>(.*?)</article>', sec_block, re.S):
            block = am.group(1)
            when_m = re.search(r'<span\b[^>]*class="[^"]*\bwhen\b[^"]*"[^>]*>(.*?)</span>', block, re.S)
            org_m = re.search(r'<span\b[^>]*class="[^"]*\borg\b[^"]*"[^>]*>(.*?)</span>', block, re.S)
            if not when_m:
                continue
            when = re.sub(r"<[^>]+>", "", when_m.group(1)).strip()
            label = re.sub(r"<[^>]+>", "", org_m.group(1)).strip() if org_m else "未命名"
            dates = re.findall(r"(\d{4})\.(\d{2})", when)
            if "至今" in when:
                end_key = 999912
            elif dates:
                y, mth = dates[-1]
                end_key = int(y) * 100 + int(mth)
            else:
                continue
            paras = len(re.findall(r"<p\b", block))
            plain_paras = len(re.findall(r'<p\b[^>]*class="[^"]*\bplain\b', block))
            ctx_paras = len(re.findall(r'<p\b[^>]*class="[^"]*\bctx\b', block))
            work_entries.append((end_key, label, paras - plain_paras - ctx_paras))
    work_entries.sort(reverse=True)
    for end_key, label, bullets in work_entries[2:]:
        if bullets > 3:
            r.gate(f"“{label}”是早期经历，有 {bullets} 条要点；早期公司一家不超过 3 条，只留核心")

    # 10. 模板示例残留
    leftovers = [p for p in PLACEHOLDERS if p in text or p in plain]
    samples = [p for p in TEMPLATE_SAMPLES if p in text or p in plain]
    if leftovers:
        r.gate("发现模板示例身份：" + "、".join(leftovers) + "；交付前必须全部替换")
    if samples:
        r.gate("发现模板示例要点：" + "、".join(samples) + "；确认是否残留")
    if not leftovers and not samples:
        r.ok("没有模板示例残留")

    for value, context in scan_ranges(text):
        r.warn(f"区间待复核 [{value}] {context}（判断变化、必要范围或确认均值/中位数）")

    # 11. 照片
    photo = re.search(r'<img\b[^>]*class="[^"]*\bphoto\b[^"]*"[^>]*>', text)
    if photo:
        src = re.search(r'src="([^"]+)"', photo.group(0))
        if src:
            val = src.group(1)
            if val.startswith("data:"):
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
            r.ok("照片没有 src，页面会隐藏头像")
    else:
        r.ok("没有照片，成品为无头像简历")

    # 12. 标题
    title = re.search(r"<title>(.*?)</title>", text, re.S)
    if title and "简历模板" in title.group(1):
        r.gate("页面标题仍是“简历模板”；改成用户姓名/公司")
    else:
        r.ok("页面标题已替换")

    return r


def main() -> int:
    args = [a for a in sys.argv[1:] if a != "--strict"]
    strict = "--strict" in sys.argv[1:]
    if len(args) != 1:
        print(__doc__.strip())
        return 2
    path = Path(args[0])
    if not path.exists():
        print(f"找不到文件：{path}")
        return 2

    r = check(path, strict=strict)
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
        print(f"通过；{len(r.warns)} 个提醒需要人工确认。交付前建议加 --strict 复查。")
    else:
        print("通过；没有需要人工确认的提醒。")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
