"""Add citable section IDs without reserializing imported WordPress markup."""
import re
import unicodedata
from html import escape

from bs4 import BeautifulSoup

START_TAG = re.compile(r"""(?:[^>"']|"[^"]*"|'[^']*')*>""")


def add_sections(markup):
    if not re.search(r"<h[123]\b", markup, re.I):
        return markup, []
    soup = BeautifulSoup(markup, "html.parser")
    taken = {tag["id"] for tag in soup.select("[id]")}
    lines = [0] + [m.end() for m in re.finditer("\n", markup)]
    edits, sections = [], []
    counts = {"heading": 0, "section": 0}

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
            edits.append((start + 1 + len(tag.name), f' id="{escape(anchor, quote=True)}"'))
            edits.append((end, f'<span class="legacy-section" id="{alias}" aria-hidden="true"></span>'))
        sections.append((label, anchor))
    parts, cursor = [], 0
    for pos, insert in edits:
        parts.extend((markup[cursor:pos], insert))
        cursor = pos
    return "".join(parts) + markup[cursor:], sections
