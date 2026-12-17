#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""经历库纯净度与状态规范检查。

用法：
    python3 scripts/lint_bank.py 经历库.md

只做提示，不自动改写。命中项通常应该移到：
    字体/格式/风格/页数/呈现要求   -> 简历偏好.md
    JD/岗位要求/匹配矩阵/目标岗位  -> JD-<公司>-<岗位>.md
    对话草稿/问卷模板              -> 整理为正式底稿或标为「模型推导-可胜任」
    自我评价/个人总结/简历成句     -> 提取事实与拔高锚点后删掉成句（固定偏好表达可放 简历偏好.md）

合法状态：待补充 / 初步整理 / 已核实（含括号补注）/ 暂缓（必须带原因）

注意：
- “模型推导-可胜任”“可拔高切入点”“面试防线”属于合法的经历库素材与锚点，不在这里拦截。
- “简历写法”“简历写：”是来源标记，不算简历成句，不在这里拦截。
- “品牌视觉风格”“支持 A4 打印导出”“用户偏好推荐”等属于业务事实，不在这里误报。
"""

import re
import sys
from pathlib import Path
from typing import List, Tuple

RULES: List[Tuple[str, re.Pattern, str]] = [
    (
        "未整理对话草稿混入",
        re.compile(
            r"置信度\s*[：:]\s*(?:高|中|低)|推测草稿|待补草稿|"
            r"【(?:背景/目标|你的动作|关键判断/取舍|结果/指标|协作/边界)】"
        ),
        "对话阶段的草稿格式不要原样贴进经历库；请整理成清晰底稿并按需标注「模型推导-可胜任」",
    ),
    (
        "版式/呈现要求",
        re.compile(
            r"字体大小|字号|字重|行距|字距|段间距|行间距|页边距|版式|排版|配色|留白|"
            r"(?:控制|压成|放进|保持)一页|不超过两页|一页纸|页数上限|"
            r"(?:简历|整体|呈现|页面|输出)(?:风格|偏好|加粗|斜体|下划线|配色)|"
            r"用户(?:希望|要求|说|觉得|偏好|倾向).{0,18}(?:字体|字号|格式|版式|颜色|排版|页数|风格|简洁|精简|详细|突出|淡化|弱化|加粗|斜体|下划线|照片|薪资)|"
            r"不要(?:写进简历|放进简历)|不要(?:写|放|加|用).{0,12}(?:字体|字号|颜色|照片|总结|薪资|收入)|"
            r"不写进简历|不放进简历|(?:突出|淡化|弱化)(?:展示|呈现|表达)"
        ),
        "只把“呈现要求”移到 简历偏好.md；收入等事实留在经历库，不要整行删掉",
    ),
    (
        "JD/岗位分析",
        re.compile(
            r"(?<![A-Za-z])JD(?![A-Za-z])|岗位描述|职位描述|任职要求|岗位职责|"
            r"匹配矩阵|投递建议|招聘要求|岗位要求|目标岗位"
        ),
        "移到对应的 JD-<公司>-<岗位>.md；目标岗位选择可放 简历偏好.md",
    ),
    (
        "简历成句/总结",
        re.compile(r"自我评价|个人总结|简历版本|投递版本|简历腔"),
        "事实留在经历库；成句/总结从库里删掉（固定偏好表达记到 简历偏好.md）",
    ),
]

IGNORE_PREFIXES = (
    "- 记法：",
    "- 状态说明：",
    "- 来源：",
    "- 建立：",
    "- 最后更新：",
)

VALID_STATUS_RE = re.compile(
    r"^(?:待补充|初步整理(?:（[^）]+）)?|已核实(?:（[^）]+）)?|暂缓（[^）]+）)$"
)
LEGACY_STATUSES = {"未扫描", "已扫描", "已深挖", "暂缓"}


def lint_text(text: str) -> List[Tuple[int, str, str, str]]:
    lines = text.splitlines()
    hits: List[Tuple[int, str, str, str]] = []
    in_code_block = False
    in_list_table = False

    for i, line in enumerate(lines, 1):
        stripped = line.strip()
        if stripped.startswith("```"):
            in_code_block = not in_code_block
            continue
        if in_code_block or not stripped:
            continue

        if stripped.startswith("## "):
            in_list_table = stripped == "## 经历清单"

        if in_list_table and stripped.startswith("|") and not stripped.startswith("| ---") and "状态" not in stripped:
            cells = [c.strip() for c in stripped.strip("|").split("|")]
            if len(cells) >= 5:
                status = cells[4]
                if status in LEGACY_STATUSES or not VALID_STATUS_RE.match(status):
                    advice = (
                        "旧状态或无原因暂缓，请改用：待补充 / 初步整理 / 已核实 / 暂缓（原因）"
                        if status in LEGACY_STATUSES
                        else "状态值不规范，请使用：待补充 / 初步整理 / 已核实 / 暂缓（原因）"
                    )
                    hits.append((i, "经历状态不规范", stripped, advice))
                    continue

        if any(stripped.startswith(p) for p in IGNORE_PREFIXES):
            continue

        for name, pattern, advice in RULES:
            if pattern.search(stripped):
                hits.append((i, name, stripped, advice))
                break

    return hits


def main() -> int:
    if len(sys.argv) != 2:
        print(__doc__.strip())
        return 2

    path = Path(sys.argv[1])
    if not path.exists():
        print(f"找不到文件：{path}")
        return 2

    text = path.read_text(encoding="utf-8")
    hits = lint_text(text)

    print(f"经历库纯净度检查：{path}")
    print(f"共 {len(hits)} 处疑似混入。\n")
    for lineno, name, line, advice in hits:
        print(f"第 {lineno} 行 [{name}]")
        print(f"  {line[:160]}{'…' if len(line) > 160 else ''}")
        print(f"  → {advice}\n")

    if hits:
        print("提示：这些内容不一定都要删；先判断它是事实、偏好、JD 分析、未确认推测还是简历成句，")
        print("再移到对应文件。事实部分不要因为移走偏好而丢失。")
        print("“简历写法/简历写：”是来源标记，可以被保留。")
        return 1

    print("未发现明显的版式/偏好/JD/未确认推测/简历成句混入，状态写法规范。")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
