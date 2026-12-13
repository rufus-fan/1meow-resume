// 模板自检：不依赖浏览器或第三方库。
// 用法：node tests/template.test.cjs
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');

const file = path.join(__dirname, '../assets/resume-template.html');
const html = fs.readFileSync(file, 'utf8');

// 1. 只有一个 main.page
const pages = html.match(/<main\b[^>]*class="[^"]*\bpage\b/g) || [];
assert.equal(pages.length, 1, '模板应只有一个 main.page');

// 2. 工具栏控件齐全
const ids = ['bar','btnSave','btnDownload','btnPrint','btnUndo','btnRedo','btnBold','btnItalic','btnIndent','btnOutdent','btnZoom','status','btnDiscard'];
for (const id of ids) assert.ok(html.includes(`id="${id}"`), `缺少控件 #${id}`);

// 3. A4 与打印隐藏工具栏
assert.match(html, /@page\s*\{[^}]*size\s*:\s*A4/i, '缺少 @page A4');
assert.match(html, /@media\s+print\s*\{[\s\S]*?\.bar\s*\{[^}]*display\s*:\s*none/, '打印时没有隐藏 .bar');

// 4. 可编辑块
const editable = (html.match(/contenteditable="true"/g) || []).length;
assert.ok(editable >= 5, `可编辑块过少：${editable}`);

// 5. 脚本可编译、没有外部脚本
const script = html.match(/<script>([\s\S]*?)<\/script>/);
assert.ok(script, '找不到内联脚本');
new vm.Script(script[1]);
assert.ok(script[1].includes('!/\\S/.test'), '空壳清理正则应为 /\\S/');
assert.ok(!script[1].includes('/\\\\S/'), '正则不应写成 /\\\\S/（会匹配反斜杠+S）');
assert.ok(!/<script\b[^>]*\bsrc\s*=/.test(html), '模板不应依赖外部脚本');
assert.ok(!/<link\b[^>]*rel="stylesheet"/.test(html), '模板不应依赖外部样式表');

// 6. 条目使用 .story p，不用 ul/li
assert.ok(!/<ul\b|<li\b/.test(html), '条目不应使用 ul/li');
assert.ok(html.includes('class="story edit"'), '缺少 .story 条目容器');

// 7. 照片只引用相对路径，模板里不留任何内嵌占位图
const photo = html.match(/<img\b[^>]*class="[^"]*\bphoto\b[^"]*"[^>]*>/);
assert.ok(photo, '缺少照片元素');
assert.match(photo[0], /src="assets\/photo\.jpg"/, '模板照片应引用 assets/photo.jpg');
assert.ok(!/src="data:image\//.test(html), '模板不应内嵌占位图');

// 8. 模板示例必须是虚构身份
assert.ok(html.includes('林知远'), '模板应使用虚构示例姓名');
assert.ok(html.includes('示例科技'), '模板应使用虚构示例公司');

// 9. 不出现外部脚本/样式依赖（防止把用户环境带进模板）
assert.ok(!/<link\b[^>]*href="https?:/.test(html), '模板不应引用外部样式');
assert.ok(!/<script\b[^>]*\bsrc="https?:/.test(html), '模板不应引用外部脚本');

// 10. 照片缺失自动隐藏
assert.ok(html.includes('.photo.no-photo'), '缺少照片隐藏样式');
assert.ok(html.includes("classList.add('no-photo')"), '缺少照片加载失败时隐藏的逻辑');
assert.ok(html.includes("classList.remove('no-photo')"), '缺少照片加载成功时恢复的逻辑');

// 11. 空的业务背景行（ctx）不占位：CSS 隐藏 + 脚本清理
assert.ok(html.includes('.ctx:empty'), '缺少空 ctx 的隐藏规则');
assert.ok(script[1].includes('dropEmptyCtx'), '缺少空 ctx 清理函数');
assert.ok(script[1].includes("classList.contains('ctx')"), '缺少清空 ctx 时的整行移除');
assert.ok(script[1].includes('.ctx-add'), '缺少加回业务背景行的按钮');
assert.ok(html.includes('@media print{.ctx-add{display:none}}'), '加回按钮不应打印');
assert.ok(script[1].includes('syncCtxAdders'), '缺少按钮状态同步');

console.log('模板自检通过：结构、工具栏、A4 打印、可编辑块、内联脚本、隐私示例、照片自动隐藏、空 ctx 清理均正常。');
