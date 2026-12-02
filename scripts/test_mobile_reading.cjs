const assert = require("node:assert/strict");
const {chromium} = require("playwright");
const base = new URL(process.env.SITE_PREVIEW || "http://127.0.0.1:4173/");

async function pageFor(browser, options) {
  const page = await browser.newPage({reducedMotion: "reduce", ...options});
  await page.route("**/*", r => new URL(r.request().url()).origin === base.origin ? r.continue() : r.abort());
  return page;
}

async function browseAndSearch(browser, lang, js) {
  const page = await pageFor(browser, {viewport: {width: 320, height: 760}, javaScriptEnabled: js,
    hasTouch: true, isMobile: true, colorScheme: lang === "zh" ? "dark" : "light"});
  try {
    const visit = part => page.goto(new URL(lang + "/" + part, base).href);
    await visit("menu-bar-privacy/");
    if (js) assert.ok(await page.locator(".wide-toggle").isHidden());
    const menu = page.locator(".nav-browse"), trigger = menu.locator("summary");
    const header = page.locator(".site-header");
    const height = (await header.boundingBox()).height;
    await trigger.focus();
    await page.keyboard.press("Enter");
    const destinations = await menu.getByRole("link").evaluateAll(as => as.map(a => new URL(a.href).pathname.replace(/index\.html$/, "")));
    for (const path of ["archive/", "categories/", "pages/", "apps/"]) assert.ok(destinations.includes("/" + lang + "/" + path));
    assert.equal((await header.boundingBox()).height, height);
    if (js) {
      await menu.getByRole("link").first().focus();
      await page.keyboard.press("Escape");
      assert.equal(await menu.evaluate(e => e.open), false);
      assert.ok(await trigger.evaluate(e => e === document.activeElement));
      await trigger.click();
      await page.locator(".article > h1").click({position:{x:1,y:1}});
      assert.equal(await menu.evaluate(e => e.open), false);
      await trigger.click();
      await page.setViewportSize({width: 900, height: 760});
      await menu.waitFor({state:"hidden"});
      // CSS can hide the element before the browser delivers resize/media-query events.
      await page.waitForFunction(() => !document.querySelector(".nav-browse").open, null, {timeout: 3000});
      await page.setViewportSize({width: 320, height: 760});
      await trigger.waitFor({state:"visible"});
      assert.equal(await menu.evaluate(e => e.open), false);
      await trigger.click();
    }
    await menu.locator('a[href*="/apps/"]').click();
    assert.ok(await page.locator(".app-gallery").isVisible());
    const footer = page.locator(".footer-decl");
    assert.ok(await footer.getByRole("link", {name:"沪ICP备2026023114号"}).isVisible());
    assert.ok(await footer.locator("a").evaluateAll(as => as.every(a => {
      const r = document.createRange();
      r.selectNodeContents(a);
      return r.getClientRects().length === 1 && a.getBoundingClientRect().right <= innerWidth;
    })), "Short footer links wrap as intact units");
    const sameLine = els => {
      const rects = els.map(e => e.getBoundingClientRect());
      return Math.max(...rects.map(r => r.top)) < Math.min(...rects.map(r => r.bottom));
    };
    const centered = await page.locator(".footer-logo").boundingBox();
    assert.ok(Math.abs(centered.x + centered.width / 2 - 160) < 2, "Mobile footer brand centered");
    await page.setViewportSize({width:1280,height:800});
    for (const row of ["footer-rights","footer-registration"]) {
      assert.ok(await footer.locator("." + row + " > *").evaluateAll(sameLine), row + " fits on desktop");
    }
    await page.setViewportSize({width:390,height:844});
    assert.ok(await footer.locator(".footer-registration > *").evaluateAll(sameLine), "Registration and uptime fit together");
    await page.setViewportSize({width:320,height:760});
    await visit("2026/06/25/idevtools-safari-devtools-ipad/");
    const groups = page.locator(".post-terms > div");
    assert.deepEqual(await groups.locator("dt").allTextContents(), lang === "en" ? ["Categories","Tags"] : ["分类","标签"]);
    for (const [i,kind] of ["category","tag"].entries()) {
      const links = groups.nth(i).locator("dd a");
      assert.ok(await links.count() > 0);
      assert.ok(await links.evaluateAll((as, prefix) => as.every(a => new URL(a.href).pathname.startsWith(prefix)
        && getComputedStyle(a,"::before").content === "none"), "/" + lang + "/" + kind + "/"));
    }
    assert.equal(await groups.evaluateAll(sameLine), false, "Long tag group wraps below categories");
    await groups.evaluateAll(rows => rows.forEach(row => {
      const links = row.querySelectorAll("dd a");
      links[0].textContent = "AI";
      for (const a of [...links].slice(1)) a.remove();
    }));
    assert.ok(await groups.evaluateAll(sameLine), "Two short groups share one line even on a phone");
    await groups.nth(1).locator("dd a").evaluate(a => a.textContent = "LongTerm".repeat(26));
    assert.equal(await groups.evaluateAll(sameLine), false);
    assert.ok(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth));
    await visit("2024/12/18/alpacafarm/");
    assert.equal(await page.locator(".article-content nav.inline-toc").count(), 0);
    if (js) {
      await page.locator(".contents-trigger").click();
      assert.ok(await page.getByRole("dialog").locator("a").count() > 0);
      await page.getByRole("dialog").locator("a").first().click();
      assert.ok(await page.locator(".article-content :target").count());
    }
    await visit("archive/");
    const sort = await page.locator(".archive-sort").boundingBox();
    assert.ok(sort.height >= 44 && sort.height <= 54, "Compact sort is a single touch-sized row");
    assert.ok(await page.locator(".archive-item-meta").first().evaluate(el => {
      const r = [...el.children].map(child => child.getBoundingClientRect());
      return Math.max(...r.map(x => x.top)) < Math.min(...r.map(x => x.bottom));
    }), "Date, comment count and optional pin share a row");
    if (!js) return;
    // A newly indexed entry with a match beyond the first screenful of its excerpt.
    const term = lang === "zh" ? "目标词" : "Needle";
    await page.route("**/search-index.json", r => r.fulfill({json:[{kind:"post", title:"A long title ".repeat(10),
      published:"2026-12-01", tags:"", excerpt:"Introductory sentence. " + "Long example ".repeat(12) + term + " sample".repeat(40), url:"/" + lang + "/"},
      {kind:"post", title:"Formula note", tags:"", excerpt:"Shared topic Shared topic costs $9 or $12. \\[\\mathcal{L} = \\frac{1", url:"/" + lang + "/example/"},
      {kind:"page", title:"Math only", tags:"", excerpt:"$$\\mathcal{L}$$", url:"/" + lang + "/math/"}]}));
    await visit("search/?q=" + encodeURIComponent(term));
    const row = page.locator(".search-entry-post");
    await row.waitFor();
    const valid = await row.evaluate(a => {
      const rect = el => el.getBoundingClientRect();
      const year = a.querySelector("time"), excerpt = a.querySelector(".search-snippet"), mark = excerpt.querySelector("mark");
      return year.textContent === "2026" && rect(year).height <= parseFloat(getComputedStyle(year).lineHeight) + 1 &&
        !excerpt.textContent.includes("Introductory sentence") && rect(mark).bottom <= rect(excerpt).bottom + 1 &&
        excerpt.clientHeight <= 2 * parseFloat(getComputedStyle(excerpt).lineHeight) + 1 &&
        document.documentElement.scrollWidth <= innerWidth;
    });
    assert.ok(valid, "Year stays intact and the matching text is visible in the short excerpt");
    await visit("search/?q=mathcal");
    await page.locator(".search-entry-post").waitFor();
    assert.equal(await page.locator(".search-entry-post .search-snippet").innerText(), "Shared topic costs $9 or $12.");
    assert.equal(await page.locator(".search-entry-page").count(), 1);
    assert.equal(await page.locator(".search-entry-page .search-snippet").count(), 0);
  } finally { await page.close(); }
}

async function homeSearch(browser, lang, width, height) {
  const p = await pageFor(browser, {viewport:{width,height}, isMobile:true, hasTouch:true});
  try {
    await p.goto(new URL(lang + "/", base).href);
    const form = p.locator(".home-search"), input = form.locator("input"), list = form.locator("[data-search-results]");
    const initial = await input.boundingBox();
    await input.tap();
    await input.fill("Python");
    const first = list.locator("a").first();
    await first.waitFor();
    const fits = () => p.evaluate(() => {
      const form = document.querySelector(".home-search"), list = form.querySelector("[data-search-results]");
      const f = form.getBoundingClientRect(), r = list.getBoundingClientRect(), vv = window.visualViewport;
      const top = Math.max(vv.offsetTop, document.querySelector(".site-header").getBoundingClientRect().bottom);
      return f.top >= top - 1 && f.top < top + 12 && r.top >= form.querySelector("input").getBoundingClientRect().bottom &&
        r.height > 40 && r.bottom <= vv.offsetTop + vv.height &&
        [r.top+5, r.bottom-5].every(y => list.contains(document.elementFromPoint(r.left + 24, y)));
    });
    assert.ok(await fits(), "Search must be above home content and immediately below navigation");
    await p.evaluate(() => window.scrollTo({top:350,behavior:"instant"}));
    assert.ok(await fits(), "Page scroll must not slide results behind the header");
    // Mobile keyboards reduce the visual viewport without necessarily resizing the layout viewport.
    await p.evaluate(() => {
      Object.defineProperty(visualViewport, "height", {configurable:true, value:290});
      visualViewport.dispatchEvent(new Event("resize"));
    });
    assert.ok(await fits(), "Results stay in the visible area above the keyboard");
    await list.evaluate(el => { el.scrollTop = 150; });
    assert.ok(await list.evaluate(el => el.scrollTop > 0));
    await p.evaluate(() => {
      delete visualViewport.height;
      visualViewport.dispatchEvent(new Event("resize"));
      window.scrollTo({top:0,behavior:"instant"});
    });
    await p.touchscreen.tap(2, 110);
    assert.ok(await list.isHidden());
    assert.equal(await input.inputValue(), "Python");
    assert.ok(Math.abs((await input.boundingBox()).y - initial.y) < 2);
    await input.tap();
    await first.waitFor();
    const dest = await first.getAttribute("href");
    await first.tap();
    await p.waitForURL(new URL(dest,base).href);
  } finally { await p.close(); }
}

async function postHeader(browser, lang, viewport, screen, scale, touch, compact) {
  const p = await pageFor(browser, {viewport, screen, deviceScaleFactor:scale, isMobile:touch, hasTouch:touch});
  try {
    const rows = await (await p.request.get(new URL(lang + "/search-index.json", base).href)).json();
    const post = rows.filter(x => x.kind === "post").sort((a,b) => b.published.localeCompare(a.published))[0];
    await p.goto(new URL(post.url, base).href);
    const metrics = () => p.locator("[data-post-reader]").evaluate(el => {
      const cs = s => getComputedStyle(el.querySelector(s));
      return {title:cs(":scope > h1").fontSize, top:el.querySelector(".article-content").getBoundingClientRect().top,
        body:cs(".article-content").fontSize, tools:el.querySelector(".reader-toolbar [data-md-copy]").offsetHeight,
        overflow:document.documentElement.scrollWidth > innerWidth};
    });
    const short = await metrics();
    assert.equal(short.overflow, false);
    assert.ok(short.tools >= 36 && parseFloat(short.body) >= 16);
    // Compare the same generated article at the same width, outside the short-screen rules.
    await p.setViewportSize({width:viewport.width, height:Math.max(900,viewport.width+1)});
    const tall = await metrics();
    if (compact) {
      assert.ok(parseFloat(short.title) < parseFloat(tall.title) && short.top < tall.top - 24,
        "Phone landscape should give space back to the first paragraph: " + JSON.stringify({short,tall}));
    } else {
      assert.equal(short.title, tall.title);
      assert.equal(short.body, tall.body);
    }
  } finally { await p.close(); }
}

(async () => {
  const b = await chromium.launch({executablePath:process.env.CHROME_PATH});
  try {
    for (const lang of ["zh","en"]) await browseAndSearch(b, lang, true);
    for (const [lang,w,h] of [["zh",390,844],["en",844,390],["zh",669,951],["en",951,669]])
      await homeSearch(b,lang,w,h);
    await browseAndSearch(b, "en", false);
    const v = (width,height) => ({width,height});
    await postHeader(b,"en",v(951,490),v(951,669),3,true,true);
    await postHeader(b,"zh",v(844,390),v(844,390),3,true,true);
    await postHeader(b,"en",v(844,390),v(1194,834),2,true,false);
    await postHeader(b,"en",v(951,490),v(1440,900),1,false,false);
    console.log("Bilingual browse menu, search snippets and generated landscape post headers passed");
  } finally { await b.close(); }
})().catch(err => { console.error(err); process.exitCode = 1; });
