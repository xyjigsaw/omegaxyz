// Run against a built site with SITE_PREVIEW and (optionally) CHROME_PATH.
const assert = require("node:assert/strict");
const {chromium} = require("playwright");
const base = new URL(process.env.SITE_PREVIEW || "http://127.0.0.1:4173/");

async function check(page, path) {
  assert.equal((await page.goto(new URL(path, base).href)).status(), 200);
  const list = page.locator(".archive-list");
  assert.ok(await list.locator(".archive-item").count());
  for (const width of [390, 640, 641, 669, 768, 951, 1280]) {
    await page.setViewportSize({width, height:951});
    const layout = await list.evaluate(list => ({
      viewport: document.documentElement.clientWidth,
      page: document.documentElement.scrollWidth,
      navFits: document.querySelector(".nav-links").scrollWidth <= document.querySelector(".nav-links").clientWidth + 1,
      overfullRows: [...list.querySelectorAll(".archive-item > div")].filter(
        col => col.scrollWidth > col.clientWidth + 1).length
    }));
    assert.equal(layout.viewport, width);
    assert.ok(layout.page <= width + 1, path + " " + width + ": document width " + layout.page);
    assert.ok(layout.navFits, path + " " + width + ": navigation spills outside its container");
    assert.equal(layout.overfullRows, 0, path + " " + width + ": overflowing list column");
  }
}

(async () => {
  const browser = await chromium.launch({executablePath:process.env.CHROME_PATH || undefined});
  try {
    const page = await browser.newPage({isMobile:true, hasTouch:true});
    await page.route("**/*", r => new URL(r.request().url()).origin === base.origin ? r.continue() : r.abort());
    for (const lang of ["zh","en"]) {
      for (const path of ["archive/", "category/tech/", "tag/python/"])
        await check(page, lang + "/" + path);
    }
    console.log("Archive, category and tag rows fit in both languages at all seven widths.");
  } finally { await browser.close(); }
})().catch(e => { console.error(e); process.exitCode = 1; });
