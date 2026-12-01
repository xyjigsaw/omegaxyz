"""Render the bilingual, progressively enhanced iOS exhibition."""
import json
from html import escape
from pathlib import Path


CDN = "https://cdn.omegaxyz.com/"
CATALOG = Path(__file__).resolve().parents[1] / "content/app-gallery.json"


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
    else:
        lines = '<g transform="rotate(-12 160 110)">'
        for i in range(5):
            x, y = 18 + 14*i, 22 + 10*i
            lines += f'<rect x="{x}" y="{y}" width="{284-28*i}" height="{178-20*i}"/>'
        lines += '<path d="M135 115h50m-25-25v50"/></g>'
    return f'<svg class="exhibit-print" aria-hidden="true" viewBox="0 0 320 220" preserveAspectRatio="xMidYMid slice">{lines}</svg>'


def gallery_strip(lang):
    links = []
    for app in json.loads(CATALOG.read_text(encoding="utf-8")):
        key = escape(app["key"])
        links.append(f'<a data-work="{key}" href="/{lang}/apps/#{key}"><img alt="" width="40" height="40" '
                     f'loading="lazy" decoding="async" src="{CDN}2026/12/app-gallery/{key}-icon.webp">'
                     f'<span><strong>{escape(app["name"])}</strong><small>{escape(app[lang][0])}</small></span>'
                     f'{print_art(key)}</a>')
    return (f'<section class="band works-strip" aria-labelledby="home-apps"><div class="section-head">'
            f'<h2 id="home-apps">{"iOS 应用" if lang == "zh" else "iOS Apps"}</h2>'
            f'<a class="works-gallery" href="/{lang}/apps/">{"查看展墙" if lang == "zh" else "View gallery"} '
            f'<span aria-hidden="true">→</span></a></div><div class="works-list">{"".join(links)}</div></section>')


def gallery_body(lang, title):
    zh = lang == "zh"
    feedback = (f'<div class="shot-feedback"><span role="status" data-pending="{"正在加载截图…" if zh else "Loading screenshot…"}" '
                f'data-failed="{"截图未能加载" if zh else "Screenshot could not load"}"></span>'
                f'<button type="button" class="shot-retry" hidden>{"重试" if zh else "Retry"}</button></div>')
    posters, details = [], []
    apps = json.loads(CATALOG.read_text(encoding="utf-8"))
    for i, app in enumerate(apps, 1):
        key, name = app["key"], escape(app["name"])
        category, headline, description = map(escape, app[lang])
        icon = CDN + f"2026/12/app-gallery/{key}-icon.webp"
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
        store = f"https://apps.apple.com/{'cn' if zh else 'us'}/app/{app['store']}"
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
        <dialog class="shot-dialog" aria-labelledby="shot-title">
          <header><strong id="shot-title"></strong>
            <a class="shot-original" target="_blank" rel="noopener noreferrer">{"打开原图" if zh else "Open original"} ↗</a>
            <button class="shot-close" type="button" aria-label="{'关闭' if zh else 'Close'}" autofocus>×</button></header>
          <div class="shot-frame"><div class="shot-canvas"></div>{feedback}</div>
        </dialog>
      </main>"""
