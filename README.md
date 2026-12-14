<p align="center">
  <img src="./assets/readme/hero.svg" width="100%" alt="1meow-resume：把零散经历整理成一份可投递的中文简历的 Agent Skill">
</p>

一个中文简历 Agent Skill。流程：

`经历库 → 深挖最近两段 → JD 匹配 → 提炼 → 可编辑 HTML`

## 它做什么

- **开工先问 JD。** 没有 JD 就出通用版并标明，不假装是定制版；有 JD 才做匹配。
- **只深挖最近两段。** 更早的经历先用已有资料，等 JD 对比后再决定要不要补。
- **深挖是一段一轮的面试官式提问。** 一次只问一段经历，答完先归档、再判断够不够，不够再追问；不把两段问题和三项确认一次发完。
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

支持三套版式，按用户明确指定、简历偏好、默认经典版的顺序选择。经典纸色 classic 沿用原版，商务单栏 business 适合网申和综合投递，时间轴 timeline 将岗位单列，适合突出晋升和职责变化。仅换版时复用原文，无需重新访谈。

在 skill 根目录运行 `python3 scripts/render_layout.py --layout business 简历/姓名-商务.html`，再填入真实内容。已有同系列 HTML 时加 `--source 原简历.html` 保留标题及正文。换版另存新文件，照片沿用输出目录下的 assets/photo.jpg。用户要对比时分别生成两份。无 Python 时复制 assets/resume-template.html，将对应 assets/layouts/<版式英文名>.css 追加到 </style> 前，classic 无需追加。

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

产出在 `简历/<姓名>-<公司>.html`，用浏览器打开就能改文字、导出 PDF。首次交付后会确认三件事：项目经历是否单独拆、是否放照片、目标岗位是否写进标题。

## 照片

- 放在简历同级的 `assets/photo.jpg`
- 比例 **5:6**，建议 600 × 720 px 以上
- 没有照片不用管：图片缺失时页面会自动隐藏头像

## 许可

MIT。示例与模板里的身份均为虚构。

<sub>版本 0.5.1 · 2026-12-08</sub>
