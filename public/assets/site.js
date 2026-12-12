(function () {
  const root = document.documentElement;
  const toggle = document.querySelector("[data-theme-toggle]");
  const browse = document.querySelector(".nav-browse");
  if (browse) {
    const close = () => { browse.open = false; };
    document.addEventListener("click", (event) => {
      if (browse.open && (!browse.contains(event.target) || event.target.closest("a"))) close();
    });
    document.addEventListener("keydown", (event) => {
      if (event.key !== "Escape" || !browse.open) return;
      close();
      browse.querySelector("summary").focus();
    });
    browse.addEventListener("focusout", (event) => {
      if (event.relatedTarget && !browse.contains(event.relatedTarget)) close();
    });
    const narrow = window.matchMedia("(max-width: 640px)");
    narrow.addEventListener("change", event => { if (!event.matches) close(); });
    window.addEventListener("resize", () => { if (browse.open && !narrow.matches) close(); });
    window.addEventListener("pageshow", close);
  }
  root.dataset.enhanced = "true";
  if (root.hasAttribute("data-not-found")) {
    const routeLang = location.pathname.split("/")[1];
    let preference;
    try { preference = localStorage.getItem("lang"); } catch (error) {}
    root.lang = [routeLang, preference].find((lang) => lang === "en" || lang === "zh")
      || (/^en/i.test(navigator.language) ? "en" : "zh");
    if (root.lang === "en") {
      document.querySelectorAll("[data-en-text]").forEach((el) => { el.textContent = el.dataset.enText; });
      document.querySelectorAll("[data-en-href]").forEach((el) => { el.href = el.dataset.enHref; });
    }
  } else {
    try { localStorage.setItem("lang", root.lang === "en" ? "en" : "zh"); } catch (error) {}
  }
  let saved = "";
  try {
    saved = localStorage.getItem("theme");
  } catch (error) {
    saved = "";
  }
  const themeQuery = window.matchMedia ? window.matchMedia("(prefers-color-scheme: dark)") : null;
  const themeModes = ["system", "light", "dark"];
  const themeIcons = {
    system: '<svg viewBox="0 0 24 24" aria-hidden="true"><rect x="4" y="5" width="16" height="11" rx="2"></rect><path d="M9 20h6M12 16v4"></path></svg>',
    light: '<svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="12" r="4"></circle><path d="M12 2v2M12 20v2M4.93 4.93l1.41 1.41M17.66 17.66l1.41 1.41M2 12h2M20 12h2M4.93 19.07l1.41-1.41M17.66 6.34l1.41-1.41"></path></svg>',
    dark: '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M21 13.1A8 8 0 1 1 10.9 3a6.2 6.2 0 0 0 10.1 10.1z"></path></svg>'
  };
  const themeLabels = {
    system: root.lang === "en" ? "System theme" : "跟随系统",
    light: root.lang === "en" ? "Light theme" : "白天模式",
    dark: root.lang === "en" ? "Dark theme" : "夜间模式"
  };
  const giscusTheme = () => root.dataset.theme === "dark" ? "dark" : "light";
  const syncGiscusTheme = () => {
    const frame = document.querySelector("iframe.giscus-frame");
    if (!frame || !frame.contentWindow) return;
    frame.contentWindow.postMessage({
      giscus: {
        setConfig: {
          theme: giscusTheme()
        }
      }
    }, "https://giscus.app");
  };
  const normalizeThemeMode = (value) => themeModes.includes(value) ? value : "system";
  const applyThemeMode = (mode, persist) => {
    const next = normalizeThemeMode(mode);
    const prefersDark = themeQuery ? themeQuery.matches : false;
    const resolved = next === "dark" || (next === "system" && prefersDark) ? "dark" : "light";
    root.dataset.theme = resolved;
    root.dataset.themeMode = next;
    if (toggle) {
      toggle.innerHTML = themeIcons[next];
      toggle.setAttribute("aria-label", themeLabels[next]);
      toggle.setAttribute("title", themeLabels[next]);
    }
    syncGiscusTheme();
    if (persist) {
      try {
        localStorage.setItem("theme", next);
      } catch (error) {}
    }
  };
  applyThemeMode(saved, false);

  if (toggle) {
    toggle.addEventListener("click", () => {
      const current = normalizeThemeMode(root.dataset.themeMode);
      const next = themeModes[(themeModes.indexOf(current) + 1) % themeModes.length];
      applyThemeMode(next, true);
    });
  }
  if (themeQuery) {
    const syncSystemTheme = () => {
      if (normalizeThemeMode(root.dataset.themeMode) === "system") applyThemeMode("system", false);
    };
    if (themeQuery.addEventListener) {
      themeQuery.addEventListener("change", syncSystemTheme);
    } else if (themeQuery.addListener) {
      themeQuery.addListener(syncSystemTheme);
    }
  }

  document.querySelectorAll("[data-site-uptime]").forEach((node) => {
    const startValue = node.getAttribute("data-site-start") || "2017-04-18";
    const start = new Date(`${startValue}T00:00:00+08:00`);
    if (Number.isNaN(start.getTime())) return;
    const days = Math.max(0, Math.floor((Date.now() - start.getTime()) / 86400000));
    node.textContent = String(days);
  });

  const giscusBlocks = Array.from(document.querySelectorAll("[data-giscus-comments]"));
  const loadGiscusBlock = (block) => {
    if (!block || block.dataset.giscusState) return;
    const mount = block.querySelector("[data-giscus-mount]");
    if (!mount) return;
    block.dataset.giscusState = "loading";
    block.dataset.commentRegion = "global";
    const note = block.querySelector("[data-mainland-comment-note]");
    if (note) note.hidden = true;
    const fallback = block.querySelector("[data-global-discussion-link]");
    fallback.hidden = false;
    // An iframe load event also fires for some blocked pages. Wait for the widget itself.
    window.addEventListener("message", (event) => {
      const frame = mount.querySelector("iframe.giscus-frame");
      if (event.origin !== "https://giscus.app" || !frame || event.source !== frame.contentWindow) return;
      const payload = event.data && event.data.giscus;
      if (!payload) return;
      if (payload.error && !String(payload.error).includes("Discussion not found")) {
        block.dataset.giscusState = "failed";
        fallback.hidden = false;
      } else if (payload.discussion || (block.dataset.giscusState !== "failed" && Number(payload.resizeHeight) > 0)) {
        block.dataset.giscusState = "ready";
        fallback.hidden = true;
      }
    });
    mount.hidden = false;
    const script = document.createElement("script");
    const attrs = {
      src: "https://giscus.app/client.js",
      "data-repo": "xyjigsaw/omegaxyz",
      "data-repo-id": "R_kgDOSpZVLg",
      "data-category": "Comments",
      "data-category-id": "DIC_kwDOSpZVLs4C-SeJ",
      "data-mapping": "specific",
      "data-term": block.dataset.giscusTerm || "",
      "data-strict": "0",
      "data-reactions-enabled": "1",
      "data-emit-metadata": "1",
      "data-input-position": "top",
      "data-default-comment-order": "newest",
      "data-theme": giscusTheme(),
      "data-lang": block.dataset.giscusLang || (root.lang === "en" ? "en" : "zh-CN"),
      crossorigin: "anonymous"
    };
    Object.entries(attrs).forEach(([name, value]) => script.setAttribute(name, value));
    script.async = true;
    script.addEventListener("error", () => { block.dataset.giscusState = "failed"; });
    mount.appendChild(script);
  };
  const ipCards = Array.from(document.querySelectorAll("[data-ip-card]"));
  if (ipCards.length || giscusBlocks.length) {
    const lookup = async (url) => {
      const controller = new AbortController();
      const timeout = setTimeout(() => controller.abort(), 4500);
      try {
        const response = await fetch(url, { cache: "no-store", signal: controller.signal });
        if (!response.ok) throw new Error("Region lookup failed");
        const data = await response.json();
        const code = String(data.country_code || data.country || "").toUpperCase();
        if (data.error || !/^[A-Z]{2}$/.test(code) || ["ZZ", "XX", "T1"].includes(code)) throw new Error("Unknown region");
        const name = new Intl.DisplayNames([root.lang || "zh"], { type: "region", fallback: "none" }).of(code);
        if (!name) throw new Error("Unknown region");
        return { ip: data.ip || data.query, country: data.country_name || name, code };
      } finally {
        clearTimeout(timeout);
      }
    };
    const renderIpInfo = (data) => {
      const text = [data.ip, data.country].filter(Boolean).join(" · ");
      if (data.code !== "CN") giscusBlocks.forEach(loadGiscusBlock);
      ipCards.forEach((card) => {
        const status = card.querySelector("[data-ip-status]");
        if (status) status.textContent = text || (root.lang === "en" ? "IP unavailable." : "暂时无法识别 IP。");
      });
    };
    const renderIpError = () => {
      ipCards.forEach((card) => {
        const status = card.querySelector("[data-ip-status]");
        if (status) status.textContent = root.lang === "en"
          ? "IP and country/region are temporarily unavailable."
          : "暂时无法识别 IP 与国家/地区。";
      });
    };
    lookup("https://ipapi.co/json/")
      .catch(() => lookup("https://api.country.is/"))
      .then(renderIpInfo)
      .catch(renderIpError);
  }

  const productKey = value => value.normalize("NFKC").toLowerCase().replace(/[\s-]+/g, "");
  // Learn word boundaries from the catalog and bilingual topic names, not a hand-written list.
  const compounds = new Map();
  const rememberName = value => {
    if (!value || !/^[a-z0-9]+(?:[ -]+[a-z0-9]+)*$/i.test(value)) return;
    const words = value.replace(/([a-z]{2})([A-Z])/g, "$1 $2")
      .replace(/([A-Z])([A-Z][a-z])/g, "$1 $2").toLowerCase().split(/[ -]+/);
    if (words.length < 2) return;
    // Match while typing too: "menub" should behave like "menu b".
    for (let i = 1; i < words.length; i++) {
      const head = words.slice(0, i);
      for (let n = 1; n <= words[i].length; n++) {
        const prefix = [...head, words[i].slice(0, n)];
        const joined = prefix.join("");
        if (!compounds.has(joined)) compounds.set(joined, prefix);
      }
    }
  };

  function searchQuery(q) {
    const literal = value => value.replace(/[.*+?^{}$()|[\]\\]/g, "\\$&");
    // Treat single-letter language names such as C and R as words, not arbitrary substrings.
    const term = value => /^[a-z]$/i.test(value) ? "\\b" + literal(value) + "\\b" : literal(value);
    const tokens = q.toLowerCase().split(/\s+/)
      .flatMap(w => compounds.get(productKey(w)) || [w]);
    const words = [...new Set(tokens)];
    const phrase = tokens.map((w, i) => {
      const sep = i && /[a-z0-9]$/.test(tokens[i-1]) && /^[a-z0-9]/.test(w) ? "[\\s-]*" : "\\s+";
      return (i ? sep : "") + (tokens.length === 1 ? term(w) : literal(w));
    }).join("");
    const matcher = new RegExp(phrase, "i");
    const exact = new RegExp("^(?:" + phrase + ")$", "i");
    const parts = words.map(w => new RegExp(term(w), "i"));
    const pattern = new RegExp([phrase, ...words.sort((a,b) => b.length-a.length).map(term)].join("|"), "gi");
    const matchesWords = fields => parts.length > 1 && parts.every(rx => fields.some(field => rx.test(field)));
    return { matcher, exact, pattern, matchesWords };
  }

  document.querySelectorAll("[data-archive]").forEach((archive) => {
    JSON.parse(archive.dataset.searchNames || "[]").forEach(rememberName);
    const query = archive.querySelector("[data-archive-query]");
    const sort = archive.querySelector("[data-archive-sort]");
    const list = archive.querySelector(".archive-index");
    const count = archive.querySelector("[data-archive-count]");
    const empty = archive.querySelector("[data-archive-empty]");
    const chips = archive.querySelectorAll("[data-archive-term]");
    const items = Array.from(list.children, (node) => ({
      node, fields: [node.dataset.title, node.dataset.topics, node.dataset.search],
      date: node.dataset.date, title: node.dataset.title,
      comments: Number(node.dataset.comments || 0),
      category: node.dataset.categories.split(/\s+/), tag: node.dataset.tags.split(/\s+/),
      pinned: node.dataset.pinned === "true", priority: Number(node.dataset.pinOrder || 0)
    }));
    let kind = "", term = "", order = "featured", activeMonth = "", through = "";
    const cutoff = archive.querySelector("[data-through-clear]");
    const datedTags = cutoff ? Array.from(chips).filter(b=>b.dataset.archiveKind==="tag").map(b=>({
      slug:b.dataset.archiveTerm, count:b.querySelector("span"), total:b.querySelector("span").textContent
    })) : [];
    let countedThrough=null;
    const chartYear = archive.querySelector("[data-chart-year]");
    if (chartYear) chartYear.disabled = false;
    const yearLabel = (year, n) => root.lang === "en" ? year + " (" + n + ")" : year + "（" + n + "）";
    // Match the build's UTC+8 calendar even for a cached page opened after New Year.
    const siteYear = () => String(new Date(Date.now() + 8 * 3600000).getUTCFullYear());
    let defaultYear = chartYear?.value;
    const syncChartYears = () => {
      const current = siteYear();
      for (let y = Number(chartYear.options[0].value) + 1; y <= Number(current); y++) {
        chartYear.add(new Option(yearLabel(y, 0), String(y)), 0);
      }
      if (Array.from(chartYear.options).some(o => o.value === current)) defaultYear = current;
    };
    const monthBars = archive.querySelectorAll("[data-month]");
    monthBars.forEach((bar) => { bar.disabled = false; });
    const filter = () => {
      const text = query.value.trim();
      const parsed = text && searchQuery(text);
      let visible = 0;
      const months = Array(12).fill(0);
      const annual = new Map();
      if(cutoff && countedThrough!==through){
        const counts=new Map();
        if(through)for(const item of items){
          if(item.node.dataset.entryType!=="post" || item.date.slice(0,4)>through)continue;
          for(const slug of item.tag)counts.set(slug,(counts.get(slug)||0)+1);
        }
        for(const tag of datedTags)tag.count.textContent=through?(counts.get(tag.slug)||0):tag.total;
        countedThrough=through;
      }
      items.forEach((item) => {
        const matchesTerms = (!term || item[kind].includes(term)) && (!parsed ||
          item.fields.some(field => parsed.matcher.test(field)) || parsed.matchesWords(item.fields)
          || item.category.includes(text.toLowerCase()) || item.tag.includes(text.toLowerCase()));
        // Count before applying the month so the other bars remain useful as filters.
        if (matchesTerms && chartYear) {
          const year = item.date.slice(0, 4);
          annual.set(year, (annual.get(year) || 0) + 1);
          if (year === chartYear.value) months[Number(item.date.slice(5, 7)) - 1]++;
        }
        const show = matchesTerms && (!activeMonth || item.date.startsWith(activeMonth + "-"))
          && (!through || (item.node.dataset.entryType === "post" && item.date.slice(0,4) <= through));
        if (item.node.hidden === show) item.node.hidden = !show;
        if (show) visible++;
      });
      if (chartYear) {
        for (const option of chartYear.options) {
          const label = yearLabel(option.value, annual.get(option.value) || 0);
          if (option.text !== label) option.text = label;
        }
      }
      const peak = Math.max(1, ...months);
      monthBars.forEach((bar, i) => {
        const n = months[i];
        const month = chartYear.value + "-" + bar.dataset.month;
        bar.dataset.count = n;
        bar.setAttribute("aria-pressed", String(activeMonth === month));
        bar.style.setProperty("--level", n / peak);
        bar.querySelector("b").textContent = n;
        bar.title = month + (root.lang === "en" ? ": " + n + (n === 1 ? " post" : " posts") : "：" + n + " 篇");
        bar.setAttribute("aria-label", bar.title);
      });
      count.textContent = visible;
      empty.hidden = visible !== 0;
    };
    const reorder = () => {
      if (sort.value === order) return;
      order = sort.value;
      const sorted = items.slice().sort((a, b) => {
        if (order === "featured") {
          if (a.pinned !== b.pinned) return a.pinned ? -1 : 1;
          if (a.pinned && a.priority !== b.priority) return a.priority - b.priority;
        }
        if (order === "oldest") return a.date.localeCompare(b.date);
        if (order === "comments" && a.comments !== b.comments) return b.comments - a.comments;
        if (order === "title") return a.title.localeCompare(b.title, root.lang);
        return b.date.localeCompare(a.date);
      });
      const fragment = document.createDocumentFragment();
      sorted.forEach(({ node }) => fragment.appendChild(node));
      list.appendChild(fragment);
    };
    const languageLink = document.querySelector(".nav-lang");
    const setParams = (url) => {
      ["q", "tag", "category", "sort"].forEach((key) => url.searchParams.delete(key));
      if (query.value.trim()) url.searchParams.set("q", query.value.trim());
      if (term) url.searchParams.set(kind, term);
      if(cutoff){if(through)url.searchParams.set("through",through);else url.searchParams.delete("through");}
      if (chartYear) {
        url.searchParams.delete("month");
        url.searchParams.delete("year");
        if (activeMonth) url.searchParams.set("month", activeMonth);
        else if (chartYear.value !== defaultYear) url.searchParams.set("year", chartYear.value);
      }
      if (sort.value !== "featured") url.searchParams.set("sort", sort.value);
      return url.href;
    };
    const syncLanguageLink = () => {
      if (languageLink) languageLink.href = setParams(new URL(languageLink.href));
    };
    const save = (push) => {
      const next = setParams(new URL(location.href));
      if (next !== location.href) history[push ? "pushState" : "replaceState"](null, "", next);
      syncLanguageLink();
    };
    const controls = archive.querySelector(".archive-filter-frame .archive-filters");
    const expand = controls?.querySelector("[data-expand-filter]");
    const selectPanel = (panel, expanded = false) => {
      if (!controls) return;
      controls.dataset.panel = panel;
      controls.classList.toggle("expanded", expanded);
      for (const button of controls.querySelectorAll("[data-filter-panel]")) {
        button.setAttribute("aria-pressed", String(button.dataset.filterPanel === panel));
        button.classList.toggle("has-filter", button.dataset.filterPanel === kind);
      }
      expand.setAttribute("aria-expanded", String(expanded));
      expand.setAttribute("aria-controls", panel === "tag" ? "filter-tags" : "filter-categories");
      expand.textContent = root.lang === "en" ? (expanded ? "Less" : "More") : (expanded ? "收起" : "展开");
    };
    controls?.addEventListener("click", event => {
      const tab = event.target.closest("[data-filter-panel]");
      if (tab) selectPanel(tab.dataset.filterPanel);
      if (event.target === expand) selectPanel(controls.dataset.panel, !controls.classList.contains("expanded"));
    });
    const markChips = () => {
      chips.forEach((button) => {
        const active = button.dataset.archiveKind === kind && button.dataset.archiveTerm === term && (term !== "" || !activeMonth);
        button.classList.toggle("is-active", active);
        button.setAttribute("aria-pressed", String(active));
      });
    };
    const restore = () => {
      const params = new URLSearchParams(location.search);
      if(cutoff){
        through=/^\d{4}$/.test(params.get("through") || "")?params.get("through"):"";
        cutoff.hidden=!through;
        cutoff.textContent=root.lang==="en"?"Through "+through+" ×":"截至 "+through+" 年 ×";
        cutoff.title=root.lang==="en"?"Clear year limit":"清除年份限制";
      }
      query.value = params.get("q") || "";
      const selected = Array.from(chips).find(({ dataset }) =>
        dataset.archiveTerm && params.get(dataset.archiveKind) === dataset.archiveTerm);
      kind = selected ? selected.dataset.archiveKind : "";
      term = selected ? selected.dataset.archiveTerm : "";
      const requested = params.get("sort");
      sort.value = Array.from(sort.options).some((o) => o.value === requested) ? requested : "featured";
      if (chartYear) {
        syncChartYears();
        const month = params.get("month") || "";
        const years = Array.from(chartYear.options, (o) => o.value);
        activeMonth = /^\d{4}-(0[1-9]|1[0-2])$/.test(month) && years.includes(month.slice(0, 4)) ? month : "";
        chartYear.value = activeMonth ? activeMonth.slice(0, 4) : years.includes(params.get("year")) ? params.get("year") : defaultYear;
      }
      selectPanel(kind || "category");
      markChips();
      reorder();
      filter();
      syncLanguageLink();
    };
    archive.addEventListener("click", (event) => {
      if(cutoff && event.target===cutoff){through="";cutoff.hidden=true;filter();save(true);return;}
      const bar = event.target.closest("button[data-month]");
      if (bar) {
        const month = chartYear.value + "-" + bar.dataset.month;
        activeMonth = activeMonth === month ? "" : month;
        markChips();
        filter();
        save(true);
        return;
      }
      const chip = event.target.closest("[data-archive-term]");
      if (!chip) return;
      const same = chip.dataset.archiveKind === kind && chip.dataset.archiveTerm === term;
      kind = same ? "" : chip.dataset.archiveKind;
      term = same ? "" : chip.dataset.archiveTerm;
      if (!chip.dataset.archiveKind) activeMonth = "";
      if (controls) {
        selectPanel(kind || controls.dataset.panel);
        if (term) chip.closest(".filter-group").scrollTop = 0;
      }
      markChips();
      filter();
      save(true);
    });
    query.addEventListener("input", () => { filter(); save(false); });
    chartYear?.addEventListener("change", () => {
      activeMonth = "";
      markChips();
      filter();
      save(true);
    });
    sort.addEventListener("change", () => { reorder(); save(true); });
    window.addEventListener("popstate", restore);
    if (chartYear) document.addEventListener("visibilitychange", () => {
      if (!document.hidden && siteYear() !== defaultYear) restore();
    });
    restore();
  });

  const classifyArticleImages = () => {
    document.querySelectorAll(".article-content img").forEach((img) => {
      const apply = () => {
        const w = Number(img.getAttribute("width")) || img.naturalWidth || 0;
        const h = Number(img.getAttribute("height")) || img.naturalHeight || 0;
        if (!w || !h) return;
        const ratio = w / h;
        img.classList.toggle("image-portrait", ratio < 0.78);
        img.classList.toggle("image-wide", ratio > 1.45);
        img.classList.toggle("image-small", w <= 420);
      };
      apply();
      if (!img.complete) img.addEventListener("load", apply, { once: true });
    });
  };
  classifyArticleImages();

  document.querySelectorAll("[data-toc]").forEach((box) => {
    if (box.closest("[data-post-reader]")) return;
    const content = document.querySelector(".article-content");
    if (!content) return;
    // Old WordPress bodies also use h1 for sections. Keep the h2/h3 numbering
    // independent so their previously shared #section-N links continue to work.
    let section = 0, legacy = 0;
    const headings = [...content.querySelectorAll("h1,h2,h3")].filter(h => {
      const id = h.tagName === "H1" ? "heading-" + (++legacy) : "section-" + (++section);
      if (!h.textContent.trim() || h.closest("pre, code, template, nav, [hidden]")) return false;
      if (!h.id) {
        let unique = id, suffix = 1;
        while (document.getElementById(unique)) unique = id + "-" + (++suffix);
        h.id = unique;
      }
      h.dataset.readerHeading = "";
      return true;
    });
    if (!headings.length) {
      const sidebar = box.closest(".sidebar");
      const layoutEl = box.closest(".layout");
      const tocBox = box.closest(".side-box") || box;
      tocBox.remove();
      if (sidebar && !sidebar.children.length) {
        sidebar.remove();
        layoutEl?.classList.add("layout-solo");
      }
      return;
    }
    const root = document.createElement("ol");
    root.className = "toc-list";
    let subList = null;
    let parentItem = null;
    headings.forEach((heading) => {
      const item = document.createElement("li");
      const link = document.createElement("a");
      link.href = "#" + heading.id;
      link.textContent = heading.textContent;
      item.appendChild(link);
      if (heading.tagName !== "H3") {
        parentItem = item;
        subList = null;
        root.appendChild(item);
      } else if (parentItem) {
        if (!subList) {
          const details = document.createElement("details");
          const summary = document.createElement("summary");
          const parentLink = parentItem.children[0];
          const sectionTitle = parentLink.textContent;
          const zh = document.documentElement.lang === "zh";
          summary.textContent = sectionTitle;
          summary.setAttribute("aria-label", zh
            ? "展开或收起“" + sectionTitle + "”的下级章节"
            : "Toggle headings under “" + sectionTitle + "”");
          details.appendChild(summary);
          subList = document.createElement("ol");
          details.appendChild(subList);
          parentLink.remove();
          parentItem.classList.add("toc-parent");
          parentItem.appendChild(details);
          // Keep navigation outside summary so it never also toggles details.
          parentLink.textContent = "";
          const jumpIcon = document.createElementNS("http://www.w3.org/2000/svg", "svg");
          jumpIcon.setAttribute("viewBox", "0 0 16 16");
          jumpIcon.setAttribute("width", "14");
          jumpIcon.setAttribute("height", "14");
          jumpIcon.setAttribute("aria-hidden", "true");
          jumpIcon.setAttribute("focusable", "false");
          const jumpPath = document.createElementNS("http://www.w3.org/2000/svg", "path");
          jumpPath.setAttribute("d", "M4 12 12 4M5 4h7v7");
          jumpPath.setAttribute("fill", "none");
          jumpPath.setAttribute("stroke", "currentColor");
          jumpPath.setAttribute("stroke-width", "1.5");
          jumpPath.setAttribute("stroke-linecap", "round");
          jumpPath.setAttribute("stroke-linejoin", "round");
          jumpIcon.appendChild(jumpPath);
          parentLink.appendChild(jumpIcon);
          parentLink.classList.add("toc-section-link");
          const jumpLabel = (zh ? "跳转正文：" : "Go to section: ") + sectionTitle;
          parentLink.setAttribute("aria-label", jumpLabel);
          parentLink.setAttribute("title", jumpLabel);
          parentItem.appendChild(parentLink);
        }
        subList.appendChild(item);
      } else {
        root.appendChild(item);
      }
    });
    box.appendChild(root);
    // Scrollspy: highlight the TOC entry for the section currently near the top.
    if ("IntersectionObserver" in window) {
      const tocLinks = {};
      root.querySelectorAll("a").forEach((a) => { tocLinks[a.getAttribute("href").slice(1)] = a; });
      const obs = new IntersectionObserver((entries) => {
        entries.forEach((e) => {
          if (!e.isIntersecting) return;
          const a = tocLinks[e.target.id];
          if (!a) return;
          root.querySelectorAll("a.is-active, summary.is-active").forEach((x) => x.classList.remove("is-active"));
          a.classList.add("is-active");
          if (a.classList.contains("toc-section-link")) {
            const summary = a.closest(".toc-parent").querySelector("summary");
            if (summary) summary.classList.add("is-active");
          }
        });
      }, { rootMargin: "0px 0px -78% 0px" });
      headings.forEach((h) => obs.observe(h));
    }
  });

  // Local, reversible reading controls; no cross-page preference is persisted.
  document.querySelectorAll(".layout > .article").forEach((article) => {
    const content = article.querySelector(".article-content");
    if (!content || article.querySelector(".article-reading-controls")) return;
    const layout = article.closest(".layout");
    const panelSelector = article.matches("[data-post-reader]") ? ".sidebar [data-toc]" : "[data-toc]";
    const tocPanels = [...new Set(Array.from(layout.querySelectorAll(panelSelector))
      .filter((toc) => toc.children.length)
      .map((toc) => toc.closest(".side-box") || toc))];
    const zh = document.documentElement.lang === "zh";
    const controls = document.createElement("div");
    controls.className = "article-reading-controls";
    controls.setAttribute("role", "group");
    controls.setAttribute("aria-label", zh ? "阅读设置" : "Reading options");
    if (tocPanels.length) {
      tocPanels.forEach((panel, index) => {
        if (!panel.id) panel.id = "article-toc-panel-" + (index + 1);
      });
      let contentsVisible = true;
      const toggle = document.createElement("button");
      toggle.type = "button";
      toggle.setAttribute("aria-controls", tocPanels.map((panel) => panel.id).join(" "));
      toggle.setAttribute("aria-expanded", "true");
      toggle.textContent = zh ? "隐藏目录" : "Hide contents";
      toggle.addEventListener("click", () => {
        contentsVisible = !contentsVisible;
        tocPanels.forEach((panel) => { panel.hidden = !contentsVisible; });
        toggle.setAttribute("aria-expanded", String(contentsVisible));
        toggle.textContent = !contentsVisible
          ? (zh ? "显示目录" : "Show contents")
          : (zh ? "隐藏目录" : "Hide contents");
      });
      controls.appendChild(toggle);
    }
    const wide = document.createElement("button");
    wide.className = "wide-toggle";
    wide.type = "button";
    wide.setAttribute("aria-pressed", "false");
    wide.textContent = zh ? "宽屏阅读" : "Wide view";
    wide.addEventListener("click", () => {
      const expanded = layout.classList.toggle("article-wide");
      wide.setAttribute("aria-pressed", String(expanded));
      wide.textContent = expanded
        ? (zh ? "标准宽度" : "Standard width")
        : (zh ? "宽屏阅读" : "Wide view");
    });
    controls.appendChild(wide);
    const toolbar = article.querySelector(":scope > .reader-toolbar");
    if (toolbar) toolbar.prepend(controls);
    else article.insertBefore(controls, content);
  });

  const search = document.querySelector(".search-box[data-search]");
  if (search) {
    const input = search.querySelector("input");
    const results = search.querySelector("[data-search-results]");
    const recent = document.querySelector("[data-search-recent]");
    const en = root.lang === "en";
    const filters = [...search.querySelectorAll("[data-search-kind]")];
    const products = [...search.querySelectorAll("template[data-product-name]")].filter(t => t.lang === root.lang)
      .map(template => ({kind: "product", title: template.dataset.productName, key: productKey(template.dataset.productName), template}));
    const labels = en ? { post: "Post", page: "Page", category: "Category", tag: "Tag", product: "Product" }
      : { post: "文章", page: "页面", category: "分类", tag: "标签", product: "产品" };
    const indexPath = (en && search.dataset.searchEn) || search.dataset.search;
    if (en && search.dataset.searchEn) {
      search.action = search.dataset.enAction;
      input.placeholder = "Search posts, pages, topics and products…";
      input.setAttribute("aria-label", "Search");
    }
    const status = document.createElement("p");
    status.className = "search-feedback";
    status.setAttribute("role", "status");
    const more = document.createElement("button");
    more.type = "button";
    more.className = "search-more";
    let index = [], ranked = [], matches = [], shown = 0, state = "idle", kind = "all";
    let pattern;
    const isTerm = (item) => item.kind === "category" || item.kind === "tag";
    const highlighted = (tag, value) => {
      const node = document.createElement(tag);
      let last = 0;
      for (const hit of value.matchAll(pattern)) {
        const mark = document.createElement("mark");
        mark.textContent = hit[0];
        node.append(value.slice(last, hit.index), mark);
        last = hit.index + hit[0].length;
      }
      node.append(value.slice(last));
      return node;
    };
    const termCount = (item) => {
      const parts = [];
      if (item.posts) parts.push(en ? item.posts + (item.posts === 1 ? " post" : " posts") : item.posts + " 篇文章");
      if (item.pages) parts.push(en ? item.pages + (item.pages === 1 ? " page" : " pages") : item.pages + " 个页面");
      return parts.join(" · ");
    };
    const sentences = typeof Intl.Segmenter === "function"
      ? new Intl.Segmenter(en ? "en" : "zh", {granularity: "sentence"}) : null;
    const excerptSnippet = (item) => {
      // Clean only the visible preview. Keep the original excerpt searchable, including math.
      let excerpt = (item.excerpt || "")
        .replace(/\\\[[\s\S]*?(?:\\\]|$)|\\\([\s\S]*?(?:\\\)|$)|\$\$[\s\S]*?(?:\$\$|$)|\[latex\][\s\S]*?(?:\[\/latex\]|$)/gi, " ")
        .replace(/(^|[^\\])\$(?![\s$])[^$\n]*?[^\s$]\$(?!\d)/g, "$1 ")
        .replace(/\$\\[a-z]+[^$]*$/i, " ")
        .replace(/\s+/gu, " ").trim();
      // Imported summaries sometimes put a heading immediately before the same opening words.
      excerpt = excerpt.replace(/^(.{3,64}?)\s+(?=\1)/iu, "");
      if (excerpt.toLowerCase().startsWith(item.title.toLowerCase())) {
        const tail = excerpt.slice(item.title.length);
        if (!tail || /^(?:\s*[:：|]|\s+[-–—]\s)/u.test(tail)) {
          excerpt = tail.replace(/^[\s:：|–—-]+/u, "");
        }
      }
      if (!excerpt || /^[\s.…:：;；,，。]+$/u.test(excerpt)) return "";
      const parts = sentences ? Array.from(sentences.segment(excerpt), part => part.segment)
        : excerpt.match(/[^。！？.!?]+[。！？.!?]*\s*/gu) || [excerpt];
      const selected = parts.findIndex(part => part.search(pattern) >= 0);
      if (selected > 0) excerpt = parts.slice(selected).join("").trim();
      const hit = excerpt.search(pattern);
      if (hit <= 32) return excerpt;
      // Keep the match near the start of the visible lines, with a little preceding context.
      let start = hit - 18;
      const boundary = excerpt.slice(start, hit).search(/\s/u);
      if (boundary !== -1) start += boundary + 1;
      if (/[\uDC00-\uDFFF]/u.test(excerpt[start])) start++;
      return "…" + excerpt.slice(start);
    };
    const appendMatches = (moveFocus) => {
      more.remove();
      const batch = matches.slice(shown, shown + 12);
      const fragment = document.createDocumentFragment();
      let first;
      batch.forEach((item) => {
        if (item.kind === "product") {
          const card = item.template.content.firstElementChild.cloneNode(true);
          card.querySelector("strong").replaceWith(highlighted("strong", item.title));
          fragment.append(card);
          if (!first) first = card.querySelector("a");
          return;
        }
        const link = document.createElement("a");
        link.href = item.url;
        const title = highlighted("strong", item.title);
        const badge = document.createElement("span");
        badge.className = "search-kind";
        badge.textContent = labels[item.kind];
        if (isTerm(item)) {
          link.className = "search-term search-" + item.kind;
          const names = document.createElement("div");
          names.className = "search-term-names";
          names.append(title);
          if (item.alternate.toLowerCase() !== item.title.toLowerCase()) {
            const alternate = highlighted("span", item.alternate);
            alternate.lang = en ? "zh" : "en";
            names.append(alternate);
          }
          const count = document.createElement("small");
          count.textContent = termCount(item);
          link.append(badge, names, count);
        } else {
          link.className = "search-entry search-entry-" + item.kind;
          const heading = document.createElement("div");
          heading.className = "search-entry-heading";
          heading.append(badge, title);
          if (item.kind === "post" && item.published) {
            const year = document.createElement("time");
            year.dateTime = item.published;
            year.textContent = item.published.slice(0, 4);
            heading.append(year);
          }
          link.append(heading);
          const preview = excerptSnippet(item);
          if (preview) {
            const snippet = highlighted("span", preview);
            snippet.className = "search-snippet";
            link.append(snippet);
          }
        }
        fragment.append(link);
        if (!first) first = link;
      });
      results.append(fragment);
      shown += batch.length;
      status.textContent = matches.length ? (en ? "Showing " + shown + " of " + matches.length + " results" : "共 " + matches.length + " 条结果，已显示 " + shown + " 条")
        : ranked.length ? (en ? "No matches of this type." : "该类型没有匹配结果。")
        : (en ? "No results. Try a different keyword." : "没有找到结果，换个关键词试试。");
      if (shown < matches.length) {
        more.textContent = en ? "Show more results" : "显示更多结果";
        results.append(more);
      }
      if (moveFocus && first) first.focus();
    };
    const showKind = () => {
      matches = kind === "all" ? ranked : ranked.filter((item) => item.kind === kind);
      shown = 0;
      results.replaceChildren(status);
      appendMatches(false);
    };
    const updateCounts = (known) => {
      if (!filters.length) return;
      const counts = { all: ranked.length, post: 0, page: 0, category: 0, tag: 0, product: 0 };
      for (const item of ranked) counts[item.kind]++;
      for (const button of filters) {
        button.querySelector("[data-count]").textContent = known ? counts[button.dataset.searchKind] : "…";
      }
    };
    const render = () => {
      const q = input.value.trim();
      if (recent) recent.hidden = Boolean(q);
      results.replaceChildren();
      ranked = [];
      if (!q) { updateCounts(true); return; }
      results.append(status);
      if (state !== "ready") {
        updateCounts(false);
        status.textContent = state === "error"
          ? (en ? "Search could not load." : "搜索暂时无法加载。")
          : (en ? "Loading search…" : "正在加载搜索…");
        if (state === "error") {
          more.textContent = en ? "Retry" : "重试";
          results.append(more);
        }
        return;
      }
      const parsed = searchQuery(q);
      const { matcher, exact, matchesWords } = parsed;
      pattern = parsed.pattern;
      const exactTerms = [], partialTerms = [], exactTitles = [], inTitle = [], inOther = [];
      const mixedTitle = [], mixedFields = [];
      index.forEach((item) => {
        if (isTerm(item)) {
          const names = [item.title, item.alternate, item.slug];
          if (names.some(name => exact.test(name))) exactTerms.push(item);
          else if (names.some((name) => matcher.test(name))) partialTerms.push(item);
          else if (matchesWords(names)) mixedFields.push(item);
        } else if (exact.test(item.title)) exactTitles.push(item);
        else if (matcher.test(item.title)) inTitle.push(item);
        else if (matcher.test(item.tags) || matcher.test(item.excerpt)) inOther.push(item);
        else if (matchesWords([item.title])) mixedTitle.push(item);
        else if (matchesWords([item.title, item.tags, item.excerpt])) mixedFields.push(item);
      });
      partialTerms.sort((a, b) => (b.posts + b.pages) - (a.posts + a.pages));
      const name = productKey(q);
      const exactProducts = products.filter(p => p.key === name);
      const partialProducts = name.length >= 2 ? products.filter(p => p.key !== name && p.key.includes(name)) : [];
      ranked = exactProducts.concat(exactTerms, exactTitles, partialProducts, partialTerms.slice(0, 3),
        inTitle, partialTerms.slice(3), inOther, mixedTitle, mixedFields);
      updateCounts(true);
      showKind();
    };
    const loadIndex = async () => {
      if (state === "loading" || state === "ready") return;
      state = "loading";
      render();
      try {
        const response = await fetch(indexPath);
        if (!response.ok) throw new Error("Search index unavailable");
        index = await response.json();
        if (!Array.isArray(index)) throw new Error("Invalid search index");
        for (const product of products) rememberName(product.title);
        for (const item of index) {
          if (isTerm(item)) [item.title, item.alternate, item.slug].forEach(rememberName);
        }
        state = "ready";
      } catch (error) {
        state = "error";
      }
      render();
    };
    if (search.classList.contains("home-search")) {
      const hero = search.closest(".omega-hero");
      const header = document.querySelector(".site-header");
      const compact = matchMedia("(pointer: coarse) and (max-width: 700px), (pointer: coarse) and (max-width: 980px) and (max-height: 680px)");
      const viewport = window.visualViewport;
      let docked = false;
      const fit = () => {
        const viewTop = viewport?.offsetTop || 0;
        const top = Math.max(viewTop, header?.getBoundingClientRect().bottom || 0) + 6;
        hero.style.setProperty("--search-top", top + "px");
        hero.style.setProperty("--search-room", Math.max(0, viewTop + (viewport?.height ?? innerHeight) - top - 8) + "px");
      };
      const dock = (active) => {
        if (!hero || docked === active) return;
        docked = active;
        hero.toggleAttribute("data-search-docked", active);
        if (active) {
          fit();
          window.addEventListener("resize", fit);
          viewport?.addEventListener("resize", fit);
          viewport?.addEventListener("scroll", fit);
        } else {
          window.removeEventListener("resize", fit);
          viewport?.removeEventListener("resize", fit);
          viewport?.removeEventListener("scroll", fit);
          hero.style.removeProperty("--search-top");
          hero.style.removeProperty("--search-room");
        }
      };
      const syncDock = () => dock(compact.matches && !results.hidden && Boolean(input.value.trim()));
      let tappingInput = false;
      const close = () => { tappingInput = false; results.hidden = true; dock(false); };
      const outside = (event) => {
        if (!search.contains(event.target)) close();
      };
      document.addEventListener("pointerdown", outside);
      document.addEventListener("focusin", outside);
      compact.addEventListener("change", syncDock);
      window.addEventListener("pagehide", close);
      const open = () => { results.hidden = false; syncDock(); };
      // Moving the field during a tap can deliver the release to a result at the old position.
      input.addEventListener("pointerdown", () => { tappingInput = true; });
      input.addEventListener("pointercancel", () => { tappingInput = false; });
      input.addEventListener("click", () => { tappingInput = false; open(); });
      search.addEventListener("focusin", () => { if (!tappingInput) open(); });
      input.addEventListener("input", open);
      search.addEventListener("keydown", (event) => {
        if (event.key !== "Escape") return;
        event.preventDefault();
        input.focus();
        close();
      });
    }
    more.addEventListener("click", () => state === "error" ? loadIndex() : appendMatches(true));
    input.addEventListener("focus", loadIndex, { once: true });
    input.addEventListener("input", () => state === "idle" ? loadIndex() : render());
    if (search.hasAttribute("data-search-page")) {
      const params = new URLSearchParams(location.search);
      input.value = (params.get("q") || "").trim();
      const selectKind = (value) => {
        kind = Object.hasOwn(labels, value) ? value : "all";
        for (const button of filters) button.setAttribute("aria-pressed", String(button.dataset.searchKind === kind));
      };
      selectKind(params.get("type"));
      const switcher = document.querySelector(".nav-lang");
      const searchUrl = (href) => {
        const url = new URL(href);
        const q = input.value.trim();
        if (q) url.searchParams.set("q", q);
        else url.searchParams.delete("q");
        if (kind !== "all") url.searchParams.set("type", kind);
        else url.searchParams.delete("type");
        return url;
      };
      const syncLanguageLink = () => { if (switcher) switcher.href = searchUrl(switcher.href).href; };
      const syncSearchUrl = () => {
        const next = searchUrl(location.href).href;
        if (next !== location.href) history.replaceState(history.state, "", next);
        syncLanguageLink();
      };
      syncLanguageLink();
      input.addEventListener("input", e => { if (!e.isComposing) syncSearchUrl(); });
      input.addEventListener("compositionend", syncSearchUrl);
      search.addEventListener("formdata", (event) => {
        if (kind !== "all") event.formData.set("type", kind);
      });
      for (const button of filters) button.addEventListener("click", () => {
        selectKind(button.dataset.searchKind);
        if (state === "ready" && input.value.trim()) showKind();
        syncSearchUrl();
      });
      if (input.value) loadIndex();
    }
  }


  const pickIndices = (count, show, random) => {
    const order = Array.from({ length: count }, (_, i) => i);
    if (random) {
      for (let i = order.length - 1; i > 0; i--) {
        const j = Math.floor(Math.random() * (i + 1));
        [order[i], order[j]] = [order[j], order[i]];
      }
    }
    return new Set(order.slice(0, show));
  };

  // Homepage "Latest / Shuffle" tabs — Shuffle draws a random 9 from ALL posts (lazy-loaded).
  const latestSection = document.querySelector("[data-home-latest]");
  if (latestSection) {
    const list = latestSection.querySelector("[data-home-list]");
    const baked = list ? list.innerHTML : "";
    const dataUrl = latestSection.dataset.homeData;
    const SHOW = 9;
    let pool = null;
    let loading = null;
    let selection = 0;
    const buttons = latestSection.querySelectorAll("[data-home-mode]");
    const status = document.createElement("div");
    status.className = "home-list-status";
    status.setAttribute("role", "status");
    list.before(status);
    const setActive = (mode) => buttons.forEach(b => {
      const active = b.dataset.homeMode === mode;
      b.classList.toggle("is-active", active);
      b.setAttribute("aria-pressed", String(active));
    });
    const showRandom = (rows) => {
      const idx = pickIndices(rows.length, SHOW, true);
      list.innerHTML = Array.from(idx).map((i) => rows[i]).join("");
    };
    const loadPool = () => {
      if (pool) return Promise.resolve(pool);
      if (!dataUrl) return Promise.reject();
      if (!loading) loading = fetch(dataUrl).then(r => {
        if (!r.ok) throw Error("Shuffle unavailable");
        return r.json();
      }).then(rows => {
        if (!Array.isArray(rows) || !rows.length) throw Error("Empty shuffle list");
        pool = rows;
        return pool;
      }).finally(() => { loading = null; });
      return loading;
    };
    // Warm the shuffle data in the background so the first "随机" click is instant.
    const prefetch = () => { loadPool().catch(() => {}); };
    if ("requestIdleCallback" in window) requestIdleCallback(prefetch, { timeout: 3000 });
    else window.addEventListener("load", () => setTimeout(prefetch, 1000), { once: true });
    buttons.forEach((btn) => {
      btn.addEventListener("click", async () => {
        const current = ++selection;
        const mode = btn.dataset.homeMode;
        status.textContent = "";
        if (mode !== "random") {
          list.innerHTML = baked;
          setActive("latest");
          return;
        }
        if (!pool) status.textContent = root.lang === "en" ? "Loading…" : "正在加载…";
        try {
          const rows = pool || await loadPool();
          if (current !== selection) return;
          showRandom(rows);
          setActive("random");
          status.textContent = "";
        } catch {
          if (current === selection) status.textContent = root.lang === "en"
            ? "Could not load notes. Select Shuffle to retry." : "未能加载笔记，请再点一次「随机」。";
        }
      });
    });
  }

  // Homepage topic rail: show top categories by default, shuffle to random on refresh.
  const topicSection = document.querySelector("[data-home-topics]");
  if (topicSection) {
    const rail = topicSection.querySelector("[data-topic-rail]");
    const items = rail ? Array.from(rail.children) : [];
    const SHOW = 6;
    const apply = (random) => {
      const keep = pickIndices(items.length, SHOW, random);
      items.forEach((item, i) => { item.style.display = keep.has(i) ? "" : "none"; });
    };
    const refresh = topicSection.querySelector("[data-topic-refresh]");
    if (refresh) refresh.addEventListener("click", () => apply(true));
    apply(false);
  }

  const renderMath = () => {
    if (!window.renderMathInElement) return;
    window.renderMathInElement(document.body, {
      delimiters: [
        { left: "$$", right: "$$", display: true },
        { left: "\\[", right: "\\]", display: true },
        { left: "$", right: "$", display: false },
        { left: "\\(", right: "\\)", display: false }
      ],
      throwOnError: false
    });
  };

  // Floating back-to-top button (appears after scrolling down).
  const toTop = document.createElement("button");
  toTop.type = "button";
  toTop.className = "to-top";
  toTop.setAttribute("aria-label", "Back to top");
  toTop.textContent = "↑";
  document.body.appendChild(toTop);
  toTop.addEventListener("click", () => window.scrollTo({ top: 0, behavior: "smooth" }));
  const toggleToTop = () => toTop.classList.toggle("is-visible", window.scrollY > 600);
  window.addEventListener("scroll", toggleToTop, { passive: true });
  toggleToTop();

  // Wrap article code blocks with a toolbar (copy + collapse). Default expanded.
  const enhanceCodeBlocks = () => {
    const lang = (document.documentElement.lang || "en").slice(0, 2);
    const L = lang === "zh"
      ? { copy: "复制", copied: "已复制", collapse: "折叠", expand: "展开" }
      : { copy: "Copy", copied: "Copied", collapse: "Collapse", expand: "Expand" };
    document.querySelectorAll(".article-content pre").forEach((pre) => {
      if (pre.parentElement && pre.parentElement.classList.contains("code-block")) return;
      const wrap = document.createElement("div");
      wrap.className = "code-block";
      const bar = document.createElement("div");
      bar.className = "code-toolbar";
      const collapseBtn = document.createElement("button");
      collapseBtn.type = "button";
      collapseBtn.className = "code-btn";
      collapseBtn.textContent = L.collapse;
      const copyBtn = document.createElement("button");
      copyBtn.type = "button";
      copyBtn.className = "code-btn";
      copyBtn.textContent = L.copy;
      bar.appendChild(collapseBtn);
      bar.appendChild(copyBtn);
      pre.parentNode.insertBefore(wrap, pre);
      wrap.appendChild(bar);
      wrap.appendChild(pre);
      collapseBtn.addEventListener("click", () => {
        const collapsed = wrap.classList.toggle("is-collapsed");
        collapseBtn.textContent = collapsed ? L.expand : L.collapse;
      });
      copyBtn.addEventListener("click", () => {
        const text = (pre.querySelector("code") || pre).innerText;
        const done = () => {
          copyBtn.textContent = L.copied;
          setTimeout(() => { copyBtn.textContent = L.copy; }, 1500);
        };
        if (navigator.clipboard && navigator.clipboard.writeText) {
          navigator.clipboard.writeText(text).then(done).catch(() => {});
        } else {
          const ta = document.createElement("textarea");
          ta.value = text;
          document.body.appendChild(ta);
          ta.select();
          try { document.execCommand("copy"); done(); } catch (e) {}
          document.body.removeChild(ta);
        }
      });
    });
  };
  enhanceCodeBlocks();

  // Syntax-highlight code blocks once highlight.js (deferred) has loaded.
  const highlightCode = () => {
    if (!window.hljs) return;
    document.querySelectorAll(".article-content pre code").forEach((code) => {
      if (code.dataset.highlighted) return;
      // strip the placeholder language so hljs can auto-detect
      code.className = code.className.replace(/\blanguage-default\b/g, "").trim();
      try { window.hljs.highlightElement(code); } catch (e) {}
    });
  };
  // Deferred reader libraries run before DOMContentLoaded, independently of ads and images.
  const typeset = () => { renderMath(); highlightCode(); };
  if (document.readyState === "complete") typeset();
  else document.addEventListener("DOMContentLoaded", typeset, { once: true });
})();
