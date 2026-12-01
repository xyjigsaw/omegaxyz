const assert = require("node:assert/strict");
const {chromium} = require("playwright");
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
    assert.equal(await works.count(), 3);
    assert.equal(await posters.count(), 3);
    assert.equal(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth), true);
    if (mobile) assert.equal(await posters.first().locator("svg > *").first().evaluate(el => getComputedStyle(el).animationName), "none");
    const url = page.url().replace(/index\.html$/, "");
    const md = await (await page.request.get(new URL("index.md", url).href)).text();
    for (let i = 0; i < 3; i++) {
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
      assert.equal(await controls.isVisible(), js);
      if (!js) continue;
      for (const device of ["iPhone", "iPad"]) {
        const button = controls.getByRole("button", {name: device, exact: true});
        await button.click();
        assert.equal(await button.getAttribute("aria-pressed"), "true");
        assert.equal(await work.locator(".exhibit-screen img").getAttribute("src"), await button.getAttribute("data-src"));
        assert.equal(await work.locator(".exhibit-caption").innerText(), await button.getAttribute("data-alt"));
        assert.equal(await work.locator(".exhibit-screen").getAttribute("href"), (await button.getAttribute("data-full")) || (await button.getAttribute("data-src")));
      }
    }
    await posters.last().focus();
    await page.keyboard.press("Enter");
    await page.waitForURL(u => u.hash === "#idevtools");
    if (js) {
      await page.locator(".nav-lang").click();
      await page.waitForURL(u => !u.pathname.startsWith("/" + lang + "/") && u.hash === "#idevtools");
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
