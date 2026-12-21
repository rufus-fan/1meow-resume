#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""check_resume.py 与 lint_bank.py 的单元测试。

用法：
    python3 tests/scripts.test.py
"""

import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

import check_resume  # noqa: E402
import lint_bank  # noqa: E402


def make_clean_resume(template_name: str) -> str:
    raw = (ROOT / "assets" / "templates" / f"{template_name}.html").read_text(encoding="utf-8")
    replacements = {
        "简历模板 · 1meow-resume": "张明 · 简历",
        "林知远": "张明",
        "13800000000": "13911112222",
        "lin.zhiyuan@example.com": "zhangming@mail.test",
        "example.com": "zhangming.dev",
        "籍贯杭州": "籍贯南京",
        "示例科技有限公司": "星海数据有限公司",
        "示例网络科技有限公司": "云杉网络有限公司",
        "示例大学": "江南大学",
        "智能补货助手": "供应链预警工具",
        "缺货率由 <span class=\"nw\">12</span>% 降至 <span class=\"nw\">6</span>%": "滞销率由 <span class=\"nw\">15</span>% 降至 <span class=\"nw\">7</span>%",
        "库存周转由 <span class=\"nw\">1.8</span> 次提升至 <span class=\"nw\">2.4</span> 次": "库存命中率由 <span class=\"nw\">60</span>% 提升至 <span class=\"nw\">82</span>%",
        "月活用户提升 <span class=\"nw\">40</span>%": "复购用户提升 <span class=\"nw\">35</span>%",
        "月活提升 <span class=\"nw\">40</span>%": "复购提升 <span class=\"nw\">35</span>%",
        "800+": "500+",
        "8 万+": "5 万+",
        "核心接口 P99 耗时由 <span class=\"nw\">420ms</span> 降至 <span class=\"nw\">45ms</span>": "核心接口 P99 耗时由 <span class=\"nw\">380ms</span> 降至 <span class=\"nw\">40ms</span>",
    }
    for k, v in replacements.items():
        raw = raw.replace(k, v)
    return raw


class CheckResumeTests(unittest.TestCase):
    def test_contact_contract(self):
        html = make_clean_resume("classic-single")
        with tempfile.TemporaryDirectory() as td:
            path = Path(td) / "resume.html"
            for old, new in [
                (" ｜ ", bad) for bad in (" | ", "｜", "  ｜ ", " · ", "\u00a0｜ ")
            ] + [
                ("@mail.test", "@mail<br>.test"),
                ("@mail.test", "@mail<wbr>.test"),
                ('<span class="sep"> ｜ </span>', ""),
                ('<div class="contact-row">', '<div class="contact-row"><span class="sep"> ｜ </span>'),
                ("white-space:pre;overflow-wrap:normal", "white-space:normal"),
                ("function layoutContacts(", "function removed("),
            ]:
                with self.subTest(change=new):
                    path.write_text(html.replace(old, new, 1), encoding="utf-8")
                    self.assertTrue(any("报头" in msg for msg in check_resume.check(path, strict=True).fails))

    def test_all_clean_templates_pass_strict(self):
        with tempfile.TemporaryDirectory() as td:
            for tpl in (
                "classic-single",
                "apple-clean",
                "business-blue",
                "swiss-grid",
                "ribbon-blue",
                "mono-terminal",
            ):
                p = Path(td) / f"{tpl}.html"
                p.write_text(make_clean_resume(tpl), encoding="utf-8")
                res = check_resume.check(p, strict=True)
                self.assertEqual(res.fails, [], f"{tpl} 不应失败: {res.fails}")

    def test_bold_names_and_results(self):
        cases = {
            '<p class="plain"><strong>巡检工具</strong></p>': False,
            '<p><b>异常分流：</b>按区域派单</p>': False,
            '<p><strong>异常分流</strong>:按区域派单</p>': False,
            '<p><b>巡检</b>　按区域派单</p>': False,
            '<p>维护「<b>青<span>禾</span></b>」</p>': False,
            '<p>维护<b>「青禾」</b></p>': False,
            '<p><b>异常分流：等待时间缩短</b></p>': True,
            '<p class="plain"><b>巡检：</b><strong>覆盖 40 家</strong></p>': True,
            '<p><b>「青禾」<span>新增 20 人</span></b></p>': True,
            '<p><b>「成本下降」</b></p>': True,
            '<p><strong>增长 25%：</strong>更新流程</p>': True,
            '<p><b>订单量 500：</b>复盘</p>': True,
            '<p class="plain"><strong>建立交接机制并通过跨部门验收</strong></p>': True,
            '<p class="plain"><strong>按时交付</strong></p>': True,
            '<p><b>「成功上线」</b></p>': True,
            '<p class="plain"><b>成本减半</b></p>': True,
            '<p class="plain"><b>巡检</b><br><b>按时交付</b></p>': True,
            '<p><b data-role="label">关键贡献</b></p>': True,
            '<p><b>巡检：</b><span style="font-weight:700">完成验收</span></p>': True,
            '<p style="font-weight:bold">巡检：完成验收</p>': True,
            '<p><b>主导</b>流程改造：按区域派单</p>': True,
        }
        for html, expected in cases.items():
            with self.subTest(html=html):
                dom = check_resume.DOMBuilder()
                dom.feed(html)
                self.assertEqual(check_resume.has_bold_marker(dom.root.children[0]), expected)

    def check_emphasis(self, rows):
        html = make_clean_resume("classic-single").replace("<b>", "").replace("</b>", "")
        anchor = '<p>独立开发「供应链预警工具」：'
        with tempfile.TemporaryDirectory() as td:
            path = Path(td) / "check.html"
            path.write_text(html.replace(anchor, rows + anchor), encoding="utf-8")
            result = check_resume.check(path, strict=True)
            self.assertEqual(result.fails, [])
            return result

    def test_many_distinct_results_are_only_counted(self):
        labels = '<p><b>异常分流：</b>按区域派单</p>' * 10
        rows = "".join(
            f"<p>重构第 {i} 区的仓库派单流程，<strong>等待时间缩短 {i}%</strong></p>"
            for i in range(1, 13)
        )
        res = self.check_emphasis(labels + rows)
        self.assertEqual(res.bold_points, 12)
        self.assertFalse(any("过密" in m or "重复" in m or "上限" in m for m in res.warns))

    def test_few_dense_or_repeated_points_only_warn(self):
        res = self.check_emphasis(
            '<p class="plain"><b>仓库分流</b></p>'
            '<p><b>巡检：</b><strong>建立交接机制并通过跨部门验收</strong></p>'
            '<p>另有<b>建立交接机制并通过跨部门验收</b></p>'
        )
        self.assertEqual(res.bold_points, 2)
        for cue in ("整段粗体", "局部过密", "强调重复", "漏突出"):
            self.assertTrue(any(cue in m for m in res.warns), res.warns)
        self.assertNotIn("交接机制", str(res.warns))

    def test_multiple_emphases_count_once_and_isolated_number_warns(self):
        res = self.check_emphasis(
            '<p>维护<b>「青禾」</b>，<b>建立交接机制</b>，<strong>通过联合验收</strong></p>'
            '<p>流程耗时减少<b>20%</b></p>'
        )
        self.assertEqual(res.bold_points, 2)
        self.assertTrue(any("仅突出数字" in m for m in res.warns))

    def test_formal_title_containing_intern_word_not_flagged(self):
        html = make_clean_resume("classic-single")
        html = html.replace("高级产品经理", "实习生培养体系负责人")
        with tempfile.TemporaryDirectory() as td:
            p = Path(td) / "formal.html"
            p.write_text(html, encoding="utf-8")
            res = check_resume.check(p, strict=True)
            self.assertEqual(res.fails, [], res.fails)

    def test_actual_intern_role_in_work_section_fails(self):
        html = make_clean_resume("classic-single")
        html = html.replace("高级产品经理", "产品运营实习生")
        with tempfile.TemporaryDirectory() as td:
            p = Path(td) / "intern.html"
            p.write_text(html, encoding="utf-8")
            res = check_resume.check(p, strict=False)
            self.assertTrue(any("实习" in m for m in res.fails), res.fails)

    def test_multi_class_section_and_inline_color_detected(self):
        html = make_clean_resume("classic-single")
        html = html.replace('<section class="sec">', '<section class="sec keep">', 2)
        html = html.replace("独立开发「供应链预警工具」", '<span style="color:red">独立开发</span>「供应链预警工具」')
        with tempfile.TemporaryDirectory() as td:
            p = Path(td) / "multiclass.html"
            p.write_text(html, encoding="utf-8")
            res = check_resume.check(p, strict=True)
            self.assertEqual(res.fails, [])
            self.assertTrue(any("内联" in m for m in res.warns), res.warns)

    def test_interleaved_nw_template_sample_caught_in_strict(self):
        html = make_clean_resume("classic-single")
        html = html.replace("复购用户提升 <span class=\"nw\">35</span>%", "月活用户提升 <span class=\"nw\">40</span>%")
        with tempfile.TemporaryDirectory() as td:
            p = Path(td) / "sample_leftover.html"
            p.write_text(html, encoding="utf-8")
            res = check_resume.check(p, strict=True)
            self.assertTrue(any("月活用户提升 40%" in m for m in res.fails), res.fails)

    def test_empty_section_and_garbled_text_fail(self):
        html = make_clean_resume("classic-single")
        html = html.replace(
            "</main>",
            '<section class="sec"><h2 class="sec-h">获奖经历</h2></section></main>',
        )
        html = html.replace("星海数据有限公司", "星海数据\ufffd有限公司")
        with tempfile.TemporaryDirectory() as td:
            p = Path(td) / "broken.html"
            p.write_text(html, encoding="utf-8")
            res = check_resume.check(p, strict=True)
            self.assertTrue(any("空板块" in m for m in res.fails), res.fails)
            self.assertTrue(any("乱码" in m for m in res.fails), res.fails)

    def test_business_blue_narrow_column_and_large_keep_warns(self):
        html = make_clean_resume("business-blue")
        long_summary = "具备十年跨区域综合管理与组织效能建设经验，" * 10
        html = html.replace(
            '<h2 class="sec-h">个人总结</h2>',
            f'<h2 class="sec-h">个人总结</h2><p>{long_summary}</p>',
        )
        html = html.replace(
            '<span class="role">高级产品经理</span>',
            '<span class="role">集团综合行政与跨区域大型园区基础设施统筹运营高级负责人</span>',
            1,
        )
        long_keep = (
            '<article class="entry keep"><div class="head"><span class="org">某大型专项</span>'
            '<span class="when">2023.01 – 2024.01</span></div>'
            '<div class="story edit" contenteditable="true">'
            + "".join(f"<p>专项交付细节记录与跨部门验收流程说明第 {i} 项，覆盖全国十余个区域节点协同推进并形成标准制度手册。</p>" for i in range(1, 6))
            + "</div></article>"
        )
        html = html.replace(
            "</main>",
            f'<section class="sec"><h2 class="sec-h">关键项目</h2>{long_keep}</section></main>',
        )
        with tempfile.TemporaryDirectory() as td:
            p = Path(td) / "narrow.html"
            p.write_text(html, encoding="utf-8")
            res = check_resume.check(p, strict=True)
            self.assertEqual(res.fails, [], res.fails)
            self.assertTrue(any("个人总结" in m and "双栏主栏较窄" in m for m in res.warns), res.warns)
            self.assertTrue(any("职位标题偏长" in m for m in res.warns), res.warns)
            self.assertTrue(any(".keep" in m for m in res.warns), res.warns)

    def test_standalone_protected_internship_passes_strict(self):
        html = make_clean_resume("apple-clean")
        intern_sec = (
            '<section class="sec"><h2 class="sec-h">实习经历</h2>'
            '<article class="entry"><div class="head"><span class="org">某头部互联网公司</span>'
            '<span class="role">增长产品实习生</span><span class="when">2020.06 – 2020.09</span></div>'
            '<div class="story edit" contenteditable="true">'
            "<p>参与新人首单转化实验拆解，梳理 3 条核心漏斗归因并输出产品优化建议获采纳。</p>"
            "</div></article></section>"
        )
        html = html.replace("</main>", intern_sec + "</main>")
        with tempfile.TemporaryDirectory() as td:
            p = Path(td) / "intern_kept.html"
            p.write_text(html, encoding="utf-8")
            res = check_resume.check(p, strict=True)
            self.assertEqual(res.fails, [], res.fails)
            self.assertTrue(any("实习经历" in m for m in res.passes), res.passes)

    def test_check_resume_json_summary_is_traceable(self):
        with tempfile.TemporaryDirectory() as td:
            p = Path(td) / "clean.html"
            p.write_text(make_clean_resume("classic-single"), encoding="utf-8")
            proc = subprocess.run(
                [sys.executable, str(ROOT / "scripts" / "check_resume.py"), "--strict", "--json", str(p)],
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
            payload = json.loads(proc.stdout)
            self.assertEqual(payload["tool"], "check_resume.py")
            self.assertGreater(payload["counts"]["bold_points"], 0)
            self.assertEqual(payload["template"], "classic-single")
            self.assertTrue(payload["strict"])
            self.assertEqual(payload["exit_code"], 0)
            self.assertTrue(payload["verification"]["structure_passed"])
            self.assertFalse(payload["verification"]["print_verified"])
            self.assertFalse(payload["verification"]["semantic_verified"])
            self.assertIn("T", payload["timestamp"])


class LintBankTests(unittest.TestCase):
    def test_clean_bank_with_legitimate_fact_words(self):
        bank = """# 经历库 · 张明

- 建立：2026-12-17
- 最后更新：2026-12-17
- 来源：用户口述
- 状态说明：待补充 / 初步整理 / 已核实 / 暂缓（原因）
- 记法：只记事实。

## 经历清单

| 经历 | 关系类型 | 职位 | 时间 | 状态 | 默认深挖 |
| --- | --- | --- | --- | --- | --- |
| 星海数据 | 正式雇佣 | 产品经理 | 2023.03 – 至今 | 已核实（按 增长产品 补过） | 是 |
| 云杉网络 | 正式雇佣 | 产品专员 | 2020.07 – 2023.02 | 暂缓（早期/暂不相关） | 否 |

## 经历详情

### 星海数据

- 主导统一品牌视觉风格与 A4 打印表单导出功能。
- 在大促中突出解决订单超时问题，根据用户偏好推荐商品。
- 真实参与边界：独立负责规则设计与跨部门排期验收，累计覆盖 500+ 门店。
- 客观限制：2023 年采购节支细项（未核对）；因保密协议不便披露具体客户名与合同额。
"""
        hits = lint_bank.lint_text(bank)
        self.assertEqual(hits, [], f"合理纯事实与客观限制不应误报: {hits}")

    def test_dirty_bank_catches_prefs_jd_inference_and_bad_status(self):
        bank = """# 经历库 · 张明

## 经历清单

| 经历 | 关系类型 | 职位 | 时间 | 状态 | 默认深挖 |
| --- | --- | --- | --- | --- | --- |
| 星海数据 | 正式雇佣 | 产品经理 | 2023.03 – 至今 | 已扫描 | 是 |
| 云杉网络 | 正式雇佣 | 产品专员 | 2020.07 – 2023.02 | 暂缓 | 否 |

## 经历详情

- 用户希望字号大一点，控制在一页纸。
- 这份 JD 要求高并发经验。
- 1. 【你的动作】做了分层（置信度：中）
- 实际参与与可胜任定位：作为项目负责人落地（模型推导-可胜任）。
"""
        hits = lint_bank.lint_text(bank)
        categories = {h[1] for h in hits}
        self.assertIn("经历状态不规范", categories)
        self.assertIn("版式/呈现要求", categories)
        self.assertIn("JD/岗位分析", categories)
        self.assertIn("模型推导/拔高策略混入", categories)

    def test_display_preference_notice_separated_from_errors_and_json_no_pii(self):
        bank = """# 经历库 · 匿名测试

## 经历清单

| 经历 | 关系类型 | 职位 | 时间 | 状态 | 默认深挖 |
| --- | --- | --- | --- | --- | --- |
| 某科技公司 | 正式雇佣 | 行政主管 | 2022.01 – 至今 | 已核实 | 是 |

## 经历详情

### 某科技公司
- 系统不点名具体产品。
- 展示时隐去具体客户名，对外统称某头部制造业客户。
"""
        detailed = lint_bank.lint_text_detailed(bank)
        self.assertEqual(len(detailed), 2, detailed)
        for item in detailed:
            self.assertEqual(item["severity"], "notice")
            self.assertEqual(item["category"], "展示偏好提示")
            self.assertEqual(item["target"], "简历偏好.md")

        with tempfile.TemporaryDirectory() as td:
            p = Path(td) / "bank.md"
            p.write_text(bank, encoding="utf-8")

            # 默认模式兼容旧库：仅强提示时退出码为 0，明确区分错误与提示
            proc_default = subprocess.run(
                [sys.executable, str(ROOT / "scripts" / "lint_bank.py"), str(p)],
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(proc_default.returncode, 0, proc_default.stdout + proc_default.stderr)
            self.assertIn("强提示", proc_default.stdout)
            self.assertIn("建议归属：简历偏好.md", proc_default.stdout)

            # --strict 拦截强提示
            proc_strict = subprocess.run(
                [sys.executable, str(ROOT / "scripts" / "lint_bank.py"), "--strict", str(p)],
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(proc_strict.returncode, 1, proc_strict.stdout + proc_strict.stderr)

            # --json 机读摘要不泄露原文敏感片段
            proc_json = subprocess.run(
                [sys.executable, str(ROOT / "scripts" / "lint_bank.py"), "--json", str(p)],
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(proc_json.returncode, 0, proc_json.stdout + proc_json.stderr)
            payload = json.loads(proc_json.stdout)
            self.assertEqual(payload["counts"]["errors"], 0)
            self.assertEqual(payload["counts"]["notices"], 2)
            self.assertNotIn("某头部制造业客户", proc_json.stdout)

    def test_guessed_field_and_conservative_presentation_blocked_as_errors(self):
        dirty_bank = """# 经历库 · 匿名测试

## 经历清单

| 经历 | 关系类型 | 职位 | 时间 | 状态 | 默认深挖 |
| --- | --- | --- | --- | --- | --- |
| 某科技公司 | 正式雇佣 | 产品经理 | 2023.01 – 至今 | 已核实 | 是 |

## 经历详情

### 某科技公司
- 地点：某市（推测现居某市，待确认）
- 备注：用户明确要求按真实边界保守呈现、不拔高。
- 实习记录：按保守边界如实呈现，仅写一两行。
"""
        detailed = lint_bank.lint_text_detailed(dirty_bank)
        error_cats = {d["category"] for d in detailed if d["severity"] == "error"}
        self.assertIn("未确认推测混入", error_cats, detailed)
        self.assertIn("版式/呈现要求", error_cats, detailed)
        self.assertEqual(len([d for d in detailed if d["severity"] == "error"]), 3, detailed)

        with tempfile.TemporaryDirectory() as td:
            p = Path(td) / "dirty_guess.md"
            p.write_text(dirty_bank, encoding="utf-8")
            proc = subprocess.run(
                [sys.executable, str(ROOT / "scripts" / "lint_bank.py"), str(p)],
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(proc.returncode, 1, proc.stdout + proc.stderr)

    def test_objective_unknown_and_memory_gaps_not_false_positived(self):
        clean_bank = """# 经历库 · 匿名测试

## 经历清单

| 经历 | 关系类型 | 职位 | 时间 | 状态 | 默认深挖 |
| --- | --- | --- | --- | --- | --- |
| 某科技公司 | 实习 | 增长产品实习生 | 2021.06 – 2021.09 | 初步整理 | 否 |

## 经历详情

### 某科技公司
- 地点：待补充
- 真实参与边界：未主导方案，由导师分配执行活动配置与数据跟踪；是否自写 SQL 记不清，具体产出数据记不清。
- 客观限制：原始报表口径未核对；因保密协议不便披露客户明细。
"""
        detailed = lint_bank.lint_text_detailed(clean_bank)
        self.assertEqual(detailed, [], f"合法客观缺口/记忆状态不应误报: {detailed}")

    def test_project_headcount_copied_from_team_emits_notice(self):
        bank = """# 经历库 · 匿名测试

## 经历清单

| 经历 | 关系类型 | 职位 | 时间 | 状态 | 默认深挖 |
| --- | --- | --- | --- | --- | --- |
| 某企业软件公司 | 正式雇佣 | 产品经理 | 2022.07 – 2024.02 | 已核实 | 是 |

## 经历详情

### 某企业软件公司

#### 基本信息
- 团队与管辖盘子：产品设计组 5 人（3 产品 + 2 设计），协作研发约 20 人。

#### 工作流 / 项目 A
- 真实参与边界：负责模块方案设计与验收，与设计（2人）、研发（约20人协作团队）协同落地。

#### 工作流 / 项目 B
- 真实参与边界：独立主导方案并与 4 人专项小组协作完成上线。
"""
        detailed = lint_bank.lint_text_detailed(bank)
        self.assertEqual(len(detailed), 1, detailed)
        self.assertEqual(detailed[0]["severity"], "notice")
        self.assertEqual(detailed[0]["category"], "项目人数来源核对提示")
        self.assertIn("2人/20人", str(detailed[0]["advice"]))

        with tempfile.TemporaryDirectory() as td:
            p = Path(td) / "team_copy.md"
            p.write_text(bank, encoding="utf-8")
            proc_strict = subprocess.run(
                [sys.executable, str(ROOT / "scripts" / "lint_bank.py"), "--strict", str(p)],
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(proc_strict.returncode, 1, proc_strict.stdout + proc_strict.stderr)

    def test_project_boundary_without_copied_team_headcount_clean(self):
        bank = """# 经历库 · 匿名测试

## 经历清单

| 经历 | 关系类型 | 职位 | 时间 | 状态 | 默认深挖 |
| --- | --- | --- | --- | --- | --- |
| 某企业软件公司 | 正式雇佣 | 产品经理 | 2022.07 – 2024.02 | 已核实 | 是 |

## 经历详情

### 某企业软件公司

#### 基本信息
- 团队与管辖盘子：产品设计组 5 人（3 产品 + 2 设计），协作研发约 20 人。

#### 工作流 / 项目 A
- 真实参与边界：负责模块方案设计、验收及销售协同推进（未单独确认具体投入人数）。
"""
        detailed = lint_bank.lint_text_detailed(bank)
        self.assertEqual(detailed, [], f"未复制团队人数不应误报: {detailed}")

    def test_experiment_positive_and_rollout_unverified_emits_notice(self):
        bank = """# 经历库 · 匿名测试

## 经历清单

| 经历 | 关系类型 | 职位 | 时间 | 状态 | 默认深挖 |
| --- | --- | --- | --- | --- | --- |
| 某软件公司 | 正式雇佣 | 产品经理 | 2023.01 – 至今 | 已核实 | 是 |

## 经历详情

### 某软件公司

#### 工作流 / 项目 A
- 结果与口径：方案 A 与方案 B 两组实验均正向并已全量上线｜来源：R6。
"""
        detailed = lint_bank.lint_text_detailed(bank)
        self.assertEqual(len(detailed), 1, detailed)
        self.assertEqual(detailed[0]["severity"], "notice")
        self.assertEqual(detailed[0]["category"], "实验正向与全量核对提示")

        with tempfile.TemporaryDirectory() as td:
            p = Path(td) / "exp_unverified.md"
            p.write_text(bank, encoding="utf-8")

            proc_default = subprocess.run(
                [sys.executable, str(ROOT / "scripts" / "lint_bank.py"), str(p)],
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(proc_default.returncode, 0, proc_default.stdout + proc_default.stderr)
            self.assertIn("实验正向与全量核对提示", proc_default.stdout)

            proc_strict = subprocess.run(
                [sys.executable, str(ROOT / "scripts" / "lint_bank.py"), "--strict", str(p)],
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(proc_strict.returncode, 1, proc_strict.stdout + proc_strict.stderr)

    def test_experiment_positive_and_rollout_verified_or_separated_clean(self):
        bank = """# 经历库 · 匿名测试

## 经历清单

| 经历 | 关系类型 | 职位 | 时间 | 状态 | 默认深挖 |
| --- | --- | --- | --- | --- | --- |
| 某软件公司 | 正式雇佣 | 产品经理 | 2023.01 – 至今 | 已核实 | 是 |

## 经历详情

### 某软件公司

#### 工作流 / 项目 A
- 方案 A：结果方向正向，已全量上线（来源核对：R6 原话逐组核实）。
- 方案 B：结果方向正向，是否全量待补充；其余两组效果一般未全量。
- 方案 C：面向全量免费用户验证，转化趋势正向，未提供绝对退订率。
- 复盘记录：实验一验证方向正向。实验二已全量上线。
"""
        detailed = lint_bank.lint_text_detailed(bank)
        self.assertEqual(detailed, [], f"合法分列/已核实验记录不应误报: {detailed}")


if __name__ == "__main__":
    unittest.main(verbosity=2)
