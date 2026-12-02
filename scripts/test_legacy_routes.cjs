const assert = require("node:assert/strict");
const {chromium} = require("playwright");
const base = new URL(process.env.SITE_PREVIEW);

(async () => {
  const browser = await chromium.launch({executablePath: process.env.CHROME_PATH});
  try {
    for (const lang of ["zh", "en"]) {
      const p = await browser.newPage({locale: lang === "zh" ? "zh-CN" : "en-US"});
      await p.route("**/*", r => new URL(r.request().url()).origin === base.origin ? r.continue() : r.abort());
      for (const [old, next, query, hash] of [
        ["?p=8001&utm_source=old", lang+"/2024/12/18/alpacafarm/", "utm_source=old", ""],
        ["?page_id=3304&replytocom=66491", lang+"/makefriends/", "", "#comment-66491"],
        ["?s=Python", lang+"/search/", "q=Python", ""],
        ["makefriends/?utm_source=old#comment-66491", "zh/makefriends/", "utm_source=old", "#comment-66491"]
      ]) {
        await p.goto(new URL(old, base).href, {waitUntil:"commit"});
        await p.waitForURL(u => u.pathname.replace(/index\.html$/, "") === "/"+next &&
          u.searchParams.toString() === query && u.hash === hash, {waitUntil:"domcontentloaded"});
        if (hash) assert.ok(await p.locator(hash).isVisible(), p.url());
      }
      await p.close();
    }
    console.log("WordPress ID, search and comment bookmarks passed in both languages");
  } finally { await browser.close(); }
})().catch(e => { console.error(e); process.exitCode = 1; });
