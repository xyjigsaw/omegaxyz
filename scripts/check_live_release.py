"""Compare public reader endpoints to a receipt made from the tested Pages artifact."""
import hashlib
import json
import subprocess
import sys
import time
from pathlib import Path
from urllib.parse import quote, unquote, urlsplit
from xml.etree import ElementTree as ET


ORIGIN = "https://omegaxyz.com"
CDN_LOGO = "https://cdn.omegaxyz.com/2017/11/cropped-omegaxyzlogo.jpg"
FEEDS = ("zh/rss.xml", "zh/atom.xml", "en/rss.xml", "en/atom.xml", "comments/rss.xml",
         "feed/", "feed/rss2/", "feed/atom/", "comments/feed/")


def digest(data):
    return hashlib.sha256(data).hexdigest()


def feed_rows(data):
    root = ET.fromstring(data)
    if root.tag == "rss":
        return [(e.findtext("link"), e.findtext("{*}updated") or e.findtext("pubDate"))
                for e in root.findall("channel/item")]
    if root.tag == "{http://www.w3.org/2005/Atom}feed":
        return [(e.findtext("{*}id"), e.findtext("{*}updated")) for e in root.findall("{*}entry")]
    raise ValueError("Not an RSS or Atom feed")


def changed_pages(previous, current, limit=6):
    # Bound the live checks for mass migrations, but include edits to older posts.
    pages = []
    for lang in ("zh", "en"):
        changed = [p for p, stamp in current.items() if p.startswith(lang + "/") and stamp != previous.get(p)]
        pages.extend(changed[:limit])
    return pages


def prepare(site, revision, receipt, previous):
    feeds, files = {}, {}
    for path in FEEDS:
        rows = feed_rows((site / (path + "index.html" if path.endswith("/") else path)).read_bytes())
        feeds[path] = rows
        if path in ("zh/rss.xml", "en/rss.xml") and rows:
            md = urlsplit(rows[0][0]).path.strip("/") + "/index.md"
            files[md] = digest((site / unquote(md)).read_bytes())
    styles = [p.relative_to(site).as_posix() for p in sorted((site / "assets").glob("*.css"))]
    for path in ("sitemap.xml", "assets/site.js", "llms.txt", "zh/articles.json", "en/articles.json", *styles):
        files[path] = digest((site / path).read_bytes())
    pages = ["zh/", "en/", *changed_pages(json.loads(previous.read_text()), json.loads(Path("data/feed-state.json").read_text()))]
    for path in pages:
        page = (site / unquote(path) / "index.html").read_text()
        if f'<meta name="site-revision" content="{revision}">' not in page:
            raise ValueError("Missing revision in " + path)
    (site / "release.json").write_text(json.dumps({"revision": revision}) + "\n")
    receipt.write_text(json.dumps({"revision": revision, "feeds": feeds, "files": files, "pages": pages}))


def fetch(path):
    return subprocess.check_output(["curl", "--fail", "--silent", "--show-error", "--compressed",
                                    "--location", "--connect-timeout", "6", "--max-time", "30",
                                    CDN_LOGO if path == CDN_LOGO else ORIGIN + "/" + quote(path, safe="/?=%&+")])


def verify(receipt, read=fetch, attempts=12, delay=10):
    rev = receipt["revision"]
    version = "?release=" + rev
    def check_feed(path, data):
        return feed_rows(data) == [tuple(row) for row in receipt["feeds"][path]]

    def check(path):
        if path == CDN_LOGO:
            return read(path).startswith(b"\xff\xd8\xff")
        if path == "release.json":
            return json.loads(read(path + version))["revision"] == rev
        if path in receipt["files"]:
            return digest(read(path + version)) == receipt["files"][path]
        if path in receipt["feeds"]:
            return check_feed(path, read(path))
        if path in receipt.get("pages", ()):
            data = read(path + version)
            return (f'<meta name="site-revision" content="{rev}">'.encode() in data
                    and f'rel="canonical" href="{ORIGIN}/{path}"'.encode() in data)
        if path in ("zh/", "en/"):
            return ('rel="canonical" href="' + ORIGIN + "/" + path + '"').encode() in read(path + version)
        url, _, anchor = path.partition("#")
        return ('id="' + anchor + '"').encode() in read(url + version)

    # Keep successes between attempts; allow time for normal, unversioned feeds to propagate.
    pending = ["release.json", *receipt["files"], *receipt["feeds"], *receipt.get("pages", ("zh/", "en/")), CDN_LOGO]
    comments = receipt["feeds"]["comments/rss.xml"]
    if comments:
        pending.append(comments[0][0].removeprefix(ORIGIN + "/"))
    for attempt in range(attempts):
        for path in pending.copy():
            try:
                if check(path):
                    pending.remove(path)
                    print("Verified", path, flush=True)
            except (ValueError, KeyError, ET.ParseError, subprocess.SubprocessError) as exc:
                print("Retry", path, type(exc).__name__, flush=True)
            if path == "release.json" and path in pending:
                break
        if not pending:
            return
        if attempt + 1 < attempts:
            time.sleep(delay)
    raise RuntimeError("Public release did not match the tested artifact: " + ", ".join(pending))


if __name__ == "__main__":
    if sys.argv[1] == "prepare":
        prepare(Path("docs"), sys.argv[2], Path(sys.argv[3]), Path(sys.argv[4]))
    elif sys.argv[1] == "verify":
        receipt = json.loads(Path(sys.argv[2]).read_text())
        if receipt["revision"] != sys.argv[3]:
            raise SystemExit("Release receipt belongs to a different source revision")
        verify(receipt)
    else:
        raise SystemExit("Expected prepare or verify")
