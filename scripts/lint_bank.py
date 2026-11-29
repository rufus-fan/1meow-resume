#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""经历库纯净度检查。

用法：
    python3 scripts/lint_bank.py 经历库.md

只做提示，不自动改写。命中项通常应该移到：
    字体/格式/风格/页数/呈现要求   -> 简历偏好.md
    JD/岗位要求/匹配矩阵/目标岗位  -> JD-<公司>-<岗位>.md
    自我评价/个人总结/简历版本     -> 基础简历.md 或删除

注意：
- “简历写法”“简历写：”是来源标记，不算简历成句，不在这里拦截。
- “技术路线：模仿原字体回填”“模板填数”是事实描述，不是版式要求。
- 命中不等于必须改；先判断它是事实、偏好、JD 分析还是简历成句。
"""

import re
import sys
from pathlib import Path

RULES = [
    (
        "版式/呈现要求",
        re.compile(
            r"字体大小|字号|字重|行距|字距|段间距|行间距|页边距|版式|排版|配色|"
            r"加粗|斜体|下划线|留白|一页纸|两页|A4|页数|"
            r"用户(?:希望|要求|说|觉得).{0,16}(?:字体|字号|格式|版式|颜色|排版|页|风格|简洁|精简|详细)|"
            r"不要(?:写|放|加|用).{0,12}(?:字体|字号|颜色|照片|总结|薪资|收入)|"
            r"不写进|不放进|风格|偏好|突出|淡化|弱化"
        ),
        "只把“呈现要求”移到 简历偏好.md；收入等事实留在经历库，不要整行删掉",
    ),
    (
        "JD/岗位分析",
        re.compile(
            r"(?<![A-Za-z])JD(?![A-Za-z])|岗位描述|职位描述|任职要求|岗位职责|"
            r"匹配矩阵|投递建议|招聘要求|岗位要求|目标岗位"
        ),
        "移到对应的 JD-<公司>-<岗位>.md；目标岗位也是呈现选择，可放偏好",
    ),
    (
        "简历成句/总结",
        re.compile(r"自我评价|个人总结|简历版本|投递版本|简历腔"),
        "事实留在经历库；成句/总结移到 基础简历.md 或删除",
    ),
]

# 这些行是文件头的记法/来源说明，不参与扫描
IGNORE_PREFIXES = (
    "- 记法：",
    "- 状态说明：",
    "- 来源：",
    "- 建立：",
    "- 最后更新：",
)


def main() -> int:
    if len(sys.argv) != 2:
        print(__doc__.strip())
        return 2

    path = Path(sys.argv[1])
    if not path.exists():
        print(f"找不到文件：{path}")
        return 2

    text = path.read_text(encoding="utf-8")
    lines = text.splitlines()
    hits = []
    for i, line in enumerate(lines, 1):
        stripped = line.strip()
        if not stripped:
            continue
        if any(stripped.startswith(p) for p in IGNORE_PREFIXES):
            continue
        for name, pattern, advice in RULES:
            if pattern.search(stripped):
                hits.append((i, name, stripped, advice))
                break

    print(f"经历库纯净度检查：{path}")
    print(f"共 {len(hits)} 处疑似混入。\n")
    for lineno, name, line, advice in hits:
        print(f"第 {lineno} 行 [{name}]")
        print(f"  {line[:160]}{'…' if len(line) > 160 else ''}")
        print(f"  → {advice}\n")

    if hits:
        print("提示：这些内容不一定都要删；先判断它是事实、偏好、JD 分析还是简历成句，")
        print("再移到对应文件。事实部分不要因为移走偏好而丢失。")
        print("“简历写法/简历写：”是来源标记，可以被保留。")
        return 1

    print("未发现明显的版式/偏好/JD/简历成句混入。")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
