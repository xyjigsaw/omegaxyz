"""Add citable section IDs without reserializing imported WordPress markup."""
import re
import unicodedata
from html import escape

from bs4 import BeautifulSoup

START_TAG = re.compile(r"""(?:[^>"']|"[^"]*"|'[^']*')*>""")
TOC_MARKER = re.compile(r"inline-toc|\[toc\]", re.I)
EMPTY_NAV = re.compile(r"\s*</nav\s*>", re.I)
SHORTCODE_P = re.compile(r"\s*(?:\[toc\]|\[\[toc\]\])\s*</p\s*>", re.I)


def add_sections(markup):
    has_marker = TOC_MARKER.search(markup)
    if not has_marker and not re.search(r"<h[123]\b", markup, re.I):
        return markup, []
    soup = BeautifulSoup(markup, "html.parser")
    taken = {tag["id"] for tag in soup.select("[id]")}
    lines = [0] + [m.end() for m in re.finditer("\n", markup)]
    edits, sections = [], []
    counts = {"heading": 0, "section": 0}

    # Remove empty import widgets and standalone directives, not authored lists or code examples.
    if has_marker:
        for tag in soup.find_all(("nav", "p")):
            nav = tag.name == "nav"
            if nav and not (tag.has_attr("data-toc") and "inline-toc" in tag.get("class", [])):
                continue
            if tag.find_parent(("pre", "code", "template", "textarea", "blockquote", "script", "style")):
                continue
            start = lines[tag.sourceline - 1] + tag.sourcepos
            opening = START_TAG.match(markup, start)
            end = (EMPTY_NAV if nav else SHORTCODE_P).match(markup, opening.end()) if opening else None
            if end:
                anchor = f'<span id="{escape(tag["id"], quote=True)}"></span>' if tag.get("id") else ""
                edits.append((start, end.end(), anchor))

    def unique(base):
        candidate, n = base, 1
        while candidate in taken:
            n += 1
            candidate = f"{base}-{n}"
        taken.add(candidate)
        return candidate

    for tag in soup.find_all(("h1", "h2", "h3")):
        prefix = "heading" if tag.name == "h1" else "section"
        counts[prefix] += 1
        label = " ".join(tag.get_text().split())
        if not label or tag.find_parent(["pre", "code", "template", "nav"]) or any(
                node.has_attr("hidden") for node in (tag, *tag.parents)):
            continue
        anchor = tag.get("id")
        if not anchor:
            alias = unique(f"{prefix}-{counts[prefix]}")
            words = re.findall(r"[^\W_]+", unicodedata.normalize("NFKC", label).casefold())
            anchor = unique("sec-" + ("-".join(words)[:72].rstrip("-") or "heading"))
            start = lines[tag.sourceline - 1] + tag.sourcepos
            end = START_TAG.match(markup, start).end()
            pos = start + 1 + len(tag.name)
            edits.append((pos, pos, f' id="{escape(anchor, quote=True)}"'))
            edits.append((end, end, f'<span class="legacy-section" id="{alias}" aria-hidden="true"></span>'))
        sections.append((label, anchor))
    parts, cursor = [], 0
    for pos, end, insert in sorted(edits):
        parts.extend((markup[cursor:pos], insert))
        cursor = end
    return "".join(parts) + markup[cursor:], sections
