// NODE_PATH 指向含 playwright-core 的 node_modules，可用 CHROME 指定浏览器。
const {chromium}=require('playwright-core');
const assert=require('node:assert/strict');
const fs=require('node:fs');
const path=require('node:path');
const {pathToFileURL}=require('node:url');
(async()=>{
  const browser=await chromium.launch({executablePath:process.env.CHROME||'/Applications/Google Chrome.app/Contents/MacOS/Google Chrome'});
  try{
    for(const dir of ['assets/templates','examples']){
      const root=path.join(__dirname,'..',dir);
      for(const file of fs.readdirSync(root).filter(f=>f.endsWith('.html'))){
        const page=await browser.newPage();
        const errors=[];
        page.on('pageerror',e=>errors.push(e.message));
        await page.goto(pathToFileURL(path.join(root,file)).href);
        const fields=page.locator('.contact .field');
        const check=async()=>{
          await page.evaluate(()=>document.fonts.ready.then(()=>new Promise(resolve=>requestAnimationFrame(()=>requestAnimationFrame(()=>resolve(true))))));
          const issues=await page.evaluate(()=>{
            const issues=[];
            for(const row of document.querySelectorAll('.contact-row')){
              const box=row.getBoundingClientRect();
              const lines=new Map();
              for(const el of row.children){
                if(el.hidden||getComputedStyle(el).visibility==='hidden'||!el.textContent.trim())continue;
                const r=el.getBoundingClientRect();
                if(r.left<box.left-0.5||r.right>box.right+0.5)issues.push('overflow');
                const range=document.createRange();
                range.selectNodeContents(el);
                if(new Set([...range.getClientRects()].map(r=>Math.round(r.top))).size>1)issues.push('split');
                const line=[...lines.keys()].find(y=>y>=r.top&&y<=r.bottom)??(r.top+r.bottom)/2;
                const sep=el.classList.contains('sep');
                if(sep&&el.textContent!==' ｜ ')issues.push('separator');
                lines.set(line,(lines.get(line)||'')+(sep?'s':'f'));
              }
              for(const line of lines.values())if(!/^f(sf)*$/.test(line))issues.push(line);
            }
            return issues;
          });
          assert.deepEqual([...errors,...issues],[],file);
        };
        await check();
        await fields.nth(0).fill('电话 +86 138 0000 0000');
        await fields.nth(1).fill('邮箱 sample.contact+team@engineering.example.org');
        if(dir==='assets/templates')await fields.nth(2).fill('主页 https://portfolio.example.org/projects/product-design');
        await check();
        assert.equal(await fields.nth(1).textContent(),'邮箱 sample.contact+team@engineering.example.org');
        if(dir==='assets/templates'&&!file.includes('business-blue'))
          assert.ok(await page.locator('.sep.new-line').count(),file);
        const [download]=await Promise.all([page.waitForEvent('download'),page.click('#btnDownload')]);
        const saved=fs.readFileSync(await download.path(),'utf8');
        assert.doesNotMatch(saved,/<span class="field[^>]*style="[^"]*font-size|class="sep new-line"/);
        await page.goto('about:blank');
        await page.setContent(saved);
        await check();
        assert.equal(await fields.nth(1).textContent(),'邮箱 sample.contact+team@engineering.example.org');
        await page.setViewportSize({width:390,height:844});
        await check();
        await page.setViewportSize({width:794,height:1123});
        await page.emulateMedia({media:'print'});
        await check();
        const pdf=await page.pdf({format:'A4',preferCSSPageSize:true,printBackground:true});
        assert.ok(pdf.length>10000);
        await check();
        if(!file.includes('business-blue')){
          await fields.nth(1).fill('');
          await check();
        }
        await page.close();
        console.log('PASS',file);
      }
    }
  }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
