const assert = require("node:assert/strict");
const {chromium} = require("playwright");
const catalog = require("../content/app-gallery.json");
const base = new URL(process.env.SITE_PREVIEW || "http://127.0.0.1:4173/");

async function checkScreenshots(page, lang) {
  const work = page.locator("#menu-bar"), frame = work.locator(".shot-frame");
  const options = work.locator(".exhibit-switch a");
  const first = options.nth(0), second = options.nth(1);
  const svg = {contentType: "image/svg+xml", body: '<svg xmlns="http://www.w3.org/2000/svg" width="64" height="40"><rect width="64" height="40"/></svg>'};
  const failed = lang === "zh" ? "截图未能加载" : "Screenshot could not load";
  const loading = lang === "zh" ? "正在加载截图…" : "Loading screenshot…";
  const state = (locator, value) => locator.locator('xpath=self::*[@data-state="' + value + '"]').waitFor();
  const pause = async url => {
    let resolve;
    const requested = new Promise(r => { resolve = r; });
    await page.route(url, route => { resolve(route); }, {times: 1});
    return requested;
  };
  const before = await frame.boundingBox();
  const slowPreview = pause(await second.getAttribute("data-src"));
  await second.click();
  const slow = await slowPreview;
  assert.equal(await frame.getByRole("status").innerText(), loading);
  assert.equal((await frame.boundingBox()).height, before.height);
  await page.route(await first.getAttribute("data-src"), r => r.fulfill(svg), {times: 1});
  await first.click();
  await state(frame, "ready");
  await slow.abort();
  assert.equal(await first.getAttribute("aria-current"), "true");
  assert.equal(await frame.getAttribute("data-state"), "ready");

  const screen = frame.locator(".exhibit-screen"), url = await screen.getAttribute("href");
  const slowFull = pause(url);
  await screen.focus();
  await page.keyboard.press("Enter");
  const full = await slowFull;
  const dialog = page.getByRole("dialog"), overlay = dialog.locator(".shot-frame");
  await dialog.waitFor();
  assert.equal(await overlay.getByRole("status").innerText(), loading);
  assert.equal(await dialog.locator(".shot-original").getAttribute("href"), url);
  await full.abort();
  await state(overlay, "failed");
  assert.equal(await overlay.getByRole("status").innerText(), failed);
  await page.route(url, r => r.fulfill(svg), {times: 1});
  await overlay.getByRole("button").click();
  await state(overlay, "ready");
  assert.equal(await overlay.getByRole("status").innerText(), "");
  // Escape hides a dialog before the queued close event finishes restoring focus.
  await dialog.evaluate(d => d.addEventListener("close", () => { d.dataset.testClosed = "true"; }, {once:true}));
  await page.keyboard.press("Escape");
  await page.locator(".shot-dialog[data-test-closed]").waitFor({state:"attached"});
  await dialog.waitFor({state: "hidden"});
  assert.equal(await screen.evaluate(el => el === document.activeElement), true);
}

async function checkDirectoryArt(cards) {
  const art = {};
  for (const card of await cards.all()) {
    const [slug, graphic] = await card.evaluate(el => {
      const print = el.querySelector(':scope > .directory-art[aria-hidden="true"]');
      const svg = print?.querySelector("svg");
      if (!svg || !svg.children.length) return [];
      const frame = el.getBoundingClientRect(), r = svg.getBoundingClientRect();
      const fits = [...el.querySelectorAll("strong,small,.page-card-date")].every(text => {
        const t = text.getBoundingClientRect();
        return t.right <= r.left + 1 && t.bottom <= frame.bottom && text.scrollWidth <= text.clientWidth + 1;
      });
      return fits && frame.height >= 44 && r.width >= 60 && r.height >= 44 &&
        getComputedStyle(print).pointerEvents === "none" ? [el.dataset.plate, svg.outerHTML] : [];
    });
    assert.ok(graphic, "Titles, dates and summaries must fit next to a visible illustration: " + await card.getAttribute("href"));
    art[slug] = graphic;
  }
  return art;
}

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
    const cards = page.locator(".page-card");
    const fullDirectoryArt = await checkDirectoryArt(cards);
    const groups = page.locator(".page-group");
    assert.deepEqual(await groups.evaluateAll(ns => ns.map(n => n.dataset.group)), ["site", "navigation", "products"]);
    for (const group of await groups.all()) {
      assert.equal(await group.locator("h2 small").count(), 0);
    }
    const index = await (await page.request.get(new URL(lang + "/search-index.json",base).href)).json();
    const about = groups.first().locator('a.page-card[target="_blank"]');
    assert.equal(await about.getAttribute("href"), "https://cv.omegaxyz.com/");
    assert.match(await about.getAttribute("rel"), /noopener/);
    assert.equal(await about.locator("strong").innerText(), lang === "zh" ? "关于我" : "About Me");
    assert.deepEqual(await page.locator('.page-card:not([target="_blank"])').evaluateAll(as => as.map(a => new URL(a.href).pathname.replace(/index\.html$/, "")).sort()),
      index.filter(r => r.kind === "page").map(r => r.url).sort());
    assert.ok(await groups.last().locator(".page-card").first().evaluate(a => a.pathname.endsWith("/apps/index.html")));
    assert.equal(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth), true);
    await page.locator('a.page-card[href*="/apps/"]').click();
    const posters = page.locator(".exhibit-poster"), works = page.locator(".exhibit-work");
    const icons = await posters.locator("img").evaluateAll(images => images.map(img => img.src));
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
      if (catalog[i].icon) assert.equal(icons[i], cdn + catalog[i].icon);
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
    if (js) await checkScreenshots(page, lang);
    await posters.last().focus();
    await page.keyboard.press("Enter");
    const last = "#" + catalog.at(-1).key;
    await page.waitForURL(u => u.hash === last);
    if (js) {
      await page.locator(".nav-lang").click();
      await page.waitForURL(u => !u.pathname.startsWith("/" + lang + "/") && u.hash === last);
    }
    await page.goto(new URL(lang + "/", base).href);
    const shortcuts = await page.locator(".home-search template[data-product-name]").evaluateAll(templates =>
      Object.fromEntries(templates.map(t => [t.dataset.productName, t.content.querySelector("img").src])));
    for (const [i, app] of catalog.entries()) {
      assert.equal(await page.locator(`.works-list [data-work="${app.key}"] img`).getAttribute("src"), icons[i]);
      assert.equal(shortcuts[app.name], icons[i]);
    }
    const links = page.locator(".page-strip .page-link");
    for (const link of await links.all()) {
      assert.equal(await link.locator(".directory-art svg").evaluate(el => el.outerHTML),
        fullDirectoryArt[await link.getAttribute("data-plate")]);
    }
    const graph = page.locator('[data-plate="article-graph"]'), postCount = index.filter(r => r.kind === "post").length;
    assert.ok(await graph.locator(".map-nodes circle").count() > 1);
    assert.equal(parseInt(await graph.locator("small").textContent(), 10), postCount);
    assert.equal(await page.locator('[data-plate="archive"] [data-count]').evaluateAll(
      bars => bars.reduce((n, bar) => n + Number(bar.dataset.count), 0)), postCount);
    assert.equal(await page.locator(".home-directory-group").count(), 3);
    assert.equal(new Set(await links.locator(".directory-art > svg").evaluateAll(s => s.map(el => el.innerHTML))).size, 9);
    assert.equal(await page.locator(".directory-all").getAttribute("href"), "/" + lang + "/pages/");
    for (const section of await page.locator(".home-directory-group").all()) {
      assert.equal(await section.locator("h3 small").count(), 0);
    }
    assert.deepEqual(await page.locator(".home-directory-group").evaluateAll(groups => groups.map(group =>
      [...group.querySelectorAll(".page-link")].map(a => a.hostname === location.hostname ? a.pathname.split("/")[2] : a.hostname))),
      [["article-graph","archive","apps"],["webhistory","cv.omegaxyz.com","privacy"],["comment","friends","makefriends"]]);
    assert.ok(await links.evaluateAll(as => as.every(a => {
      const r = a.getBoundingClientRect(), title = a.querySelector("strong"), caption = a.querySelector("small");
      const art = a.querySelector(".directory-art svg").getBoundingClientRect();
      return r.height >= 44 && r.left >= 0 && r.right <= innerWidth && art.width >= 64 && art.height >= 44 &&
        [title, caption].every(el => {
          const t = el.getBoundingClientRect();
          return el.textContent.trim() && t.right <= r.right && t.bottom <= r.bottom &&
            (t.right <= art.left + 1 || t.top >= art.bottom - 1);
        });
    })));
    assert.ok(await page.locator(".works-list a").evaluateAll(as => as.every(a => {
      const r = a.getBoundingClientRect();
      return r.left >= 0 && r.right <= innerWidth && a.querySelector("small").scrollWidth <= a.querySelector("small").clientWidth;
    })));
    assert.equal(await links.locator('img').count(), 0);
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
