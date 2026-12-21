# 新增简历模板规范（开发者按需文档，日常写简历勿读）

> 本文档仅在**新增或重构简历模板**时读取，与日常简历生成主流程完全解耦，不占用日常对话上下文。

---

## 一、新增一套模板的标准交付清单（5 个必改落点）

新增模板 ID 为 `<id>`（推荐 kebab-case，如 `executive-serif`、`creative-grid`）时，必须同步完成以下 5 项，缺一不可：

| 序号 | 文件路径 | 必做内容 |
| --- | --- | --- |
| 1 | `assets/templates/<id>.html` | 自包含单文件 HTML 模板（含完整编辑工具栏、`#showPhoto` + `#cropper` 头像裁剪、A4 打印样式） |
| 2 | `assets/templates/previews/<id>.svg` | `viewBox="0 0 180 254"`（A4 比例）极简抽象 SVG 线框预览图 |
| 3 | `references/templates/<id>.md` | 模板专属内容规范（适用场景、槽位顺序、每行字数/容量预算、改写风格、DOM 契约） |
| 4 | `references/templates/_index.md` | 在路由表登记适用/不适用场景、色板与预置线框路径 |
| 5 | `scripts/check_resume.py` | 将 `<id>` 加入 `KNOWN_TEMPLATES`（若版式为多栏，同步检查 `order_scope` 逻辑） |

---

## 二、HTML 模板壳契约（`assets/templates/<id>.html`）

为保证换模板、编辑交互、导出 PDF 与校验脚本完全一致，新模板必须遵守以下契约：

### 1. 头部与根容器
- 文件顶部注释写明 `<!-- template: <id> -->`；
- `<title>` 固定为 `简历模板 · 1meow-resume`（供校验脚本识别是否替换）；
- 根容器唯一：`<main class="page" data-template="<id>" data-ctx-label="<背景行标签>">`（如 `业务背景` 或 `技术栈与规模`）；
- **零外部依赖**：不得引入任何外部 `<script src>` 或 `<link rel="stylesheet">`；
- **干净纸面**：`.page` 不得添加屏幕分页灰线（`repeating-linear-gradient`），仅通过右上角 `#pageCount` 实时估算 A4 页数。

### 2. 必备工具栏与编辑器控件（`id` 不可改名）
必须完整保留以下控件与内联脚本逻辑（建议直接从 `classic-single.html` 拷贝工具栏与 `<script>`，仅按需调整配色变量与 `#addPhoto` 尺寸）：
- 顶部 `.bar`：`#btnSave`、`#showPhoto`（显示头像复选框）、`#btnDownload`、`#btnPrint`、`#btnUndo`、`#btnRedo`、`[data-color="ink"]`、`[data-color="blue"]`、`#btnBold`、`#btnItalic`、`#btnIndent`、`#btnOutdent`、`#btnZoom`、`#pageCount`、`#status`、`#btnDiscard`。
- 头像交互：
  - 报头/侧栏内保留 `<img class="photo" src="assets/photo.jpg" alt="个人照片">`；
  - `</main>` 后保留 `<dialog id="cropper">` 裁剪弹窗（500×600 Canvas + 缩放/水平/垂直滑块 + 选择图片/取消/应用）；
  - `#addPhoto` 虚线上传框的宽高必须与该模板 `.photo` 的尺寸严格一致（5:6 比例）。

### 3. 正文 DOM 契约
- 每个板块使用 `<section class="sec"><h2 class="sec-h">板块名</h2>…</section>`；
- 每段经历使用 `<article class="entry">`（不跨页短条目加 `.keep`）；
- 标题行：`<div class="head"><span class="org edit" contenteditable="true">公司<span class="role">职位</span></span><span class="when edit" contenteditable="true">YYYY.MM – 至今</span></div>`；
- 背景行（可选）：`<p class="ctx edit" contenteditable="true">业务背景：…</p>`；
- 要点列表：`<div class="story edit" contenteditable="true"><p>…</p></div>`（**严禁使用 `<ul>/<li>`**，支持 `.plain` 无横杠与 `.sub` 二级缩进）；
- 示例占位身份统一沿用 `林知远 / 示例科技 / 示例网络 / 示例大学 / 13800000000 / lin.zhiyuan@example.com`，以便 `check_resume.py --strict` 自动拦截未替换残留。

### 4. 打印 CSS 契约
- 必须包含 `@page{size:A4;margin:0}`；
- `@media print` 必须隐藏 `.bar`、`#addPhoto`、`#cropper`、`.ctx-add`、`.photo.no-photo`；
- 设置 `html,body{-webkit-print-color-adjust:economy;print-color-adjust:economy}`，让纸面底色交由浏览器的「背景图形」开关控制。

---

## 三、预置 SVG 线框规范（`assets/templates/previews/<id>.svg`）

- 画布尺寸固定：`viewBox="0 0 180 254" width="180" height="254"`（A4 比例）；
- 仅使用基础矢量元素（`<rect>`、`<circle>`、`<line>`、`<path>`），**不写真实文字**，体积控制在 2–4KB 以内；
- 必须忠实还原该模板的 **3 个视觉识别特征**：
  1. 纸面/侧栏真实底色（如 `#FAF7F2` vs `#FFFFFF` + `#F4F6F9`）；
  2. 报头与分栏骨架（单栏/双栏/头像位/分隔线粗细）；
  3. 强调色块（用该模板的 `--blue` 或主强调色标出 3–4 处数据/成果高亮条）。

---

## 四、模板专属内容规范（`references/templates/<id>.md`）

每份规范控制在 40–50 行以内（保持轻量化，被主流程按需读取时不膨胀上下文），固定包含 5 节：
1. **定位与适用场景**（含不适用场景）；
2. **版面槽位与顺序**（含学历前置位与可选 `关键项目` 位）；
3. **容量与行长预算**（实测字号、行高、每行汉字数、单条字数建议、单页容量、正文加粗仅统计，按层次扫读复核）；
4. **内容风格与改写规则**（句式偏好、背景行写法、语言风格）；
5. **DOM 标记契约**（`data-template`、`data-ctx-label` 与特殊容器类名）。

---

## 五、验收门禁（新增后必跑）

1. 运行结构检查（普通模式，确认 0 fail，仅剩预期的 3 条示例占位提醒）：
   ```bash
   python3 scripts/check_resume.py assets/templates/<id>.html
   ```
2. 浏览器实测 checklist：
   - 点击正文可编辑、粘贴自动清洗格式、`Tab / Shift+Tab` 切换三级段落正常；
   - 勾选「显示头像」原位出现虚线上传框，上传/缩放/平移/应用后高清内嵌，取消勾选后隐藏；
   - 导出 PDF（A4、默认边距、关页眉页脚）无工具栏、无占位框、无多余线条，勾选/取消「背景图形」纸色切换正常。

**报头排版**　同行报头字段之间只用 ` ｜ `（U+0020、U+FF5C、U+0020），行首行尾不留分隔符。电话、邮箱、网址连同标签整项移行，禁止拆域名、截断或越界。 保留[生成规范](../html-output.md)中的字段结构与自动换行脚本。
