// Exercise the generated sitemap, not a hand-maintained list of articles.
const {chromium} = require("playwright");
const fs = require("node:fs");
const nodePath = require("node:path");
const base = new URL(process.env.SITE_PREVIEW || "http://127.0.0.1:4173/");
const widths = [1280, 669, 390];
const output = nodePath.resolve(process.env.SITE_OUTPUT || "docs");
const destinations = new Map();

function published(path) {
  if (!destinations.has(path)) {
    let exists = false;
    try {
      const file = nodePath.resolve(output, "." + decodeURIComponent(path));
      if (file === output || file.startsWith(output + nodePath.sep)) {
        const stat = fs.statSync(file, {throwIfNoEntry:false});
        exists = stat?.isFile() || (stat?.isDirectory() && fs.existsSync(nodePath.join(file, "index.html")));
      }
    } catch { /* A malformed path cannot be a published destination. */ }
    destinations.set(path, Boolean(exists));
  }
  return destinations.get(path);
}

// Generated navigation/assets must resolve. Legacy prose and comment links are
// editorial material: report problems without deleting or redirecting them.
function references() {
  const generated = new Set(), editorial = new Set(), notes = [], invalid = [];
  let missingAlt = 0;
  for (const el of document.querySelectorAll("a[href], img, script[src], link[rel=stylesheet], link[rel=alternate]")) {
    const authored = el.closest(".article-content,.comment-text,.archived-comments");
    const historical = authored && !authored.hasAttribute("data-authored");
    const raw = el.getAttribute("href") ?? el.getAttribute("src");
    if (authored && el.tagName === "IMG" && !el.getAttribute("alt")?.trim()) missingAlt++;
    if (el.tagName === "IMG" && !raw?.trim()) { (historical ? notes : invalid).push("Image without a source"); continue; }
    if (raw == null) continue;
    let url;
    try { url = new URL(raw, location.href); } catch { (historical ? notes : invalid).push("Malformed " + el.tagName.toLowerCase() + " URL"); continue; }
    if (!["http:","https:"].includes(url.protocol)) continue;
    if (el instanceof HTMLAnchorElement && authored?.matches(".article-content")) {
      const internal = url.origin === location.origin || ["omegaxyz.com","www.omegaxyz.com","en.omegaxyz.com"].includes(url.hostname);
      const blank = el.target.toLowerCase() === "_blank";
      if (internal ? blank : !blank || !el.relList.contains("noopener") || !el.relList.contains("noreferrer"))
        invalid.push("Incorrect article link target: " + raw);
    }
    if (!raw || raw.startsWith("#") || (url.origin !== location.origin && url.hostname !== "omegaxyz.com")) continue;
    (historical ? editorial : generated).add(url.pathname);
  }
  const body = document.querySelector(".article-content");
  if (body && !body.querySelector("p") && [...body.childNodes].some(n => n.nodeType === 3 && n.length > 240))
    notes.push("Long unwrapped prose; review paragraph boundaries");
  if (missingAlt) notes.push(missingAlt + " image(s) with empty/missing alt; may be decorative");
  return {generated:[...generated], editorial:[...editorial], notes, invalid};
}

function inspect(width) {
  const errors = [];
  const select = s => document.querySelector(s);
  const main = select("main");
  if (!main || !main.textContent.trim()) return ["missing or empty main"];
  const root = document.documentElement;
  if (root.scrollWidth > root.clientWidth + 1)
    errors.push("horizontal overflow: " + root.scrollWidth + " > " + root.clientWidth);
  const article = main.querySelector(":scope > .article");
  if (!article) return errors;
  const body = article.querySelector(".article-content");
  if (!body || (!body.textContent.trim() && !body.querySelector("img, video, iframe, svg")))
    errors.push("missing article body");
  const related = main.querySelector(".related-box");
  if (related) {
    const a = article.getBoundingClientRect(), r = related.getBoundingClientRect();
    if (!r.width || !r.height) errors.push("related list hidden");
    if (width > 980 && (main.classList.contains("layout-solo") || a.width <= r.width || r.left < a.right - 1))
      errors.push("related sidebar squeezes or overlaps article");
    const comments = main.querySelector(".post-discussion");
    if (width <= 980 && comments && (r.top < a.bottom - 1 || r.bottom > comments.getBoundingClientRect().top + 1))
      errors.push("related list is not between article and comments");
  }
  const toc = main.querySelector(".sidebar [data-toc]");
  if (body && article.hasAttribute("data-post-reader") &&
      [...body.querySelectorAll("nav.inline-toc[data-toc]")].some(n =>
        !n.closest("pre,code,template,textarea,blockquote") && (!n.innerHTML.trim() || n.querySelector(":scope > .toc-list")))) {
    errors.push("duplicate generated contents inside the post body");
  }
  if (body && !main.classList.contains("privacy-page")) {
    const headings = [...body.querySelectorAll("h1,h2,h3")].filter(h =>
      h.textContent.trim() && !h.closest("pre,code,template,nav,[hidden]"));
    const links = [...(toc?.querySelectorAll("a[href^='#']") || [])];
    const targets = new Set(links.map(a => document.getElementById(a.getAttribute("href").slice(1))));
    if (links.length !== headings.length || headings.some(h => !targets.has(h)))
      errors.push("contents links do not match article headings");
  }
  return errors;
}

(async () => {
  const browser = await chromium.launch({executablePath:process.env.CHROME_PATH});
  try {
    const context = await browser.newContext({reducedMotion:"reduce", serviceWorkers:"block"});
    const origin = base.origin;
    await context.route(url => url.origin !== origin, r => r.abort());
    const index = await context.newPage();
    const xml = await context.request.get(new URL("sitemap.xml", base).href);
    if (!xml.ok()) throw Error("Cannot load sitemap: " + xml.status());
    const paths = await index.evaluate(text => [...new DOMParser().parseFromString(text, "application/xml")
      .querySelectorAll("url > loc")].map(el => new URL(el.textContent).pathname), await xml.text());
    if (!paths.length || new Set(paths).size !== paths.length) throw Error("Empty or duplicate sitemap");
    paths.push("/404.html");
    await index.close();
    const findings = {}, warnings = {};
    let next = 0, completed = 0;
    async function worker() {
      const p = await context.newPage();
      let errors;
      p.on("pageerror", e => errors?.add("script error: " + e.message));
      p.on("requestfailed", r => {
        const url = new URL(r.url());
        if (url.origin === origin && ["stylesheet","script"].includes(r.resourceType()) &&
            r.failure()?.errorText !== "net::ERR_ABORTED") errors?.add("failed to load " + url.pathname);
      });
      p.setDefaultTimeout(12000);
      while (next < paths.length) {
        const path = paths[next++];
        errors = new Set();
        try {
          await p.setViewportSize({width:widths[0], height:860});
          const response = await p.goto(new URL(path, base).href, {waitUntil:"load"});
          if (response?.status() !== 200) throw Error("HTTP " + response?.status());
          const refs = await p.evaluate(references);
          for (const issue of refs.invalid) errors.add(issue);
          for (const ref of refs.generated) if (!published(ref)) errors.add("missing site link or asset: " + ref);
          for (const ref of refs.editorial) if (!published(ref)) refs.notes.push("Missing editorial destination: " + ref);
          if (refs.notes.length) warnings[path] = [...new Set(refs.notes)];
          for (const width of widths) {
            if (width !== widths[0]) {
              await p.setViewportSize({width, height:860});
              // Let media-query and ResizeObserver updates reach the next paint.
              await p.evaluate(() => new Promise(done => requestAnimationFrame(() => requestAnimationFrame(done))));
            }
            for (const msg of await p.evaluate(inspect, width)) errors.add(width + "px: " + msg);
          }
        } catch (e) { errors.add(e.message); }
        if (errors.size) { findings[path] = [...errors]; console.error(path + " | " + [...errors].join("; ")); }
        if (++completed % 250 === 0) console.log(completed + "/" + paths.length + " pages checked");
      }
      await p.close();
    }
    await Promise.all(Array.from({length:4}, worker));
    const failed = Object.keys(findings).length;
    const report = {pages:completed, widths, failed, findings, warnings};
    if (process.env.SITE_AUDIT_REPORT) fs.writeFileSync(process.env.SITE_AUDIT_REPORT, JSON.stringify(report,null,2) + "\n");
    console.log(Object.keys(warnings).length + " pages have non-blocking editorial notices.");
    if (failed) throw Error(failed + "/" + paths.length + " pages failed browser checks");
    console.log(paths.length + " pages passed at " + widths.join(", ") + " CSS pixels.");
  } finally { await browser.close(); }
})().catch(e => {console.error(e); process.exitCode=1;});
