<p align="center">
  <img src="./assets/readme/hero.svg" width="100%" alt="1meow-resume：把零散经历整理成一份可投递的中文简历的 Agent Skill">
</p>

一个中文简历 Agent Skill。流程：

`经历库 → 评估岗位胜任证据 → 按需深挖 → 提炼 → 可编辑 HTML`

## 它做什么

- **先整理入库。** 旧简历及口述经历由模型全量整理，后续补充自动合并，无需逐条确认。JD 可选。
- **主动评估。** 结合目标岗位识别胜任证据、遗漏和被低估的贡献，优先增强最有价值的经历。
- **按需深挖。** 有依据就直接提炼，只问会改变判断的关键问题。

- **答不上来先给一版可改的选项。** 按这类工作的标准路径补出可勾选/可改一句的推测，不是一整段代写；你只改不对的地方。
- **有 JD 先做匹配。** 拆必须项和加分项，建要求—证据矩阵，再决定强调、压缩、删减。
- **产出可编辑的 A4 HTML。** 点文字就能改，打印和导出一致；个人项目和实习固定单独成板块。

规则细节在 [SKILL.md](SKILL.md) 和 [references/](references/)。

## 安装

### DeepSeek Harness / 支持用户级 skill 的 Agent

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

上传 `assets/layouts/`、`SKILL.md`、`references/` 下的全部 Markdown、`assets/resume-template.html`，然后说：

```text
请完整阅读 SKILL.md 和 references，按这套工作流帮我梳理经历、匹配 JD、生成可编辑简历。
```

## 简历版式

仅保留三套版式。按用户指定、简历偏好、默认 v0 的顺序选择。换版以最近保存的内容为依据，按新版式重新提炼并另存，保留原稿。明确要求保留原文时只调整排版。

**原版 v0** 是“最初的模板”，直接使用 assets/resume-template.html 的米色纸面、宋体标题、右侧照片、双线报头和横杠条目。

**深蓝商务双栏 navy** 用深蓝通栏、圆形照片和白底正文。左栏放姓名、联系信息、教育和技能，右栏优先呈现职业概述与经历。可把简短成果、证书或作品链接独立放在侧栏，长案例放正文。打印时打开背景图形。

**苹果风 apple** 用浅灰报头、左置圆形照片、蓝色岗位和细分隔线。可在姓名下写目标岗位，配合短概述与产品案例。无照片时自动收起照片位。

由模型按需求生成独立 HTML，共用编辑、撤销、保存、照片和打印功能。每版可以独立规划板块名称、顺序、数量和内容密度。无需一键切换。可在 .who 内姓名之后添加 `<div class="target edit" contenteditable="true">产品经理</div>`。双栏可用 `<section class="sec" data-column="side">` 或 `data-column="main"` 指定任意板块归属，未指定的自定义板块默认放正文。

所有版式的报头优先展示“电话：13800000000”“邮箱：name@example.com”，再放个人网站或作品集，随后放其他个人信息。现居地可省略，仅在有助于判断到岗地点或用户要求时放在报头信息末尾，如“现居：杭州”。每项都要有可见标签。作品链接标“作品集”，不要猜测网址用途。删除空字段。标题、经历、项目和时间轴前不加装饰性序号，保留真实日期、业绩、型号和名称中的数字。

在 Skill 根目录执行以下命令，省略 `--source 原简历.html` 可从示例开始。先填完标准 HTML 的所有板块，再用生成器换版，确保新增板块进入正确的栏。换版另存，照片沿用输出目录下的 assets/photo.jpg。无 Python 时直接复制原版。苹果风和深蓝双栏追加对应 CSS，双栏将报头和侧栏板块放入 aside.rail。

```sh
python3 scripts/render_layout.py --layout v0 --source 原简历.html 简历/姓名-v0.html
python3 scripts/render_layout.py --layout navy --source 原简历.html 简历/姓名-深蓝双栏.html
python3 scripts/render_layout.py --layout apple --source 原简历.html 简历/姓名-苹果风.html
```

## 使用

```text
我有 5 段工作经历，最近两段想重点聊，其他先不展开。帮我建经历库，然后按这份 JD 改简历：<JD>
```

```text
这段工作我记不太清了，只记得大概做了什么。你先按你的理解帮我理一版，我改不对的地方。
```

```text
简历先按工作经历写，项目经历不要单独拆。等我看完再说。
```

产出在 `简历/<姓名>-<公司>.html`，用浏览器打开就能改文字、导出 PDF。可按需调整项目经历是否单独拆、是否放照片、目标岗位是否写进标题。

## 照片

- 放在简历同级的 `assets/photo.jpg`
- 比例 **5:6**，建议 600 × 720 px 以上
- 没有照片不用管：图片缺失时页面会自动隐藏头像

## 许可

MIT。示例与模板里的身份均为虚构。

<sub>版本 0.5.1 · 2026-12-08</sub>
