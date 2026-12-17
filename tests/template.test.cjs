// 模板自检：不依赖浏览器或第三方库，遍历 assets/templates/*.html。
// 用法：node tests/template.test.cjs
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');

const templatesDir = path.join(__dirname, '../assets/templates');
const files = fs.readdirSync(templatesDir).filter((f) => f.endsWith('.html')).sort();
assert.ok(files.length >= 3, `应至少包含 3 套模板，实际只有 ${files.length} 个`);

for (const name of files) {
  const file = path.join(templatesDir, name);
  const html = fs.readFileSync(file, 'utf8');
  const tag = `[${name}]`;

  // 1. 只有一个 main.page 且带模板标记
  const pages = html.match(/<main\b[^>]*class="[^"]*\bpage\b/g) || [];
  assert.equal(pages.length, 1, `${tag} 模板应只有一个 main.page`);
  const id = name.replace(/\.html$/, '');
  assert.ok(html.includes(`<!-- template: ${id} -->`), `${tag} 缺少 <!-- template: ${id} -->`);
  assert.ok(html.includes(`data-template="${id}"`), `${tag} 缺少 data-template="${id}"`);

  // 2. 工具栏控件齐全
  const ids = ['bar','btnSave','btnDownload','btnPrint','btnUndo','btnRedo','btnBold','btnItalic','btnIndent','btnOutdent','btnZoom','pageCount','status','btnDiscard'];
  for (const ctrl of ids) assert.ok(html.includes(`id="${ctrl}"`), `${tag} 缺少控件 #${ctrl}`);

  // 3. A4 与打印隐藏工具栏及分页参考线
  assert.match(html, /@page\s*\{[^}]*size\s*:\s*A4/i, `${tag} 缺少 @page A4`);
  assert.match(html, /@media\s+print\s*\{[\s\S]*?\.bar\s*\{[^}]*display\s*:\s*none/, `${tag} 打印时没有隐藏 .bar`);
  assert.ok(html.includes('background-image:none!important'), `${tag} 打印时应关闭屏幕分页参考线`);

  // 4. 可编辑块
  const editable = (html.match(/contenteditable="true"/g) || []).length;
  assert.ok(editable >= 5, `${tag} 可编辑块过少：${editable}`);

  // 5. 脚本可编译、没有外部脚本或样式表
  const script = html.match(/<script>([\s\S]*?)<\/script>/);
  assert.ok(script, `${tag} 找不到内联脚本`);
  new vm.Script(script[1]);
  assert.ok(script[1].includes('!/\\S/.test'), `${tag} 空壳清理正则应为 /\\S/`);
  assert.ok(!script[1].includes('/\\\\S/'), `${tag} 正则不应写成 /\\\\S/`);
  assert.ok(!/<script\b[^>]*\bsrc\s*=/.test(html), `${tag} 模板不应依赖外部脚本`);
  assert.ok(!/<link\b[^>]*rel="stylesheet"/.test(html), `${tag} 模板不应依赖外部样式表`);

  // 6. 条目使用 .story p，不用 ul/li
  assert.ok(!/<ul\b|<li\b/.test(html), `${tag} 条目不应使用 ul/li`);
  assert.ok(html.includes('class="story edit"'), `${tag} 缺少 .story 条目容器`);
  assert.ok(html.includes('b,strong{font-weight:600}'), `${tag} 样式应同时兼容 <b> 和 <strong>`);

  // 7. 照片只引用相对路径，不留内嵌占位图
  const photo = html.match(/<img\b[^>]*class="[^"]*\bphoto\b[^"]*"[^>]*>/);
  assert.ok(photo, `${tag} 缺少照片元素`);
  assert.match(photo[0], /src="assets\/photo\.jpg"/, `${tag} 模板照片应引用 assets/photo.jpg`);
  assert.ok(!/src="data:image\//.test(html), `${tag} 模板不应内嵌占位图`);

  // 8. 模板示例必须是虚构身份
  assert.ok(html.includes('林知远'), `${tag} 模板应使用虚构示例姓名`);
  assert.ok(html.includes('示例科技'), `${tag} 模板应使用虚构示例公司`);

  // 9. 照片缺失自动隐藏
  assert.ok(html.includes('.photo.no-photo'), `${tag} 缺少照片隐藏样式`);
  assert.ok(html.includes("classList.add('no-photo')"), `${tag} 缺少照片加载失败时隐藏逻辑`);
  assert.ok(html.includes("classList.remove('no-photo')"), `${tag} 缺少照片加载成功时恢复逻辑`);

  // 10. 空 ctx 不占位与加回按钮
  assert.ok(html.includes('.ctx:empty'), `${tag} 缺少空 ctx 的隐藏规则`);
  assert.ok(script[1].includes('dropEmptyCtx'), `${tag} 缺少空 ctx 清理函数`);
  assert.ok(script[1].includes("classList.contains('ctx')"), `${tag} 缺少清空 ctx 时的整行移除`);
  assert.ok(script[1].includes('.ctx-add'), `${tag} 缺少加回按钮`);
  assert.ok(html.includes('@media print{.ctx-add{display:none}}'), `${tag} 加回按钮不应打印`);
  assert.ok(script[1].includes('syncCtxAdders'), `${tag} 缺少按钮状态同步`);
}

console.log(`模板自检通过（共 ${files.length} 套：${files.join('、')}）：结构、工具栏、A4 打印、分页参考线、可编辑块、内联脚本、隐私示例、照片自动隐藏、空 ctx 清理均正常。`);
