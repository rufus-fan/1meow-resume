<p align="center">
  <img src="./assets/readme/hero.svg" width="100%" alt="1meow-resume：把零散经历整理成一份高竞争力可投递中文简历的 Agent Skill">
</p>

一个专为中文求职打造的高竞争力简历 Agent Skill。不只是帮你“记账排版”，而是用招聘方与市场定价视角重估你的经历价值，交付带面试防线的可编辑 A4 HTML 简历。

```text
经历库建档 → 关联打包深挖 + 低估诊断 → 系统化胜任力拔高 → 单主轴 JD 匹配 → 预置 SVG 线框选型 → 可编辑 A4 HTML + 面试防线
```

---

## 核心竞争力：为什么不是普通“改简历 Prompt”？

### 1. 系统化拔高引擎：彻底告别“老实人口吻”
绝大多数求职者写简历的最大损失不是没做过事，而是**自我矮化**——把核心推进写成“参与/协助”，把团队打赢的仗缩成“我改了两个配置页”，把救火与及时止损略过不提。`1meow-resume` 内置 4 步闭环拔高引擎（[references/elevation.md](references/elevation.md)）：
- **低估诊断**：自动扫描 5 类自我矮化信号（配角词掩盖强贡献、团队成果拆零、只写交付不写价值、熟悉工作过度谦虚、隐藏高含金量背景）；
- **胜任力升格判定**：只要你理解全链路决策且能力足以扛住面试，直接升格为「项目负责人 / 核心主导 / 牵头落地」，收拢团队协同成果为主导战绩；
- **6 维升维重写**：逐条对照「角色担当 / 主动性 / 重要度与难度 / 业务结果含止损 / 组织影响力 / 职级感与关键取舍」六维拔高；
- **必附「核心拔高与面试防线」**：每一次角色升格与竞争力重写，交付时都会附上对应的**面试官追问预判 + 应答骨架**，让你不仅敢投，上场更能稳稳接住 2–3 层追问。

### 2. 事实、偏好、JD、版式四层解耦
工作区严格分离 4 类文件：`经历库.md`（底稿与可拔高锚点，附 `lint_bank.py` 纯净度检查）、`简历偏好.md`、`JD-<公司>-<岗位>.md`、`简历/<姓名>-<公司|通用版>.html`。半年后换岗位、换模板，直接从经历库按新规范重组，不丢事实、不污染历史。

### 3. 单主轴 JD 深度匹配 + 关联打包深挖
- **先锁唯一主轴**：拿到 JD 后先锁定「偏管理 / 偏技术 / 偏业务产品」主轴并占全篇 ≥ 60%–70% 篇幅与加粗预算（小标题、产品名、事项名本身不计，正文加粗要点合计 ≤ 8 条），拒绝“管理、技术、运营各写两句但全没说透”的大杂烩；
- **不切香肠**：默认只深挖最近两段有代表性的经历，一轮聚焦同一工作流按难度打包 2–6 问；记忆模糊或描述笼统时，结合线索推出可能性最高的单条完整故事线草稿供纠偏。

### 4. 「工作经历 × 关键项目」职责分离，杜绝两处抄重
生成前由模型自动预判适合**合写**还是**拆分为双模块**（高管/资深专家、单司 3 年+ 多独立大项目、跨界转行自动建议拆分）。拆分时严守防重复铁律：**「工作经历」只管位子、晋升与盘子，「关键项目」专攻 2–4 场打赢的硬仗**。

### 5. 所见即所得 A4 编辑器 + `--strict` 交付门禁
- **浏览器直接改字**：点击任意文字可编辑，粘贴自动清洗外来格式，`Tab / Shift+Tab` 切换三级段落层级，右上角实时估算 A4 页数；
- **原位头像开关与裁剪**：顶部工具栏一个清爽的「显示头像」复选框，勾选后在报头/侧栏原位展示上传框，内置原生 `<dialog>` 裁剪弹窗（支持缩放、水平/垂直构图微调），自动高清 JPEG Base64 内嵌进单文件 HTML，发给 HR 不丢图；
- **严格门禁**：内置 [scripts/check_resume.py](scripts/check_resume.py) `--strict` 校验，拦截示例残留、加粗超标、实习/个人项目混入工作经历、外部脚本依赖等问题。

---

## 6 套风格迥异的可编辑模板预览

> 以下 6 套预览均由同一份完全虚构的示范经历（**一喵**：呼噜互动 CEO / 橘子智能海外事业部总裁 & CFO / 北极星创投合伙人 / 东岸联合商学院 MBA）按各模板专属规范真实渲染生成，点击下方链接可查看完整可编辑 HTML 示范文件。

<table>
  <tr>
    <td align="center" width="33.3%">
      <a href="./examples/classic-single-demo.html">
        <img src="./assets/readme/demos/classic-single.png" width="100%" alt="classic-single 经典米色单栏预览">
      </a><br>
      <b>01 · 经典米色单栏</b> (<code>classic-single</code>)<br>
      <sub>米色纸面 + 宋体标题｜通用、资深管理、产品运营、咨询</sub><br>
      <a href="./examples/classic-single-demo.html">示范 HTML</a> · <a href="./references/templates/classic-single.md">模板规范</a>
    </td>
    <td align="center" width="33.3%">
      <a href="./examples/apple-clean-demo.html">
        <img src="./assets/readme/demos/apple-clean.png" width="100%" alt="apple-clean 苹果极简风预览">
      </a><br>
      <b>02 · 苹果极简风</b> (<code>apple-clean</code>)<br>
      <sub>全幅浅灰报头 + 左置圆头像｜互联网、AI 应用、产品、研发</sub><br>
      <a href="./examples/apple-clean-demo.html">示范 HTML</a> · <a href="./references/templates/apple-clean.md">模板规范</a>
    </td>
    <td align="center" width="33.3%">
      <a href="./examples/business-blue-demo.html">
        <img src="./assets/readme/demos/business-blue.png" width="100%" alt="business-blue 商务蓝色双栏预览">
      </a><br>
      <b>03 · 商务蓝色双栏</b> (<code>business-blue</code>)<br>
      <sub>全高深海蓝左栏 + 跨页通栏｜高管、金融、海归/名校首选</sub><br>
      <a href="./examples/business-blue-demo.html">示范 HTML</a> · <a href="./references/templates/business-blue.md">模板规范</a>
    </td>
  </tr>
  <tr>
    <td align="center" width="33.3%">
      <a href="./examples/swiss-grid-demo.html">
        <img src="./assets/readme/demos/swiss-grid.png" width="100%" alt="swiss-grid 瑞士网格风预览">
      </a><br>
      <b>04 · 瑞士网格风</b> (<code>swiss-grid</code>)<br>
      <sub>30mm 左标题索引列 + 瑞士朱红｜架构、设计、咨询、硬件</sub><br>
      <a href="./examples/swiss-grid-demo.html">示范 HTML</a> · <a href="./references/templates/swiss-grid.md">模板规范</a>
    </td>
    <td align="center" width="33.3%">
      <a href="./examples/ribbon-blue-demo.html">
        <img src="./assets/readme/demos/ribbon-blue.png" width="100%" alt="ribbon-blue 深蓝丝带风预览">
      </a><br>
      <b>05 · 深蓝丝带风</b> (<code>ribbon-blue</code>)<br>
      <sub>斜切深蓝丝带标签 + 虚线｜校招、社招、互联网/供应链/运营</sub><br>
      <a href="./examples/ribbon-blue-demo.html">示范 HTML</a> · <a href="./references/templates/ribbon-blue.md">模板规范</a>
    </td>
    <td align="center" width="33.3%">
      <a href="./examples/mono-terminal-demo.html">
        <img src="./assets/readme/demos/mono-terminal.png" width="100%" alt="mono-terminal 工程规格书风预览">
      </a><br>
      <b>06 · 工程规格书风</b> (<code>mono-terminal</code>)<br>
      <sub>自动编号 01 // + 技术栈规格条｜后端、算法、AI 工程、开源</sub><br>
      <a href="./examples/mono-terminal-demo.html">示范 HTML</a> · <a href="./references/templates/mono-terminal.md">模板规范</a>
    </td>
  </tr>
</table>

- **选型预判与预置 SVG 线框**：进入排版前，模型会自动结合你的年限、学历与目标岗位给出推荐模板及拆分建议，并展示预置版式 SVG 线框（`assets/templates/previews/*.svg`）供一键点选。
- **想自己扩展第 7 套模板？** 独立按需开发契约见 [references/templates/_authoring.md](references/templates/_authoring.md)（与日常写简历流程完全解耦，不占用主流程上下文）。

---

## 安装

### Antigravity / Codex / 支持 `~/.agents/skills` 的 Agent

```bash
mkdir -p ~/.agents/skills
cp -R 1meow-resume/. ~/.agents/skills/1meow-resume/
```

### Claude Code

```bash
mkdir -p ~/.claude/skills
cp -R 1meow-resume/. ~/.claude/skills/1meow-resume/
```

### 其他对话式 AI

上传 `SKILL.md`、`references/` 下的 Markdown 与 `assets/templates/` 下需要的模板 HTML，发送：

```text
请完整阅读 SKILL.md 和对应阶段的 references，按这套工作流帮我梳理经历、系统拔高、匹配 JD、生成可编辑简历。
```

---

## 快速使用示例

```text
这是我之前的简历，请帮我优化（没有 JD 先出通用版，有 JD 直接贴给我）
```

```text
这段工作我感觉自己当时只是配合做了一部分，其实全链路我都懂。帮我诊断低估点，按胜任力拔高重写，并告诉我面试怎么接住追问。
```

```text
帮我按这份 JD 做主轴匹配，并推荐最适合我的模板，顺便判断一下要不要把「关键项目」单独拆出来。
```

---

## 编辑、导出 PDF 与自检

- **编辑与头像**：浏览器打开生成的 `简历/<姓名>-<公司|通用版>.html`，点击文字直接改；勾选顶部「显示头像」后点击头像框上传并缩放裁剪，点「保存」写回单文件。
- **导出 PDF**：点顶部「打印 / 导出 PDF」→ 另存为 PDF → 纸张 **A4** → 边距「默认」→ **关闭页眉和页脚** → 需要纸面底色/深蓝边栏/报头底色时勾选「背景图形」。
- **交付门禁与仓库自检**：

```bash
python3 scripts/lint_bank.py 经历库.md
python3 scripts/check_resume.py --strict 简历/<姓名>-<公司|通用版>.html
```

## 许可

MIT。所有示例简历与模板中的人物、公司、学校、产品与数据均为脱敏虚构，仅作排版与工作流演示。

<sub>版本 0.8.0 · 2026-12-17</sub>
