// Serve a built site and set SITE_PREVIEW and optional CHROME_PATH.
const assert = require("node:assert/strict");
const {chromium} = require("playwright");
const base = new URL(process.env.SITE_PREVIEW || "http://127.0.0.1:4173/");

async function check(browser, lang) {
  const page = await browser.newPage({reducedMotion:"reduce"});
  try {
    let requests = 0, release;
    const gate = new Promise(resolve => { release = resolve; });
    await page.route("**/*", async route => {
      const url = new URL(route.request().url());
      if (url.origin !== base.origin) return route.abort();
      if (!url.pathname.endsWith("/home-rows.json")) return route.continue();
      if (++requests === 1) {
        await gate;
        return route.fulfill({status:503, body:"offline"});
      }
      return route.fulfill({json:['<article data-shuffled>Shuffled note</article>']});
    });
    const visit = () => page.goto(new URL(lang + "/", base).href, {waitUntil:"domcontentloaded"});
    const latest = page.locator('[data-home-mode="latest"]'), random = page.locator('[data-home-mode="random"]');
    const status = page.locator(".home-list-status"), fixture = page.locator("[data-shuffled]");
    await visit();
    const works = page.locator(".works-strip");
    assert.equal(await works.locator("h2").innerText(), lang === "zh" ? "产品" : "Products");
    const apps = require("../content/app-gallery.json");
    const names=await page.locator(".home-search template[data-product-name]").evaluateAll(ts=>ts.map(t=>t.dataset.productName));
    assert.deepEqual(await works.locator("[data-work] strong").allTextContents(),names);
    for (const {key} of apps) {
      const link = works.locator(`[data-work="${key}"]`);
      assert.equal(await link.getAttribute("href"), "/" + lang + "/apps/#" + key);
      assert.match(await link.locator("small").innerText(), /^iOS · /);
    }
    for (const [key,path] of [["idealens",""],["deepreport","#/original-home"]]) {
      const link = works.locator(`[data-work="${key}"]`);
      assert.equal(await link.getAttribute("href"), "https://idea.acemap.cn/" + path);
      assert.equal(await link.getAttribute("target"), "_blank");
      assert.equal(await link.locator("img").getAttribute("src"), "https://idea.acemap.cn/" + key + "-favicon.svg");
    }
    assert.doesNotMatch(await works.locator('[data-work="deepreport"] small').innerText(), /归档|archive/i);
    assert.match(await works.locator('[data-work="idealens"] small').innerText(), /Idea 探索与生成|Idea exploration and generation/);
    const acemap = works.locator('[data-work="acemap"]');
    assert.equal(await acemap.getAttribute("href"), "https://acemap.info/");
    assert.equal(await acemap.getAttribute("target"), "_blank");
    assert.equal(await acemap.locator("img").getAttribute("src"), "https://acemap.info/Acemap/logo.mini.svg");
    assert.equal(await acemap.locator("small").innerText(), lang === "zh" ? "Web · 论文搜索引擎" : "Web · Research paper search engine");
    assert.equal(await page.locator(".stats-row a span").first().innerText(), lang === "zh" ? "文章" : "Posts");
    const tags = new URL(await page.locator(".stats-row a").last().evaluate(a => a.href));
    assert.equal(tags.pathname.replace(/index\.html$/, ""), "/" + lang + "/categories/");
    assert.equal(tags.hash, "#tags");
    assert.match(await (await page.request.get(tags.href)).text(), /id="tags"/);
    assert.ok(await works.evaluate(el => Boolean(el.previousElementSibling?.querySelector(".page-strip"))));
    const archive = new URL(lang + "/archive/", base);
    const html = await (await page.request.get(archive.href)).text();
    const expected = await page.evaluate(({html, archive}) =>
      [...new DOMParser().parseFromString(html,"text/html").querySelectorAll("[data-archive-item]")]
        .sort((a,b) => Number(b.dataset.pinned === "true") - Number(a.dataset.pinned === "true") ||
          (a.dataset.pinned === "true" ? Number(a.dataset.pinOrder)-Number(b.dataset.pinOrder) : 0) ||
          b.dataset.date.localeCompare(a.dataset.date))
        .slice(0,9).map(el => new URL(el.querySelector("h2 a").getAttribute("href"),archive).pathname),
      {html, archive:archive.href});
    assert.deepEqual(await page.locator("[data-home-list] h3 a").evaluateAll(as => as.map(a => a.pathname)),expected);
    await random.click();
    await status.getByText(/正在加载|Loading/).waitFor();
    release();
    await status.getByText(/再点|retry/).waitFor();
    assert.equal(await latest.getAttribute("aria-pressed"), "true");
    await random.click();
    await fixture.waitFor();
    assert.equal(requests, 2);
    assert.equal(await random.getAttribute("aria-pressed"), "true");

    // Hold the idle prefetch; its result must not overwrite a newer Latest selection.
    let unblock, started;
    const held = new Promise(resolve => { unblock = resolve; });
    const prefetch = new Promise(resolve => { started = resolve; });
    await page.route("**/home-rows.json", async route => {
      started();
      await held;
      await route.fulfill({json:['<article data-shuffled>Delayed note</article>']});
    });
    await visit();
    await prefetch;
    const urls = () => page.locator("[data-home-list] .latest-copy h3 a").evaluateAll(links => links.map(a => a.href));
    const initial = await urls();
    assert.ok(initial.length);
    await random.click();
    await latest.click();
    const done = page.waitForResponse(r => new URL(r.url()).pathname.endsWith("home-rows.json"));
    unblock();
    await (await done).finished();
    await page.evaluate(() => new Promise(done => requestAnimationFrame(() => requestAnimationFrame(done))));
    assert.equal(await latest.getAttribute("aria-pressed"), "true");
    assert.deepEqual(await urls(), initial);
    assert.equal(await fixture.count(), 0);
    assert.equal(await status.innerText(), "");
    await random.click();
    await fixture.waitFor();
  } finally { await page.close(); }
}

(async () => {
  const browser = await chromium.launch({executablePath:process.env.CHROME_PATH});
  try { for (const lang of ["zh","en"]) await check(browser, lang); }
  finally { await browser.close(); }
  console.log("Bilingual shuffle prefetch, retry and stale response checks passed.");
})().catch(e => { console.error(e); process.exitCode = 1; });
