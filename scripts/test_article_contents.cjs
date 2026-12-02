// Run against a locally served build with SITE_PREVIEW and optional CHROME_PATH.
const assert = require("node:assert/strict");
const { chromium } = require("playwright");
const base = new URL(process.env.SITE_PREVIEW || "http://127.0.0.1:4173/");
const post = "2026/06/25/idevtools-safari-devtools-ipad/";

async function check(browser, lang, width, colorScheme) {
  const ctx = await browser.newContext({viewport: {width, height: 844}, isMobile: width <= 980,
    hasTouch: width <= 980, colorScheme, reducedMotion: "reduce"});
  try {
    const p = await ctx.newPage();
    const errors = [];
    p.on("pageerror", e => errors.push(e.message));
    await p.route("**/*", r => new URL(r.request().url()).origin === base.origin ? r.continue() : r.abort());
    const visit = path => p.goto(new URL(lang + "/" + path, base).href);
    await visit("2023/01/16/three-body-movie-universe/");
    assert.equal(await p.locator("#heading-1").evaluate(e => e.parentElement.tagName), "H1");
    assert.equal(await p.locator("#section-1").evaluate(e => e.parentElement.tagName), "H2");
    await visit("2018/01/14/sci-hub/");
    if (lang === "zh") {
      assert.equal(await p.locator(".sidebar [data-toc] a").count(), 5, "Legacy h1-only body has an outline");
      if (width <= 980) {
        await p.locator(".contents-trigger").click();
        assert.equal(await p.getByRole("dialog").locator("a").count(), 5);
        await p.getByRole("dialog").locator("a").first().click();
        assert.equal(decodeURIComponent(new URL(p.url()).hash.slice(1)), await p.locator(".article-content h1").first().getAttribute("id"));
      }
    }
    assert.equal(await p.locator(".layout.layout-solo").count(), 0, "A surviving related sidebar must retain its column");
    assert.equal(await p.locator(".sidebar .related-box").count(), 1);
    if (width > 980) {
      const body = await p.locator(".article").boundingBox(), sidebar = await p.locator(".sidebar").boundingBox();
      assert.ok(body.width > sidebar.width && body.x + body.width <= sidebar.x);
    }
    if (lang === "en") {
      assert.equal(await p.locator(".article h1").count(), 1);
      const headings = p.locator(".article-content h2");
      const toc = p.locator(".sidebar [data-toc] a");
      assert.equal(await headings.count(), 5);
      assert.deepEqual(await toc.evaluateAll(as => as.map(a => decodeURIComponent(a.hash.slice(1)))),
        await headings.evaluateAll(hs => hs.map(h => h.id)));
      assert.equal(await p.locator(".article-content figure img[alt]:not([alt=''])").count(), 5);
      if (width <= 980) {
        await p.locator(".contents-trigger").click();
        await p.getByRole("dialog").locator("a").first().click();
        assert.equal(new URL(p.url()).hash, "#" + await headings.first().getAttribute("id"));
      }
    }
    await visit(post);
    const network = p.locator("h3#sec-network");
    assert.equal(await p.locator(".article-content h2").first().evaluate(el => getComputedStyle(el).borderTopWidth), "0px");
    assert.ok(await network.isVisible());
    await p.evaluate(() => Object.defineProperty(navigator, "clipboard", {configurable:true,
      value:{writeText: async text => {window.copiedSection = text;}}}));
    await network.locator(".section-cite").click();
    assert.ok((await p.evaluate(() => window.copiedSection)).endsWith(post + "#sec-network"));
    const buttons = p.locator(".article-reading-controls button:visible");
    const wide = p.getByRole("button", {name: lang === "en" ? "Wide view" : "宽屏阅读", exact: true});
    const trigger = p.getByRole("button", {name: lang === "en" ? "Contents" : "目录", exact: true});
    const related = p.locator(".related-box");
    const checkPlacement = async compact => {
      assert.equal(await related.count(), 1);
      assert.ok(await related.isVisible());
      const rects = await p.evaluate(() => [".article", ".related-box", ".post-discussion > .comments"]
        .map(s => document.querySelector(s).getBoundingClientRect().toJSON()));
      const [article, recommendations, comments] = rects;
      if (compact) {
        assert.ok(article.bottom <= recommendations.top && recommendations.bottom <= comments.top);
      } else {
        assert.ok(article.right <= recommendations.left && article.bottom <= comments.top);
      }
    };
    await checkPlacement(width <= 980);
    const wrapped = lang === "zh" ? "跨语言长标题的章节导航与相似文章排版".repeat(4)
      : "Understanding a Very Long Heading With " + "ContinuousIdentifier".repeat(5);
    const relatedFit = await related.locator("li > a").first().evaluate((a, sample) => {
      const title = a.querySelector(".related-title"), original = title.textContent;
      title.textContent = sample;
      const range = document.createRange();
      range.selectNodeContents(title);
      const lines = [...range.getClientRects()], rank = a.querySelector(".related-rank").getBoundingClientRect();
      const date = a.querySelector("time").getBoundingClientRect(), right = a.getBoundingClientRect().right;
      const fits = lines.length > 1 && lines.every(r => r.left > rank.right && r.right <= right + 1
        && Math.abs(r.left - date.left) < 1) && date.top >= lines.at(-1).bottom - 1;
      title.textContent = original;
      return fits;
    }, wrapped);
    assert.ok(relatedFit, "Every recommendation line must align with its date and clear its rank");
    if (width > 980) {
      const parent = p.locator(".sidebar .toc-parent").first(), summary = parent.locator("summary");
      const original = await summary.textContent();
      await summary.evaluate((s, sample) => { s.textContent = sample; }, wrapped);
      assert.ok(await summary.evaluate(s => {
        const range = document.createRange(); range.selectNodeContents(s);
        const lines = [...range.getClientRects()];
        const jump = s.closest("li").querySelector(".toc-section-link").getBoundingClientRect();
        return lines.length > 1 && lines.every(r => r.right <= jump.left + 1 && Math.abs(r.left - lines[0].left) < 1);
      }), "Wrapped section names must not overlap the jump control");
      await summary.evaluate((s, name) => { s.textContent = name; }, original);
      await summary.focus();
      await p.keyboard.press("Enter");
      assert.ok(await parent.locator("ol a").first().isVisible());
      const jump = parent.locator(".toc-section-link"), target = await jump.getAttribute("href");
      await jump.click();
      assert.equal(new URL(p.url()).hash, new URL(target, p.url()).hash);
      await wide.click();
      assert(await p.locator(".layout.article-wide").count());
      assert(await p.locator("[data-toc]").isVisible());
      assert.equal(await trigger.count(), 0);
      return;
    }
    await trigger.waitFor();
    assert.equal(await buttons.count(), 1);
    assert.equal(await p.locator("[data-toc]").isVisible(), false);
    assert(await p.locator(".related-box").isVisible());
    const sheet = p.getByRole("dialog");
    await trigger.tap();
    await sheet.waitFor();
    assert.equal(await sheet.locator("a").count(), await p.locator(".article-content :is(h2,h3)[id]").count());
    const link = sheet.locator("li.subsection a").first();
    const hash = await link.getAttribute("href");
    await link.tap();
    await p.waitForFunction(h => {
      const target = document.getElementById(decodeURIComponent(h.slice(1)));
      const y = target.getBoundingClientRect().top;
      return location.hash === h && document.activeElement === target &&
        y >= document.querySelector(".site-header").getBoundingClientRect().bottom - 1 && y < 120;
    }, hash);
    assert.equal(await sheet.count(), 0);
    await p.goBack();
    assert.equal(new URL(p.url()).hash, "");
    await trigger.click();
    await p.keyboard.press("Escape");
    assert.equal(await sheet.count(), 0);
    assert(await trigger.evaluate(e => e === document.activeElement));
    await trigger.click();
    await p.mouse.click(5, 5);
    assert.equal(await sheet.count(), 0);
    await trigger.click();
    assert.equal(await p.evaluate(() => document.documentElement.scrollWidth > innerWidth), false);
    await p.setViewportSize({width: 1280, height: 800});
    await wide.waitFor();
    await sheet.waitFor({state: "hidden"});
    assert(await p.locator("[data-toc]").isVisible());
    await checkPlacement(false);
    await p.setViewportSize({width, height: 844});
    await visit("2022/01/13/contrastive_learning_python/");
    await p.locator('[data-mobile-contents="empty"]').waitFor();
    assert.equal(await buttons.count(), 0);
    assert(await p.locator(".related-box").isVisible());
    await checkPlacement(true);
    await visit("2019/01/21/matlab-tsp-all/");
    assert.ok(await p.locator(".archived-comments .comment").count() > 100);
    assert.equal(await p.locator("[data-toc]:visible").count(), 0);
    await checkPlacement(true);
    await visit("archive/");
    assert.equal(await p.locator('script[src*="/article-contents.js"]').count(), 0);
    assert.deepEqual(errors, []);
  } finally { await ctx.close(); }
}

(async () => {
  const browser = await chromium.launch({executablePath: process.env.CHROME_PATH || undefined});
  try {
    for (const [w,h,d,t,size,adjust,sw=w,sh=h] of [
      [951,669,3,true,"16px","100%"],[669,951,3,true,"16.8px","auto"],
      [951,543,3,true,"16px","100%",466,678],
      [594,368,3,true,"16px","100%",466,678],[382,580,3,true,"16px","auto",466,678],
      [956,440,3,true,"16.8px","100%"],[932,430,3,true,"16.8px","100%"],
      [750,338,3,true,"16.8px","100%",402,874],[667,375,2,true,"16.8px","100%"],
      [393,700,3,true,"16px","auto",393,852],[1024,768,2,true,"16.8px","auto"],
      [750,338,2,true,"16.8px","auto",834,1194],[951,669,1,false,"16.8px","auto"],
      [750,338,1,false,"16.8px","auto",1440,900]]) {
      const p = await browser.newPage({viewport:{width:w,height:h}, screen:{width:sw,height:sh},
        deviceScaleFactor:d, isMobile:t, hasTouch:t, javaScriptEnabled:false});
      await p.route("**/*",r => new URL(r.request().url()).origin === base.origin ? r.continue() : r.abort());
      async function checkType(selector, font) {
        const style = await p.locator(selector).first().evaluate(el => {
          const css = getComputedStyle(el);
          return [css.webkitTextSizeAdjust, parseFloat(css.fontSize)];
        });
        assert.equal(style[0], adjust, selector + " at " + w + "x" + h);
        if (adjust === "100%" && font) assert.ok(Math.abs(style[1] - font) < .05, selector + ": " + style[1]);
      }
      await p.goto(new URL("en/"+post+"#sec-network",base).href);
      assert.deepEqual(await p.locator(".article-content p").first().evaluate(el =>
        [getComputedStyle(el).fontSize,getComputedStyle(el).webkitTextSizeAdjust]), [size,adjust]);
      assert.equal(await p.locator(":target").innerText(), "Network");
      await p.goto(new URL("en/"+post+"#section-4",base).href);
      assert.equal(await p.locator(":target").evaluate(el=>el.parentElement.id), "sec-network");
      await p.goto(new URL("en/",base).href);
      await checkType(".footer-decl p", 11.84);
      await checkType(".footer-site-links a", 11.84);
      await checkType(".footer-friends a", 11.2);
      assert.deepEqual(await p.locator(".latest-copy p").first().evaluate(el =>
        [getComputedStyle(el).fontSize,getComputedStyle(el).webkitTextSizeAdjust]), ["16px",adjust]);
      for (const name of await p.locator(".works-list strong").all()) {
        assert.ok(await name.evaluate(el => el.offsetHeight <= parseFloat(getComputedStyle(el).lineHeight) + 1),
          "App names should fit on one line at " + w + "px");
      }
      if (adjust === "100%") {
        for (const path of ["zh/archive/", "en/pages/", "zh/comment/", "en/apps/",
                            "zh/2019/01/21/matlab-tsp-all/", "en/2023/11/23/llm_optimizer/"]) {
          await p.goto(new URL(path,base).href);
          await checkType(".footer-decl p", 11.84);
          if (path.includes("matlab-tsp-all")) {
            await checkType(".related-list a", 14.72);
            await checkType(".comment-text", w <= 640 ? 14.72 : 15.2);
            await checkType(".comment-ip-card small", 11.52);
            await checkType(".md-tools a", 13.28);
          }
          if (path.includes("llm_optimizer")) await checkType(".article-content .post-footer", 13.6);
          assert.ok(await p.evaluate(() => document.documentElement.scrollWidth <= innerWidth), path);
        }
      }
      await p.close();
    }
    for (const [lang, width, theme] of [["zh",390,"light"],["en",320,"dark"],["en",669,"light"],["zh",1366,"dark"],["en",1280,"light"]]) {
      await check(browser, lang, width, theme);
      console.log(lang, width, theme, "article contents passed");
    }
  } finally { await browser.close(); }
})().catch(e => { console.error(e); process.exitCode = 1; });
