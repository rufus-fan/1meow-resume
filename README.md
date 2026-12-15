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

支持九套版式，按用户明确指定、简历偏好、默认经典版的顺序选择。经典纸色 classic 沿用原版，商务单栏 business 适合网申和综合投递，时间轴 timeline 将岗位单列，适合突出晋升和职责变化。仅换版时复用原文，无需重新访谈。

**深蓝商务双栏 navy** 用深蓝通栏、圆形照片和白底正文。左栏放姓名、联系信息、教育和技能，右栏优先呈现职业概述与经历。可把简短成果、证书或作品链接独立放在侧栏，长案例放正文。打印时打开背景图形。

**苹果风 apple** 用浅灰报头、左置圆形照片、蓝色岗位和细分隔线。可在姓名下写目标岗位，配合短概述与产品案例。无照片时自动收起照片位。

**最初的简约单栏 clean** 用白底、深青色标题和横线。姓名与目标岗位分列左右，经历按时间倒序，适合集中展示项目与结果。用户说“最初的模板”时选 clean，原有米色经典版仍为 classic。

由模型按需求生成独立 HTML，共用编辑、撤销、保存、照片和打印功能。每版可以独立规划板块名称、顺序、数量和内容密度。无需一键切换。可在 .who 内姓名之后添加 `<div class="target edit" contenteditable="true">产品经理</div>`。双栏可用 `<section class="sec" data-column="side">` 或 `data-column="main"` 指定任意板块归属，未指定的自定义板块默认放正文。

所有版式的报头优先展示“电话：13800000000”“邮箱：name@example.com”，再放个人网站或作品集，随后放其他个人信息。现居地可省略，仅在有助于判断到岗地点或用户要求时放在报头信息末尾，如“现居：杭州”。每项都要有可见标签。作品链接标“作品集”，不要猜测网址用途。删除空字段。标题、经历、项目和时间轴前不加装饰性序号，保留真实日期、业绩、型号和名称中的数字。

**手绘留白 doodle** 适合创意投递。使用 `--layout doodle`，真实照片旁的小人随照片自动显隐。个人总结放在首节，建议用两三句介绍产品成果和管理经验。

**成果前置 executive** 用于产品负责人、管理岗和 AI 产品岗。报头下加可编辑的目标岗位。将个人总结写成 2–3 个独立的 `<p><strong>关键结果</strong>行动和业务背景</p>`，每项只写一个案例。数字须有来源，缺少数字用具体交付物。工作经历保留时间与职责。只换版时保留原文。

**非对称双栏 swiss** 适合发给业务负责人阅读。左栏放报头、个人总结、教育和技能，右栏放工作、项目、实习。联系方式分行，左栏尽量在一页内结束。自动解析场景优先选单栏。

在 Skill 根目录执行以下命令，省略 `--source 原简历.html` 可从示例开始。先填完标准 HTML 的所有板块，再用生成器换版，确保新增板块进入正确的栏。换版另存，照片沿用输出目录下的 assets/photo.jpg。无 Python 时，executive 需用 div.brief 包裹个人总结并在闭合前放置 `<!--end-brief-->`，swiss 和 navy 需将报头和上述侧栏板块移入 aside.rail，在各板块原位置依次留 `<!--rail-0-->` 等不可见的定位注释。将对应 assets/layouts 下的 CSS 追加到 `</style>` 前，classic 无需追加。

```sh
python3 scripts/render_layout.py --layout navy --source 原简历.html 简历/姓名-深蓝双栏.html
python3 scripts/render_layout.py --layout apple --source 原简历.html 简历/姓名-苹果风.html
python3 scripts/render_layout.py --layout clean --source 原简历.html 简历/姓名-简约单栏.html
python3 scripts/render_layout.py --layout executive --source 原简历.html 简历/姓名-成果.html
python3 scripts/render_layout.py --layout swiss --source 原简历.html 简历/姓名-双栏.html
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

产出在 `简历/<姓名>-<公司>.html`，用浏览器打开就能改文字、导出 PDF。首次交付后会确认三件事：项目经历是否单独拆、是否放照片、目标岗位是否写进标题。

## 照片

- 放在简历同级的 `assets/photo.jpg`
- 比例 **5:6**，建议 600 × 720 px 以上
- 没有照片不用管：图片缺失时页面会自动隐藏头像

## 许可

MIT。示例与模板里的身份均为虚构。

<sub>版本 0.5.1 · 2026-12-08</sub>
