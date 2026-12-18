#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""check_resume.py 与 lint_bank.py 的单元测试。

用法：
    python3 tests/scripts.test.py
"""

from pathlib import Path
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

    def test_strong_bold_budget_is_counted_and_fails_strict(self):
        html = make_clean_resume("classic-single")
        extra_bullets = "".join(
            f"<p>完成指标 {i}：<strong>增长 {i}%</strong></p>" for i in range(1, 10)
        )
        html = html.replace(
            '<p>独立开发「供应链预警工具」：',
            extra_bullets + '<p>独立开发「供应链预警工具」：',
        )
        with tempfile.TemporaryDirectory() as td:
            p = Path(td) / "overflow.html"
            p.write_text(html, encoding="utf-8")
            res = check_resume.check(p, strict=True)
            self.assertTrue(any("超过 8 条上限" in m for m in res.fails), res.fails)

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
| 星海数据 | 正式雇佣 | 产品经理 | 2023.03 – 至今 | 已核实 | 是 |
| 云杉网络 | 正式雇佣 | 产品专员 | 2020.07 – 2023.02 | 暂缓（早期/暂不相关） | 否 |

## 经历详情

### 星海数据

- 主导统一品牌视觉风格与 A4 打印表单导出功能。
- 在大促中突出解决订单超时问题，根据用户偏好推荐商品。
- 真实参与边界：独立负责规则设计与跨部门排期验收，累计覆盖 500+ 门店。
"""
        hits = lint_bank.lint_text(bank)
        self.assertEqual(hits, [], f"合理纯事实不应误报: {hits}")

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


if __name__ == "__main__":
    unittest.main(verbosity=2)
