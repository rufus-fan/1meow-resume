# 1meow-resume

版本 0.1.0 · 2026-11-29

把「经历库 → 岗位匹配 → 内容提炼 → 可编辑 HTML」做成一条可复用的中文简历工作流。

![1meow-resume 模板预览](assets/template-preview.png)

它不要求用户一次把所有经历讲完，也不把经历库当简历草稿。默认只深挖最近两段有代表性的工作；更早的经历先用已有资料，等 JD 对比后再决定要不要补。用户答不上来时，不让他“再想想”，而是按这类工作的标准路径给一版具体推测，让他确认或修正。

## 设计取向

面向中文简历场景，这套 skill 有六个明确取舍：

1. **经历库只存事实。** 字体、字号、间距、颜色、版式、模板、风格、JD、匹配矩阵、简历成句都不进库；呈现偏好单独放 `简历偏好.md`。
2. **中间必须有提炼。** 经历库到简历不是复制，而是选择、合并、结果化；提炼规范、正反例、容量估算，以及个人总结的“读者知识范围”原则，写在 `references/refinement.md`。
3. **默认只深挖最近两段。** 近期工作若太短、不具代表性，再往前取一段；更早的先用已有资料，JD 阶段发现高价值再做定向深挖。
4. **回答不够时先给结构化推测。** 按工作类型和标准路径补一版可修改的草稿，而不是把回忆成本推回给用户；数字不推测。
5. **只维护一套模板。** 采用定稿的 A4 版式，字体/字号/行距/边距全部固定；产出物保留编辑工具栏、可写回文件、打印一致。
6. **默认只有工作经历。** 项目写进对应的工作条目；个人项目放工作经历末尾并标注。交付后再问要不要拆“项目经历 / 个人项目 / 实习经历”。

## 写作硬约束

- **加粗 ≤8 处**（按含加粗的要点计，同一要点内多处加粗算 1 次）；只标最重要的业务成果或与目标 JD 强相关的内容，过程、工具名、职责描述不加粗。
- **页数**：0–3 年 / 应届原则上 1 页；5 年以上不超过 2 页；3–5 年 1 页优先。上限不是目标。
- **早期经历**：一家早期公司不超过 3 条，只留最核心事项；重点篇幅给最近两段。

## 工作流

```text
盘点已有材料
  → 建/清理经历库（只放事实）
  → 默认深挖最近两段（回答不够 → 结构化推测）
  → 有 JD：拆解 + 要求—证据矩阵 + 必要时定向深挖
  → 提炼内容（选 / 并 / 提 / 证 / 压）
  → 套唯一模板生成可编辑 HTML
  → 检查编辑与打印
  → 交付前梳理（Grooming）+ 交付后问“要不要拆项目经历”
  → 回写经历库/偏好
```

没有 JD 时，分两种情况：

- 用户只要盘点：完成经历库就停，明确说“库已可用，等有 JD 再做定向版本”；
- 用户要一份能用的简历：用经历库 + 偏好生成通用版 `基础简历.html`，标注“通用版，未按 JD 定制”；有 JD 后再做定向版。

## 文件结构

```text
1meow-resume/
├── SKILL.md                      # 入口：工作流、红线、参考索引
├── README.md
├── LICENSE
├── agents/openai.yaml
├── assets/
│   ├── resume-template.html      # 唯一模板：版式 + 编辑工具栏 + 打印逻辑
│   └── template-preview.png      # README 预览图（虚构示例）
├── references/
│   ├── workspace.md              # 文件职责、旧库迁移、更新规则
│   ├── evidence-bank.md          # 经历库结构、纯净规则、更新分类
│   ├── deep-dive.md              # 最近两段、提问与停止、关键事件
│   ├── structured-inference.md   # 回答不足时的结构化推测
│   ├── jd-matching.md            # JD 拆解、证据矩阵、定向深挖
│   ├── refinement.md             # 从事实到简历的提炼规范
│   ├── resume-structure.md       # 默认单板块与拆分规则
│   ├── html-output.md            # 模板用法、编辑功能、打印检查
│   └── delivery.md               # Grooming、交付问题、回写
├── scripts/
│   ├── lint_bank.py              # 经历库纯净度检查
│   └── check_resume.py           # 简历 HTML 结构检查
├── tests/
│   └── template.test.cjs         # 模板结构/脚本/隐私占位检查
└── evals/
    └── evals.json                # 试跑提示与预期
```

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

上传：

- `SKILL.md`
- `references/` 下的全部 Markdown
- `assets/resume-template.html`（需要生成 HTML 时）

然后说：

```text
请完整阅读 SKILL.md 和 references，按这套工作流帮我梳理经历、匹配 JD、生成可编辑简历。
```

`README.md`、`LICENSE`、`tests/`、`evals/` 不是运行必需；`scripts/` 有 Python 时建议保留。

## 使用示例

```text
我有 5 段工作经历，最近两段想重点聊，其他先不展开。帮我建经历库，然后按这份 JD 改简历：<JD>
```

```text
这段工作我记不太清了，只记得大概做了什么。你先按你的理解帮我理一版，我改不对的地方。
```

```text
这是我现在的简历和经历库，帮我检查一下库里有没有混进字体、格式、JD 之类不该放的内容。
```

```text
简历先按工作经历写，不要拆项目经历。等我看完再说。
```

## 模板

预览为虚构示例，实际页数由内容决定。`assets/resume-template.html` 是定稿版式，带：

- A4 单栏、纸色 `#FAF7F2`、宋体标题 + 苹方正文；
- 字体/字号/行距/边距固定；
- 工具栏：保存、下载 HTML、打印/导出 PDF、撤销/重做、黑/蓝改色、加粗、斜体、降一级/升一级、适合宽度；
- 点击文字直接编辑；粘贴只保留文字；
- 数字与单位不换行；
- 打印时隐藏工具栏，按 A4 输出。

生成时只替换文字内容，不改模板外壳（CSS、工具栏、脚本）；内容块可按需增删。页数由内容决定，1 页最好，2 页对 5 年以上也正常；不要为了压页数改字号/行距/边距。

模板里的照片是内嵌占位图；生成时替换为用户照片，或删掉 `<img>`。

## 检查脚本

```bash
SKILL_DIR=~/.agents/skills/1meow-resume   # 或本仓库目录
WORK_DIR=~/project/resume                # 用户工作目录

# 经历库是否混入版式/偏好/JD/简历成句
python3 "$SKILL_DIR/scripts/lint_bank.py" "$WORK_DIR/经历库.md"

# 简历 HTML 是否保留模板结构、工具栏、A4 打印、可编辑块、加粗 ≤8、早期公司 ≤3 条
python3 "$SKILL_DIR/scripts/check_resume.py" "$WORK_DIR/简历/张三-示例科技.html"

# 交付前严格复查：模板示例残留/占位照片/未替换标题直接失败
python3 "$SKILL_DIR/scripts/check_resume.py" --strict "$WORK_DIR/简历/张三-示例科技.html"

# 模板自身是否完整（Node.js）
node "$SKILL_DIR/tests/template.test.cjs"
```

脚本只做结构检查，不能替代浏览器里的打印预览。

## 隐私

- 模板里的姓名、公司、电话、邮箱、经历全部是虚构的；
- README、示例、测试、evals 不使用真实用户的身份、公司、数字或可识别经历组合；
- 真实用户的经历库和简历只留在用户自己的工作目录，不写进 skill 文件；
- 发布时只发布 `1meow-resume/` 目录，父目录的 `经历库.md`、`简历/`、`JD-*.md`、PDF 不要进仓库；
- 模板会把未保存的修改暂存在本浏览器 `localStorage`；共用电脑交付后点“放弃这些修改”或清除站点数据。

## 许可

MIT。可自由使用、修改和分发；再分发时保留 [LICENSE](LICENSE) 中的版权声明与许可文本。
