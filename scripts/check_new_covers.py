"""Advisory for new post covers; never a dependency of the Pages deployment."""
import html
import json
import os
from http.client import HTTPException
from pathlib import Path
from urllib.error import HTTPError
from urllib.parse import quote, urlsplit
from urllib.request import HTTPRedirectHandler, Request, build_opener

from build_site import ROOT, first_image, load_extra_entries, load_markdown_entries

LIMIT = 150 * 1024
HOSTS = {"cdn.omegaxyz.com", "cv.omegaxyz.com"}


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, *args):
        return None


def cover_size(url, open_request=None):
    parts = urlsplit(url)
    if parts.scheme != "https" or parts.netloc.lower() not in HOSTS:
        return None
    url = quote(url, safe=":/?&=%+;,@!$'()*~")
    open_request = open_request or build_opener(NoRedirect()).open
    headers = {"User-Agent": "OmegaXYZ-CoverCheck/1.0 (+https://omegaxyz.com/)"}
    try:
        with open_request(Request(url, headers=headers, method="HEAD"), timeout=4) as response:
            length = response.headers.get("Content-Length", "")
            if length.isdigit():
                return int(length)
    except HTTPError as exc:
        if exc.code not in (405, 501):
            raise
    # No usable HEAD: read only enough to decide, even if the server ignores Range.
    with open_request(Request(url, headers=headers), timeout=4) as response:
        return len(response.read(LIMIT + 1))


def report(entries, published, measure=cover_size):
    notes, measured = [], {}
    for entry in entries:
        if entry["type"] != "post" or "zh/" + entry["url"].strip("/") + "/" in published:
            continue
        url = html.unescape(first_image(entry))
        if not url:
            continue
        if url not in measured:
            try:
                measured[url] = measure(url)
            except (OSError, ValueError, HTTPException, EOFError):
                measured[url] = None
        size = measured[url]
        title = html.escape(" ".join(entry["title_zh"].split()))
        if size is None:
            notes.append(f"- <code>{title}</code>：未能确认封面大小，已跳过。")
        elif size > LIMIT:
            notes.append(f"- <code>{title}</code>：封面超过 150 KiB，建议使用单独的小图。")
    return "\n".join(["### 新文章封面（仅提醒）", "",
                      *(notes or ["没有需要提醒的新文章封面。"])]) + "\n"


if __name__ == "__main__":
    state = json.loads((ROOT / "data/feed-state.json").read_text(encoding="utf-8"))
    summary = report(load_extra_entries() + load_markdown_entries(), state)
    print(summary)
    if os.environ.get("GITHUB_STEP_SUMMARY"):
        with Path(os.environ["GITHUB_STEP_SUMMARY"]).open("a", encoding="utf-8") as f:
            f.write(summary)
