"""Static editorial illustrations shared by the homepage and full page directory."""
import math
from collections import Counter
from datetime import date


def yearly_columns(posts):
    counts = Counter(int(post["date"][:4]) for post in posts)
    if not counts:
        return ""
    years = range(min(counts), max(counts) + 1)
    step = min(16, 148 / len(years))
    parts = ['<path class="art-guide" d="M8 82H169M8 57H169M8 32H169"/>']
    for index, year in enumerate(years):
        if not counts[year]:
            continue
        h = 64 * counts[year] / max(counts.values())
        x, w, d = 12 + index * step, step * .58, step * .28
        parts.append(f'<g data-year="{year}" data-count="{counts[year]}">'
                     f'<path class="art-tint" d="M{x:.1f} 82v{-h:.1f}l{d:.1f} {-d:.1f}h{w:.1f}v{h:.1f}l{-d:.1f} {d:.1f}z"/>'
                     f'<path d="M{x:.1f} {82-h:.1f}h{w:.1f}l{d:.1f} {-d:.1f}m{-d:.1f} {d:.1f}v{h:.1f}"/></g>')
    return "".join(parts)


def timeline_trace(events):
    days = sorted(date(*map(int, item["date"].split("."))).toordinal() for item in events)
    if not days:
        return ""
    span = max(1, days[-1] - days[0])
    parts = ['<path d="M9 55H172"/><path class="art-guide" d="M9 19H172M9 83H172"/>']
    for day in sorted(set(days)):
        x = 12 + 152 * (day - days[0]) / span
        parts.append(f'<path d="M{x:.1f} 55v-10"/>')
    # Place a labelled flag at either end of the actual timeline.
    for x, day, y, anchor in ((12, days[0], 27, "start"), (164, days[-1], 76, "end")):
        parts.append(f'<path d="M{x} 55V{y}"/><circle class="art-spot" cx="{x}" cy="55" r="3"/>'
                     f'<text x="{x + (5 if x == 12 else -5)}" y="{y+3}" text-anchor="{anchor}">{date.fromordinal(day).year}</text>')
    return "".join(parts)


def directory_art(route, posts, events):
    if route == "archive":
        art = yearly_columns(posts)
    elif route == "webhistory":
        art = timeline_trace(events)
    elif route == "apps":
        # A perspective drawing of a tablet and a phone, on the same ground plane.
        art = ('<g transform="matrix(1 -.20 .39 .84 -9 25)">'
               '<rect class="art-paper" x="16" y="18" width="105" height="67" rx="5"/>'
               '<rect class="art-paper" x="16" y="14" width="105" height="67" rx="5"/>'
               '<rect class="art-tint" x="22" y="20" width="93" height="55" rx="2"/>'
               '<circle cx="68" cy="47" r="20"/><ellipse cx="68" cy="47" rx="9" ry="20"/>'
               '<path d="M48 47h40m-36-11q16 8 32 0m-32 22q16-8 32 0"/>'
               '<rect class="art-paper" x="112" y="48" width="32" height="49" rx="4"/>'
               '<rect class="art-tint" x="116" y="53" width="24" height="38" rx="2"/><path d="M121 72h4l3-7 3 14 3-7h3"/></g>')
    elif route == "about":
        art = ('<path class="art-guide" d="M16 25h145M16 72h145M38 9v78m40-78v78m58-78v78"/>'
               '<g stroke-width="5" stroke-linecap="square" transform="skewX(-9)">'
               '<path d="M43 25l39 46m1-46L42 71M96 25l18 22 21-22M114 47v24"/></g>'
               '<path d="M21 18h8m-4-4v8m122 56h8m-4-4v8"/>')
    elif route == "privacy":
        art = ''.join(f'<path class="art-paper" d="M27 {y}l61-23 61 23-61 24z"/>' for y in (65, 55, 45))
        art += ('<path class="art-tint" d="M27 35l61-23 61 23-61 24z"/>'
                '<path d="M58 35q30-22 60 0-30 21-60 0z"/><ellipse class="art-spot" cx="88" cy="35" rx="8" ry="5"/>')
    elif route == "comment":
        parts = ['<path class="art-guide" d="M6 48h168M83 9v79"/>']
        for j in range(7):
            pts = []
            for x in range(6, 175, 3):
                amp = 30 * math.exp(-((x - 88) / 48) ** 2)
                y = 39 + j * 3 + amp * math.sin(x / 10.5 + j * .35)
                pts.append(f'{x},{y:.1f}')
            parts.append(f'<polyline points="{" ".join(pts)}"/>')
        art = "".join(parts)
    elif route == "friends":
        art = ('<g transform="rotate(-9 90 50)"><path class="art-guide" d="M12 50h155"/>'
               + ''.join(f'<path d="M13 50H45C65 50 65 {y} 85 {y}H{end}"/>'
                         f'<circle class="art-paper" cx="{end}" cy="{y}" r="3.5"/>'
                         for y, end in ((17, 132), (33, 151), (50, 164), (67, 144), (83, 123)))
               + '<circle class="art-spot" cx="25" cy="50" r="6"/></g>')
    elif route == "makefriends":
        art = ('<g transform="rotate(-10 100 50)"><path class="art-tint" d="M45 39l48-27 47 27v42H45z"/>'
               '<path class="art-paper" d="M58 55V20h67v35l-32 20z"/><path d="M70 31h33m-33 8h23"/>'
               '<path class="art-paper" d="M45 39l48 25 47-25v42H45z"/><path d="M45 81l34-24m61 24l-34-24"/>'
               '</g><path class="art-guide" d="M8 62h30m-23 6h18m115-45h21"/>')
    elif route == "evolutionary-algorithm-navigator":
        art = ('<path class="art-guide" d="M24 15v69m45-69v69m48-69v69"/>'
               '<path d="M24 50L69 28l48-12m-48 12 48 19m-93 3 45 21 48-7m-48 7 48 13"/>'
               + ''.join(f'<circle class="art-tint" cx="{x}" cy="{y}" r="{r}"/>'
                         for x, y, r in ((24,50,6),(69,28,5),(69,71,5),(117,16,3),(117,47,3),(117,64,3),(117,84,3))))
    elif route == "python_navigator":
        art = ('<rect class="art-paper" x="23" y="14" width="133" height="72" rx="4"/>'
               '<path d="M23 29h133m-123-7h3m5 0h3m5 0h3"/>'
               '<path stroke-width="2.4" d="m36 42 5 4-5 4m9-8 5 4-5 4m9-8 5 4-5 4"/>'
               '<path d="M70 46h43M45 61h37m8 0h18M45 71h22"/><path class="art-spot" d="M115 42h5v9h-5z"/>')
    else:
        # Unlisted future pages get a paper folio; app policy pages share it with a distinct imprint.
        imprint = {
            "civ-globe-privacy": '<circle cx="95" cy="54" r="12"/><ellipse cx="95" cy="54" rx="5" ry="12"/><path d="M83 54h24"/>',
            "idevtools-privacy": '<path stroke-width="2" d="m87 46-8 8 8 8m16-16 8 8-8 8m-5-19-6 22"/>',
            "menu-bar-privacy": '<path stroke-width="2" d="M74 56h9l5-10 7 20 7-26 5 16h10"/>',
        }.get(route, '<path d="M75 47h39m-39 7h32m-32 7h22"/>')
        art = ('<g transform="rotate(-7 90 49)"><path class="art-tint" d="M53 20h66l13 13v52H53z"/>'
               '<path class="art-paper" d="M58 14h66l13 13v52H58z"/><path d="M124 14v13h13M70 30h29"/>'
               + imprint + '</g>')
    return f'<svg viewBox="0 0 180 98" aria-hidden="true" focusable="false">{art}</svg>'
