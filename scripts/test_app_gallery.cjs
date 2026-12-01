const assert = require("node:assert/strict");
const {chromium} = require("playwright");
const catalog = require("../content/app-gallery.json");
const base = new URL(process.env.SITE_PREVIEW || "http://127.0.0.1:4173/");

async function check(browser, lang, width, js) {
  const mobile = width < 700;
  const context = await browser.newContext({viewport: {width, height: 850}, javaScriptEnabled: js,
    hasTouch: mobile, isMobile: mobile, reducedMotion: mobile ? "reduce" : "no-preference",
    colorScheme: mobile ? "dark" : "light"});
  try {
    const page = await context.newPage();
    const errors = [];
    page.on("pageerror", error => errors.push(error.message));
    await page.route("**/*", route => new URL(route.request().url()).origin === base.origin ? route.continue() : route.abort());
    await page.goto(new URL(lang + "/pages/", base).href);
    await page.locator('a.page-card[href*="/apps/"]').click();
    const posters = page.locator(".exhibit-poster"), works = page.locator(".exhibit-work");
    assert.equal(await works.count(), catalog.length);
    assert.equal(await posters.count(), catalog.length);
    assert.equal(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth), true);
    if (mobile) assert.equal(await posters.first().locator("svg > *").first().evaluate(el => getComputedStyle(el).animationName), "none");
    const url = page.url().replace(/index\.html$/, "");
    const md = await (await page.request.get(new URL("index.md", url).href)).text();
    for (let i = 0; i < catalog.length; i++) {
      const work = works.nth(i), id = await work.getAttribute("id");
      assert.ok(md.includes(await work.locator("h2").innerText()));
      assert.equal(await posters.nth(i).getAttribute("href"), "#" + id);
      const store = work.locator(".exhibit-store");
      assert.equal(new URL(await store.getAttribute("href")).pathname.split("/")[1], lang === "zh" ? "cn" : "us");
      assert.equal(await store.getAttribute("target"), "_blank");
      for (const link of await work.locator(".exhibit-links a:not(.exhibit-store)").all()) {
        const href = await link.getAttribute("href");
        assert.ok(href.startsWith("/" + lang + "/"));
        assert.ok((await page.request.get(new URL(href, base).href)).ok());
      }
      const controls = work.locator(".exhibit-switch");
      assert.equal(id, catalog[i].key);
      const shots = catalog[i].screens;
      const options = controls.getByRole("link");
      const cdn = "https://cdn.omegaxyz.com/";
      assert.equal(await options.count(), shots.length);
      assert.equal(await work.locator(".exhibit-screen img").getAttribute("src"), cdn + shots[0].src);
      for (const j of [...shots.keys(), 0]) {
        const link = options.nth(j), shot = shots[j];
        assert.equal(await link.getAttribute("href"), cdn + (shot.original || shot.src));
        assert.equal(await link.getAttribute("target"), "_blank");
        if (!js) continue;
        await link.focus();
        await page.keyboard.press("Enter");
        assert.equal(await controls.locator("[aria-current]").count(), 1);
        assert.equal(await link.getAttribute("aria-current"), "true");
        assert.equal(await work.locator(".exhibit-screen img").getAttribute("src"), cdn + shot.src);
        assert.equal(await work.locator(".exhibit-caption").innerText(), shot[lang]);
        assert.equal(await work.locator(".exhibit-screen").getAttribute("href"), cdn + (shot.original || shot.src));
      }
    }
    await posters.last().focus();
    await page.keyboard.press("Enter");
    const last = "#" + catalog.at(-1).key;
    await page.waitForURL(u => u.hash === last);
    if (js) {
      await page.locator(".nav-lang").click();
      await page.waitForURL(u => !u.pathname.startsWith("/" + lang + "/") && u.hash === last);
    }
    assert.deepEqual(errors, []);
    console.log("App gallery:", lang, width, js ? "interactive" : "no JavaScript", "OK");
  } finally { await context.close(); }
}

(async () => {
  const browser = await chromium.launch({executablePath: process.env.CHROME_PATH});
  try {
    await check(browser, "en", 1280, true);
    await check(browser, "zh", 390, true);
    await check(browser, "en", 320, false);
  } finally { await browser.close(); }
})().catch(err => { console.error(err); process.exitCode = 1; });
