#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""经历库纯净度与状态规范检查。

用法：
    python3 scripts/lint_bank.py 经历库.md
    python3 scripts/lint_bank.py --strict 经历库.md
    python3 scripts/lint_bank.py --json 经历库.md

只做提示，不自动改写。经历库只保存 100% 客观事实，命中项通常应该移到：
    字体/格式/风格/页数/展示偏好     -> 简历偏好.md
    JD/岗位要求/匹配矩阵/拔高定位    -> JD-<公司>-<岗位>.md
    未确认模型推导/对话草稿          -> 核实为纯事实后入库，或移出经历库
    自我评价/个人总结/简历成句       -> 提取纯事实后删掉成句（固定偏好表达可放 简历偏好.md）

合法状态：待补充 / 初步整理（含括号补注）/ 已核实（含括号补注）/ 暂缓（必须带原因）

说明：
- 确定错误（error）：状态不规范、版式偏好、JD 分析、未确认推导、简历成句；默认返回退出码 1。
- 强提示（notice）：疑似展示/脱敏偏好（如“系统不点名具体产品”）、项目人数与部门人数同值核对、
  以及实验同句出现“正向”与“全量”未标来源核对提醒；默认输出定位提示并返回 0，
  加 --strict 时返回 1，以兼容历史经历库。
- “简历写法”“简历写：”是来源标记，带“未核对”“不便披露”的客观限制及“主导/负责”等事实词不误报。
"""

from datetime import datetime, timezone
import json
import re
import sys
from pathlib import Path
from typing import Dict, List, Tuple

VERSION = "2.3"

# (category, pattern, advice, target, severity)
RULES: List[Tuple[str, re.Pattern, str, str, str]] = [
    (
        "未确认推测混入",
        re.compile(
            r"推测.{0,16}(?:待确认|待核实|待核)|[（(]\s*推测[^）)]*[）)]|"
            r"(?:暂按|暂记|暂估|默认按).{0,12}(?:待确认|待核实)"
        ),
        "未知事实字段只能写“待补充”，严禁在经历库字段中夹带带猜值的推测",
        "经历库.md（改为“待补充”或删除猜值）",
        "error",
    ),
    (
        "模型推导/拔高策略混入",
        re.compile(
            r"模型推导-可胜任|可拔高切入点|拔高维度|拔高锚点|面试防线要点|胜任力定位|"
            r"置信度\s*[：:]\s*(?:高|中|低)|推测草稿|待补草稿|"
            r"【(?:背景/目标|你的动作|关键判断/取舍|结果/指标|协作/边界)】"
        ),
        "经历库只存经核实的纯事实；拔高定档与面试防线请移到 JD-<公司>-<岗位>.md，未确认推导勿直接入库",
        "JD-<公司>-<岗位>.md",
        "error",
    ),
    (
        "版式/呈现要求",
        re.compile(
            r"字体大小|字号|字重|行距|字距|段间距|行间距|页边距|版式|排版|配色|留白|"
            r"(?:控制|压成|放进|保持)一页|不超过两页|一页纸|页数上限|"
            r"(?:简历|整体|呈现|页面|输出)(?:风格|偏好|加粗|斜体|下划线|配色)|"
            r"用户(?:明确)?(?:希望|要求|说|觉得|偏好|倾向).{0,20}(?:字体|字号|格式|版式|颜色|排版|页数|风格|简洁|精简|详细|突出|淡化|弱化|加粗|斜体|下划线|照片|薪资|呈现|不拔高|保守写|保守呈现|保守表达|如实呈现|一两行|仅写.{0,4}行|只写.{0,4}行)|"
            r"(?:按|以).{0,12}(?:保守|真实)边界.{0,8}(?:呈现|表达|写)|"
            r"保守呈现|不拔高(?:呈现|表达|写入)?|(?:仅|只)写一两行|"
            r"不要(?:写进简历|放进简历)|不要(?:写|放|加|用).{0,12}(?:字体|字号|颜色|照片|总结|薪资|收入)|"
            r"不写进简历|不放进简历|(?:突出|淡化|弱化)(?:展示|呈现|表达)"
        ),
        "只把“呈现/保守写法要求”移到 简历偏好.md；经历库只留客观分工（如“未主导、记不清”）与纯事实",
        "简历偏好.md",
        "error",
    ),
    (
        "JD/岗位分析",
        re.compile(
            r"(?<![A-Za-z])JD(?![A-Za-z])|岗位描述|职位描述|任职要求|岗位职责|"
            r"匹配矩阵|投递建议|招聘要求|岗位要求|目标岗位"
        ),
        "移到对应的 JD-<公司>-<岗位>.md；目标岗位选择可放 简历偏好.md",
        "JD-<公司>-<岗位>.md",
        "error",
    ),
    (
        "简历成句/总结",
        re.compile(r"自我评价|个人总结|简历版本|投递版本|简历腔"),
        "事实留在经历库；成句/总结从库里删掉（固定偏好表达记到 简历偏好.md）",
        "简历偏好.md（如属固定表达偏好）或删除成句",
        "error",
    ),
    (
        "展示偏好提示",
        re.compile(
            r"(?:不点名|不具名|匿名处理|统称).{0,12}(?:具体)?(?:产品|系统|工具|平台|厂商|供应商|客户|品牌|公司)|"
            r"(?:系统|产品|客户|品牌|公司).{0,4}不点名(?:具体)?(?:产品|系统|工具|平台|名称|名)?|"
            r"(?:展示|呈现|投递|简历中|简历里|对外)(?:时|统一)?(?:不写|隐去|不点名|不展开|不提及|统称|改称|脱敏展示)|"
            r"(?:展示口径|对外口径|写作口径|呈现口径)"
        ),
        "疑似“怎么写/是否点名”的展示偏好，建议移到 简历偏好.md；若仅记录涉密/客观限制请保留事实表述",
        "简历偏好.md",
        "notice",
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

# 客观限制表述（如“不便披露”“未核对”），在未叠加明确展示规则时不误报
OBJECTIVE_CONSTRAINT_RE = re.compile(r"不便披露|未核对|待核实|涉密|保密协议")
EXPLICIT_DISPLAY_RULE_RE = re.compile(
    r"不点名|简历中|简历里|展示口径|对外口径|写作口径|呈现口径|展示时|投递时|对外统称"
)
HEADCOUNT_RE = re.compile(
    r"(?:约\s*)?(\d+)\s*(?:名|位|个)?(?:人|产品|设计|研发|开发|测试|运营|销售|后端|前端|算法|PM|QA|RD|UE|UI)"
)
PROJECT_BOUNDARY_RE = re.compile(r"(?:真实参与边界|参与边界|项目分工)\s*[：:]")
TEAM_SCOPE_RE = re.compile(r"(?:团队与管辖盘子|团队规模|团队配置|汇报与团队)\s*[：:]")
PROJECT_HEADCOUNT_CONFIRMED_RE = re.compile(r"项目实参已确认|项目级已确认|经确认该项目")
SENTENCE_SPLIT_RE = re.compile(r"[。！？；]")
EXPERIMENT_POSITIVE_RE = re.compile(r"正向")
EXPERIMENT_ROLLOUT_RE = re.compile(
    r"(?<![未不非否无])(?<!是否)(?<!没有)(?<!尚未)(?<!并未)全量"
    r"(?!未知|待补充|待核|状态待核|状态未知|免费|付费|老客|新客|活跃|用户|门店|客户|大盘|数据|样本)"
)
EXPERIMENT_ROLLOUT_VERIFIED_RE = re.compile(
    r"逐组核对|逐组核实|逐组确认|逐项核对|逐项核实|全量已核|上线状态已核|原话确认全量|来源核对|来源已核"
)


def lint_text_detailed(text: str) -> List[Dict[str, object]]:
    lines = text.splitlines()
    findings: List[Dict[str, object]] = []
    in_code_block = False
    in_list_table = False
    in_company_basic = False
    in_company_project = False
    company_team_headcounts: set = set()

    for i, line in enumerate(lines, 1):
        stripped = line.strip()
        if stripped.startswith("```"):
            in_code_block = not in_code_block
            continue
        if in_code_block or not stripped:
            continue

        if stripped.startswith("## "):
            in_list_table = stripped == "## 经历清单"
            in_company_basic = False
            in_company_project = False
            company_team_headcounts = set()
        elif stripped.startswith("### "):
            in_company_basic = False
            in_company_project = False
            company_team_headcounts = set()
        elif stripped.startswith("#### "):
            heading = stripped[5:].strip()
            in_company_basic = "基本信息" in heading
            in_company_project = any(k in heading for k in ("工作流", "项目", "战役", "模块"))

        if in_company_basic and TEAM_SCOPE_RE.search(stripped):
            for m in HEADCOUNT_RE.finditer(stripped):
                company_team_headcounts.add(m.group(1))

        if (
            in_list_table
            and stripped.startswith("|")
            and not stripped.startswith("| ---")
            and "状态" not in stripped
        ):
            cells = [c.strip() for c in stripped.strip("|").split("|")]
            if len(cells) >= 5:
                status = cells[4]
                if status in LEGACY_STATUSES or not VALID_STATUS_RE.match(status):
                    advice = (
                        "旧状态或无原因暂缓，请改用：待补充 / 初步整理 / 已核实 / 暂缓（原因）"
                        if status in LEGACY_STATUSES
                        else "状态值不规范，请使用：待补充 / 初步整理 / 已核实 / 暂缓（原因）"
                    )
                    findings.append(
                        {
                            "line": i,
                            "severity": "error",
                            "category": "经历状态不规范",
                            "target": "经历库.md（经历清单状态列）",
                            "excerpt": stripped,
                            "advice": advice,
                        }
                    )
                    continue

        if any(stripped.startswith(p) for p in IGNORE_PREFIXES):
            continue

        matched_rule = False
        for name, pattern, advice, target, severity in RULES:
            if not pattern.search(stripped):
                continue
            if (
                severity == "notice"
                and OBJECTIVE_CONSTRAINT_RE.search(stripped)
                and not EXPLICIT_DISPLAY_RULE_RE.search(stripped)
            ):
                continue
            findings.append(
                {
                    "line": i,
                    "severity": severity,
                    "category": name,
                    "target": target,
                    "excerpt": stripped,
                    "advice": advice,
                }
            )
            matched_rule = True
            break

        emitted_project_notice = False
        if (
            not matched_rule
            and in_company_project
            and company_team_headcounts
            and PROJECT_BOUNDARY_RE.search(stripped)
            and not PROJECT_HEADCOUNT_CONFIRMED_RE.search(stripped)
        ):
            project_counts = {m.group(1) for m in HEADCOUNT_RE.finditer(stripped)}
            overlap = sorted(project_counts & company_team_headcounts, key=int)
            if overlap:
                counts_desc = "/".join(f"{c}人" for c in overlap)
                findings.append(
                    {
                        "line": i,
                        "severity": "notice",
                        "category": "项目人数来源核对提示",
                        "target": "经历库.md（核对项目真实参与人数来源）",
                        "excerpt": stripped,
                        "advice": (
                            f"具体项目的“真实参与边界”出现与同公司“团队与管辖盘子”相同的具体人数配置（{counts_desc}），"
                            "请核对是否有该项目级明确确认，严禁将公司/部门团队规模直接外推复制到具体项目"
                        ),
                    }
                )
                emitted_project_notice = True

        if not matched_rule and not emitted_project_notice and not in_list_table:
            for sentence in SENTENCE_SPLIT_RE.split(stripped):
                if (
                    EXPERIMENT_POSITIVE_RE.search(sentence)
                    and EXPERIMENT_ROLLOUT_RE.search(sentence)
                    and not EXPERIMENT_ROLLOUT_VERIFIED_RE.search(sentence)
                ):
                    findings.append(
                        {
                            "line": i,
                            "severity": "notice",
                            "category": "实验正向与全量核对提示",
                            "target": "经历库.md（逐组核对实验结果方向与是否全量上线）",
                            "excerpt": stripped,
                            "advice": (
                                "同一句同时出现“正向”与“全量”且未标明来源核对，请人工逐组核对原话是否每组均已真正全量上线；"
                                "仅确认结果方向正向的组严禁自动外推为已全量，未确认上线状态请留空或标“待补充”，"
                                "已逐组核实全量时可注明“逐组核对/来源核对/全量已核”"
                            ),
                        }
                    )
                    break

    return findings


def lint_text(text: str) -> List[Tuple[int, str, str, str]]:
    """保持向后兼容的接口，返回 (行号, 类别, 原文行, 建议)。"""
    return [
        (int(f["line"]), str(f["category"]), str(f["excerpt"]), str(f["advice"]))
        for f in lint_text_detailed(text)
    ]


def main() -> int:
    raw_args = sys.argv[1:]
    strict = "--strict" in raw_args
    as_json = "--json" in raw_args
    positional = [a for a in raw_args if a not in ("--strict", "--json")]

    if len(positional) != 1:
        print(__doc__.strip())
        return 2

    path = Path(positional[0])
    if not path.exists():
        print(f"找不到文件：{path}")
        return 2

    text = path.read_text(encoding="utf-8")
    findings = lint_text_detailed(text)
    errors = [f for f in findings if f["severity"] == "error"]
    notices = [f for f in findings if f["severity"] == "notice"]

    exit_code = 1 if (errors or (strict and notices)) else 0

    if as_json:
        # 机读摘要不输出原文片段，避免将个人经历写入共享日志
        summary = {
            "tool": "lint_bank.py",
            "version": VERSION,
            "timestamp": datetime.now(timezone.utc).isoformat(timespec="seconds"),
            "file": path.name,
            "strict": strict,
            "exit_code": exit_code,
            "verification": {
                "bank_lint_passed": exit_code == 0,
                "semantic_verified": False,
            },
            "counts": {
                "errors": len(errors),
                "notices": len(notices),
            },
            "findings": [
                {
                    "line": f["line"],
                    "severity": f["severity"],
                    "category": f["category"],
                    "target": f["target"],
                    "advice": f["advice"],
                }
                for f in findings
            ],
        }
        print(json.dumps(summary, ensure_ascii=False, indent=2))
        return exit_code

    print(f"经历库纯净度检查：{path}")
    print(f"确定错误 {len(errors)} 处，强提示 {len(notices)} 处。\n")

    if errors:
        print("【确定错误】")
        for f in errors:
            line_str = str(f["excerpt"])
            print(f"第 {f['line']} 行 [{f['category']}]（建议归属：{f['target']}）")
            print(f"  {line_str[:160]}{'…' if len(line_str) > 160 else ''}")
            print(f"  → {f['advice']}\n")

    if notices:
        print("【强提示 / 定位提醒】")
        for f in notices:
            line_str = str(f["excerpt"])
            print(f"第 {f['line']} 行 [{f['category']}]（建议归属：{f['target']}）")
            print(f"  {line_str[:160]}{'…' if len(line_str) > 160 else ''}")
            print(f"  → {f['advice']}\n")

    if errors:
        print("提示：经历库只保存纯事实；请把偏好移到 简历偏好.md，把 JD/拔高定位与防线移到 JD-<公司>-<岗位>.md。")
        print("“简历写法/简历写：”是来源标记，可以被保留。")
    elif notices:
        if strict:
            print("严格模式未通过：请处理上述强提示（展示偏好移至 简历偏好.md，人数或实验全量逐项核对）后复查。")
        else:
            print("无确定错误；以上强提示请人工确认归属（加 --strict 可拦截提示项）。")
    else:
        print("未发现明显的版式/偏好/JD/拔高推导/简历成句混入，状态写法规范。")
    print("注：本脚本仅查结构与混入痕迹；事实真假与分工边界需逐条语义核对。")
    return exit_code


if __name__ == "__main__":
    raise SystemExit(main())
