# 1meow-resume

版本 0.4.2 · 2026-11-30

一个中文简历 Agent Skill：把「经历库 → 岗位匹配 → 内容提炼 → 可编辑 HTML」串成一条可复用的工作流。

![1meow-resume 模板预览](assets/template-preview.png)

## 它做什么

- 只深挖最近两段有代表性的经历；更早的先用已有资料，等 JD 对比后再决定要不要补。
- 回答不上来时，按这类工作的标准路径给一版可修改的推测，而不是让你“再想想”。
- 有 JD 时先做要求—证据匹配，再决定强调、压缩和删减。
- 产出一份可编辑、打印一致的 A4 HTML 简历；个人项目与实习固定单独成板块。

首次交付后，会让你确认三件事：项目经历是否单独拆、是否放照片、目标岗位是否写进标题。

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

上传 `SKILL.md`、`references/` 下的全部 Markdown、`assets/resume-template.html`，然后说：

```text
请完整阅读 SKILL.md 和 references，按这套工作流帮我梳理经历、匹配 JD、生成可编辑简历。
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

产出在 `简历/<姓名>-<公司>.html`，用浏览器打开就能改文字、导出 PDF。

## 照片

- 和简历 HTML 放在同一个文件夹，文件名 `photo.jpg`
- 比例 **5:6**，建议 600 × 720 px 以上
- 没有照片不用管：图片缺失时页面会自动隐藏头像

## 许可

MIT。示例与模板里的身份均为虚构。
