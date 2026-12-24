"""Render the bilingual, progressively enhanced iOS exhibition."""
import json
from html import escape
from pathlib import Path


CDN = "https://cdn.omegaxyz.com/"
CATALOG = Path(__file__).resolve().parents[1] / "content/app-gallery.json"
RESEARCH_PRODUCTS = (
    ("idealens", "IdeaLens", "https://idea.acemap.cn/", "https://idea.acemap.cn/idealens-favicon.svg",
     "2026/12/01/idealens-from-connections-to-evidence/",
     "Idea 探索与生成",
     "Idea exploration and generation"),
    ("deepreport", "DeepReport", "https://idea.acemap.cn/#/original-home", "https://idea.acemap.cn/deepreport-favicon.svg",
     "2026/05/29/deepreport-ai-assisted-idea-generation/",
     "从概念关联找选题",
     "Find ideas in concept links"),
    ("acemap", "Acemap", "https://acemap.info/", "https://acemap.info/Acemap/logo.mini.svg", None,
     "论文搜索引擎", "Paper search engine"),
)


def print_art(key):
    # Single-ink prints behind the real app icons: a projection, a signal, and a selection.
    if key == "civ-globe":
        lines = '<g transform="rotate(-22 160 110)"><circle cx="160" cy="110" r="116"/>'
        lines += ''.join(f'<ellipse cx="160" cy="110" rx="{r}" ry="116"/>' for r in (32, 72, 102))
        lines += ''.join(f'<ellipse cx="160" cy="110" rx="116" ry="{r}"/>' for r in (20, 59, 92))
        lines += '</g>'
    elif key == "menu-bar":
        lines = ''.join(f'<path d="M-25 {y} C45 {y},49 {168-i*4},86 {128-i*3} S128 {4+i*4},169 {62+i*3} S210 {172-i*3},252 {112-i*2} S291 {38+i*3},345 {61+i*3}"/>'
                        for i, y in enumerate(range(70, 157, 6)))
    elif key == "idealens":
        lines = '<g transform="translate(160 110)">' + ''.join(
            f'<circle r="{r}"/>' for r in (24, 44, 64, 84, 104)) + '<path d="M57 57l76 76"/></g>'
    elif key == "deepreport":
        lines = ''.join(f'<path d="M{48+i*13} {44-i*5}h132l35 35v110H{48+i*13}z"/>'
                        for i in range(5))
    elif key == "acemap":
        points = ((55, 105), (125, 45), (154, 116), (212, 70), (248, 162), (100, 183))
        lines = '<path d="M55 105l70-60 29 71 58-46 36 92-94-46-54 67-45-78 99 11"/>'
        lines += ''.join(f'<circle cx="{x}" cy="{y}" r="6" fill="currentColor"/>' for x, y in points)
    else:
        lines = '<g transform="rotate(-12 160 110)">'
        for i in range(5):
            x, y = 18 + 14*i, 22 + 10*i
            lines += f'<rect x="{x}" y="{y}" width="{284-28*i}" height="{178-20*i}"/>'
        lines += '<path d="M135 115h50m-25-25v50"/></g>'
    return f'<svg class="exhibit-print" aria-hidden="true" viewBox="0 0 320 220" preserveAspectRatio="xMidYMid slice">{lines}</svg>'


def app_store_url(app, lang):
    return f"https://apps.apple.com/{'cn' if lang == 'zh' else 'us'}/app/{app['store']}"


def app_icon_url(app):
    return CDN + app.get("icon", f"2026/12/app-gallery/{app['key']}-icon.webp")


def products(lang, include_apps):
    if include_apps:
        for app in json.loads(CATALOG.read_text(encoding="utf-8")):
            key = app["key"]
            yield dict(key=key, name=app["name"], home=f"/{lang}/apps/#{key}", direct=app_store_url(app, lang),
                       icon=app_icon_url(app), platform="iOS",
                       caption=app[lang][0], story=app["story"])
    for key, name, url, icon, story, zh, en in RESEARCH_PRODUCTS:
        yield dict(key=key, name=name, home=url, direct=url, icon=icon,
                   platform="Web", caption=zh if lang == "zh" else en, story=story)


def product_shortcuts(site, lang):
    routes = {e["url"].strip("/") for e in site["entries"]}
    zh = lang == "zh"
    templates = []
    for p in products(lang, "apps" in routes):
        story = ""
        if p["story"] and p["story"].strip("/") in routes:
            story = f'<a href="/{lang}/{escape(p["story"])}">{"阅读介绍" if zh else "Read introduction"}</a>'
        action = "App Store" if p["platform"] == "iOS" else ("打开产品" if zh else "Open product")
        templates.append(f'<template data-product-name="{escape(p["name"])}" lang="{lang}">'
                         f'<section class="product-shortcut" aria-label="{"产品直达" if zh else "Product shortcut"}">'
                         f'<img src="{escape(p["icon"])}" width="36" height="36" alt=""><div><strong>{escape(p["name"])}</strong>'
                         f'<div class="product-actions"><a href="{escape(p["direct"])}" target="_blank" rel="noopener noreferrer">'
                         f'{action} <b aria-hidden="true">↗</b></a>{story}</div></div></section></template>')
    return "".join(templates)


def gallery_strip(lang, include_apps=True):
    zh = lang == "zh"
    links = []
    for p in products(lang, include_apps):
        attrs = ' target="_blank" rel="noopener noreferrer"' if p["platform"] == "Web" else ""
        links.append(f'<a data-work="{escape(p["key"])}" href="{escape(p["home"])}"{attrs}><img alt="" width="40" height="40" '
                     f'loading="lazy" decoding="async" src="{escape(p["icon"])}"><span><strong>{escape(p["name"])}</strong>'
                     f'<small>{p["platform"]} · {escape(p["caption"])}</small></span>{print_art(p["key"])}</a>')
    gallery = (f'<a class="works-gallery" href="/{lang}/apps/">{"iOS 应用展墙" if zh else "iOS app gallery"} '
               '<span aria-hidden="true">→</span></a>') if include_apps else ""
    return (f'<section class="band works-strip" aria-labelledby="home-apps"><div class="section-head">'
            f'<h2 id="home-apps">{"产品" if zh else "Products"}</h2>{gallery}</div>'
            f'<div class="works-list">{"".join(links)}</div></section>')


def shot_feedback(lang, article=False):
    zh = lang == "zh"
    if article:
        pending, failed = ("正在加载图片…", "图片未能加载") if zh else ("Loading image…", "Image could not load")
    else:
        pending, failed = ("正在加载截图…", "截图未能加载") if zh else ("Loading screenshot…", "Screenshot could not load")
    return (f'<div class="shot-feedback"><span role="status" data-pending="{pending}" data-failed="{failed}"></span>'
            f'<button type="button" class="shot-retry" hidden>{"重试" if zh else "Retry"}</button></div>')


def shot_dialog(lang, article=False):
    zh = lang == "zh"
    zoom = ""
    original = "打开原图" if zh else "Open original"
    original_content = original + " ↗"
    if article:
        label = "放大图片" if zh else "Zoom image"
        zoom = (f'<button type="button" class="shot-zoom" aria-pressed="false" aria-label="{label}" title="{label}">'
                '<svg viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" stroke-width="1.6" '
                'aria-hidden="true"><circle cx="10" cy="10" r="6.5"/><path d="m15 15 6 6m-14-11h6"/>'
                '<path class="zoom-plus" d="M10 7v6"/></svg></button>')
        original_content = (f'<span>{original}</span><svg aria-hidden="true" width="17" height="17" viewBox="0 0 24 24" '
                            'fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round">'
                            '<path d="M15 3h6v6m0-6-10 10m7-1v7a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V8a2 2 0 0 1 2-2h7"/></svg>')
    return f"""<dialog class="shot-dialog" aria-labelledby="shot-title">
          <header><strong id="shot-title"></strong>{zoom}
            <a class="shot-original" aria-label="{original}" title="{original}" target="_blank" rel="noopener noreferrer">{original_content}</a>
            <button class="shot-close" type="button" aria-label="{'关闭' if zh else 'Close'}" autofocus>×</button></header>
          <div class="shot-frame"><div class="shot-canvas"></div>{shot_feedback(lang, article)}</div>
        </dialog>"""


def gallery_body(lang, title):
    zh = lang == "zh"
    feedback = shot_feedback(lang)
    posters, details = [], []
    apps = json.loads(CATALOG.read_text(encoding="utf-8"))
    for i, app in enumerate(apps, 1):
        key, name = app["key"], escape(app["name"])
        category, headline, description = map(escape, app[lang])
        icon = escape(app_icon_url(app))
        links = []
        numbers = {}
        if not app.get("screens"):
            raise ValueError(f"{CATALOG}: {key} needs at least one screenshot")
        for shot in app["screens"]:
            device = escape(shot["device"])
            numbers[device] = number = numbers.get(device, 0) + 1
            src = CDN + escape(shot["src"])
            full = CDN + escape(shot.get("original", shot["src"]))
            caption = escape(shot[lang])
            selected = ' aria-current="true"' if not links else ''
            if not links:
                first_src, first_full, first_caption = src, full, caption
            links.append(f'<a href="{full}" data-src="{src}" data-alt="{caption}"{selected} '
                         f'target="_blank" rel="noopener noreferrer" title="{caption}" '
                         f'aria-label="{device} {number}: {caption}">{device} <b>{number:02}</b></a>')
        open_label = "打开完整截图" if zh else "Open full screenshot"
        posters.append(f"""
          <a class="exhibit-poster" data-work="{key}" href="#{key}">
            <span class="exhibit-serial" aria-hidden="true">№ {i:02}</span>
            <span class="exhibit-poster-art">{print_art(key)}
              <img src="{icon}" alt="" width="384" height="384" decoding="async"></span>
            <span class="exhibit-label"><strong>{name}</strong><small>{category}</small></span>
            <span class="exhibit-pointer" aria-hidden="true">↓</span>
          </a>""")
        story = f"/{lang}/{app['story']}"
        privacy = f"/{lang}/{key}-privacy/"
        store = app_store_url(app, lang)
        details.append(f"""
          <section class="exhibit-work" data-work="{key}" id="{key}" tabindex="-1" aria-labelledby="name-{key}">
            <div class="exhibit-copy">
              <h2 id="name-{key}">{name}</h2>
              <p class="exhibit-headline">{headline}</p><p class="exhibit-prose">{description}</p>
              <div class="exhibit-links">
                <a class="exhibit-store" href="{store}" target="_blank" rel="noopener noreferrer">App Store <span aria-hidden="true">↗</span></a>
                <a href="{story}">{"设计手记" if zh else "Design notes"}</a>
                <a href="{privacy}">{"隐私政策" if zh else "Privacy"}</a>
              </div>
            </div>
            <figure class="exhibit-view">
              <div class="shot-frame">
              <a class="exhibit-screen" href="{first_full}" target="_blank" rel="noopener noreferrer" title="{open_label}">
                <img src="{first_src}" alt="{first_caption}" loading="lazy" decoding="async"></a>
              {feedback}</div>
              <figcaption>
                <span class="exhibit-caption" aria-live="polite">{first_caption}</span>
                <span class="exhibit-switch" role="group" aria-label="{'设备截图' if zh else 'Device screenshots'}">{''.join(links)}</span>
              </figcaption>
            </figure>
          </section>""")
    return f"""
      <main class="app-gallery wrap">
        <header class="exhibit-mast">
          <p class="exhibit-byline"><span aria-hidden="true"></span>Yi Xu <b>/</b> iPhone &amp; iPad</p>
          <h1>{escape(title)}</h1>
        </header>
        <nav class="exhibit-wall" aria-label="{'展出应用' if zh else 'Exhibited apps'}">{''.join(posters)}</nav>
        <div class="exhibit-works">{''.join(details)}</div>
        {shot_dialog(lang)}
      </main>"""
