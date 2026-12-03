const assert = require("node:assert/strict");
const {chromium} = require("playwright");
const base = new URL(process.env.SITE_PREVIEW);
const article = "2026/12/01/idealens-from-connections-to-evidence/";
const fullImage = 'https://cdn.omegaxyz.com/test/figure.png';
const svg = {contentType:"image/svg+xml",body:'<svg xmlns="http://www.w3.org/2000/svg" width="1800" height="900"><rect width="1800" height="900" fill="teal"/></svg>'};
async function check(browser, lang, width) {
  const p = await browser.newPage({viewport:{width,height:820}, hasTouch:width<600, locale:lang, reducedMotion:"reduce",
    colorScheme:lang === "en" ? "dark" : "light"});
  const go = path => p.goto(new URL(lang + "/" + path,base).href,{waitUntil:"domcontentloaded"});
  let originals = 0;
  try {
    await p.route("**/*", async r => {
      const u = new URL(r.request().url());
      if (u.href === fullImage) return ++originals === 1 ? r.abort() : r.fulfill(svg);
      if (u.pathname.endsWith("/idevtools-iphone-console.webp"))
        return r.fulfill({...svg,body:svg.body.replace('width="1800" height="900"', 'width="480" height="1200"')});
      if (u.origin !== base.origin) return r.request().resourceType() === "image" ? r.fulfill(svg) : r.abort();
      if (!u.pathname.endsWith(article)) return r.continue();
      const res = await r.fetch();
      const fixture = '<a id="thumb" href="'+fullImage+'"><img src="'+fullImage.replace(".png","-300x200.png")+'" alt="Diagram"></a>' +
        '<a id="web-link" href="https://example.org/page"><img src="'+fullImage+'-preview.png"></a>' +
        '<a id="download" download href="'+fullImage+'"><img src="'+fullImage.replace(".png","-300x200.png")+'"></a>' +
        '<a id="different" href="https://example.org/other.png"><img src="'+fullImage+'-preview.png"></a>';
      return r.fulfill({response:res,body:(await res.text()).replace(/(<div class="article-content"[^>]*>)/, "$1"+fixture)});
    });
    await go("search/?q=IdeaLens");
    const shortcut=p.locator(".product-shortcut"), input=p.locator(".search-box input");
    const catalog=await p.locator("template[data-product-name]").evaluateAll(ts=>ts.map(t=>t.dataset.productName));
    const normalize=name=>name.normalize("NFKC").toLowerCase().replace(/[\s-]+/g,"");
    const hits=q=>catalog.filter(name=>normalize(name)===normalize(q) || (normalize(q).length>=2 && normalize(name).includes(normalize(q)))).length;
    await shortcut.first().waitFor();
    const results=p.locator(".search-entry, .search-term"), counts=p.locator("[data-search-kind] [data-count]");
    const ordinary=await results.evaluateAll(as=>as.map(a=>a.getAttribute("href")));
    assert.ok(ordinary.includes("/"+lang+"/"+article));
    const before=await counts.allTextContents();
    assert.equal(Number(before[0]), before.slice(1).reduce((s,n)=>s+Number(n),0));
    assert.equal(await p.locator('[data-search-kind="product"] [data-count]').innerText(),String(hits("IdeaLens")));
    assert.equal(await shortcut.first().locator("a").first().getAttribute("href"),"https://idea.acemap.cn/");
    assert.equal(await shortcut.first().locator("a").last().getAttribute("href"),"/"+lang+"/"+article);
    await shortcut.first().scrollIntoViewIfNeeded();
    assert.ok(await shortcut.first().locator(".product-actions a").evaluateAll((as,touch)=>as.every(a=>{
      const s=getComputedStyle(a), r=a.getBoundingClientRect();
      const compact = r.height<=26 && parseFloat(s.fontSize)<=parseFloat(getComputedStyle(document.documentElement).fontSize)*.76 &&
        parseFloat(s.borderRadius)>=5 && parseFloat(s.paddingLeft)>=8;
      const cx=r.left+r.width/2, cy=r.top+r.height/2;
      return compact && (!touch || [-21,21].every(d=>a.contains(document.elementFromPoint(cx,cy+d))));
    }),width<600),"Product actions should look compact and retain a full touch target");
    await p.locator('[data-search-kind="post"]').click();
    assert.equal(await shortcut.count(),0);
    assert.deepEqual(await counts.allTextContents(),before);
    await p.locator('[data-search-kind="product"]').click();
    assert.equal(await shortcut.count(),Math.min(12,hits("IdeaLens")));
    assert.equal(await results.count(),0);
    assert.ok((await p.locator(".search-feedback").innerText()).includes(String(hits("IdeaLens"))));
    await input.fill("de");
    const matchedProducts=await p.locator("template[data-product-name]").evaluateAll(ts=>
      ts.filter(t=>t.dataset.productName.toLowerCase().includes("de")).length);
    assert.ok(matchedProducts>1);
    assert.equal(await shortcut.count(),Math.min(12,matchedProducts));
    assert.equal(Number(await counts.last().innerText()),matchedProducts);
    const partialCounts=(await counts.allTextContents()).map(Number);
    assert.equal(partialCounts[0],partialCounts.slice(1).reduce((s,n)=>s+n,0));
    await input.fill("IdeaLens");
    await p.locator('[data-search-kind="all"]').click();
    assert.deepEqual(await results.evaluateAll(as=>as.map(a=>a.getAttribute("href"))),ordinary);
    for (const term of ["IOS","deep","DeepReport demo","deep report","lens","dEvTo","menu-b","iDevTools","Civ Globe","Menu Bar","acemap",""]) {
      await input.fill(term);
      assert.equal(Number(await counts.last().innerText()),hits(term),term);
      if (term==="acemap") {
        assert.equal(await shortcut.first().locator("a").count(),1);
        assert.equal(await shortcut.first().locator("a").getAttribute("href"),"https://acemap.info/");
      }
      if (term==="deep report") assert.equal(await shortcut.locator("a").first().getAttribute("href"),"https://idea.acemap.cn/#/original-home");
      if (term==="Menu Bar") assert.ok((await shortcut.locator("a").first().getAttribute("href")).startsWith("https://apps.apple.com/"+(lang==="zh"?"cn":"us")+"/"));
    }
    const snapshot = async q => {
      await input.fill(q);
      return {
        counts: await counts.allTextContents(),
        links: await p.locator("[data-search-results] a").evaluateAll(as=>as.map(a=>a.getAttribute("href"))),
        marks: await p.locator("[data-search-results] mark").allTextContents()
      };
    };
    for (const variants of [
      ["Menu Bar","menubar","MENU   BAR","menu-bar"],
      ["menu b","menub","menu-b"],
      lang === "zh" ? ["Menu Bar 隐私","menubar 隐私"] : ["Menu Bar privacy","menubar privacy"],
      ["Machine Learning","machinelearning","machine-learning"]
    ]) {
      const expected = await snapshot(variants[0]);
      assert.ok(expected.links.length, variants[0]);
      if (variants[0] === "Menu Bar") {
        assert.ok(expected.links.some(url=>url.includes("/menu-bar-privacy/")));
        assert.ok(expected.marks.some(text=>/^menu bar$/i.test(text)));
      }
      for (const q of variants.slice(1)) assert.deepEqual(await snapshot(q),expected,q);
    }
    await go("");
    await input.fill("menubar");
    await shortcut.first().waitFor();
    const joined = await snapshot("menubar");
    assert.deepEqual(await snapshot("Menu Bar"), joined);
    assert.ok(joined.links.some(url=>url.includes("/menu-bar-privacy/")));
    await input.fill("IdeaLens");
    await shortcut.first().waitFor();
    await input.press("Enter");
    await p.waitForURL(u=>u.pathname==="/"+lang+"/search/" && u.searchParams.get("q")==="IdeaLens");
    await shortcut.first().waitFor();
    await go(article);
    const thumb=p.locator("#thumb");
    await p.locator('#thumb[aria-haspopup="dialog"]').waitFor();
    assert.equal(await p.locator('.article-content a[aria-haspopup="dialog"][href$="concept-graph.webp"]').count(),1);
    assert.equal(await p.locator('#web-link[aria-haspopup], #download[aria-haspopup], #different[aria-haspopup]').count(),0);
    assert.equal(originals,0,"full size must not be fetched before opening");
    // A modified click must retain the native action; cancel it only in the test, after the reader handler.
    assert.equal(await thumb.evaluate(el=>{
      let intercepted;
      document.addEventListener("click",e=>{intercepted=e.defaultPrevented;e.preventDefault();},{once:true});
      el.dispatchEvent(new MouseEvent("click",{bubbles:true,cancelable:true,ctrlKey:true}));return intercepted;
    }),false);
    await thumb.focus();
    const top=await p.evaluate(()=>scrollY);
    await p.keyboard.press("Enter");
    const dialog=p.locator(".shot-dialog[open]");
    await dialog.locator('[data-state="failed"]').waitFor();
    assert.equal(await dialog.locator(".shot-original").getAttribute("href"),fullImage);
    await dialog.locator(".shot-retry").click();
    await dialog.locator('[data-state="ready"]').waitFor();
    await dialog.locator(".shot-zoom").click();
    assert.equal(await dialog.locator(".shot-zoom").getAttribute("aria-pressed"),"true");
    assert.ok(await dialog.locator(".shot-canvas").evaluate(el=>el.scrollWidth>el.clientWidth));
    await p.keyboard.press("Escape");
    await dialog.waitFor({state:"hidden"});
    assert.ok(await thumb.evaluate(el=>document.activeElement===el));
    assert.ok(Math.abs(await p.evaluate(()=>scrollY)-top)<2);
    await go("2026/06/25/idevtools-safari-devtools-ipad/");
    const plain = p.locator('.article-content img[aria-haspopup="dialog"]');
    await plain.first().waitFor();
    assert.equal(await plain.count(),3);
    const shot=plain.first(), rect=await shot.boundingBox();
    await shot.click({position:{x:rect.width*.7,y:rect.height*.45}});
    await dialog.locator('[data-state="ready"]').waitFor();
    assert.equal(await dialog.locator(".shot-zoom").getAttribute("aria-pressed"),"false");
    assert.ok(await dialog.locator(".shot-canvas").evaluate(el=>{
      const i=el.querySelector("img");
      return Math.abs(el.clientHeight-el.clientWidth*i.naturalHeight/i.naturalWidth)<2 &&
        el.scrollWidth===el.clientWidth && el.scrollHeight===el.clientHeight;
    }), "First click fits the whole image and the frame follows its aspect ratio");
    await dialog.locator(".shot-close").click();
    await shot.focus();
    await shot.press("Enter");
    assert.equal(await dialog.locator(".shot-zoom").getAttribute("aria-pressed"),"false");
    await dialog.locator('[data-state="ready"]').waitFor();
    const fit=dialog.locator(".shot-canvas img"), bounds=await fit.boundingBox(), pointerX=bounds.x+bounds.width*.6;
    await fit.click({position:{x:bounds.width*.6,y:bounds.height*.5}});
    assert.ok(await dialog.locator(".shot-canvas").evaluate((el,x)=>{
      const r=el.querySelector("img").getBoundingClientRect();
      return Math.abs(r.left+r.width*.6-x)<8;
    },pointerX), "Zooming inside the viewer should preserve the point under the pointer");
    await dialog.evaluate(d=>d.addEventListener("close",()=>{ d.dataset.testClosed="true"; },{once:true}));
    await p.keyboard.press("Escape");
    await p.locator(".shot-dialog[data-test-closed]").waitFor({state:"attached"});
    await plain.last().evaluate(async i=>{ i.scrollIntoView({block:"center"}); await i.decode(); });
    await plain.last().click();
    await dialog.locator('[data-state="ready"]').waitFor();
    assert.equal(await dialog.locator(".shot-zoom").getAttribute("aria-pressed"),"false");
    assert.ok(await dialog.evaluate(d=>{
      const i=d.querySelector(".shot-canvas img"),frame=d.querySelector(".shot-frame").getBoundingClientRect();
      const bar=d.querySelector("header");
      return i.naturalHeight>i.naturalWidth && Math.abs(frame.height-frame.width*i.naturalHeight/i.naturalWidth)<2 &&
        bar.getBoundingClientRect().bottom<=frame.top+1 && getComputedStyle(bar).backdropFilter.includes("blur");
    }),"A portrait's frame must hug the entire image without the glass toolbar covering it");
    await p.keyboard.press("Escape");
    console.log(lang, "product shortcuts, search totals, original-image fallback and zoom passed");
  } finally {await p.close();}
}
(async()=>{const browser=await chromium.launch({executablePath:process.env.CHROME_PATH});
  try{await check(browser,"zh",390);await check(browser,"en",1180);}
  finally{await browser.close();}
})().catch(e=>{console.error(e);process.exitCode=1;});
