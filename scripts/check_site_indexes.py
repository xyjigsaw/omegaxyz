"""Check the published URLs and search metadata before deploying Pages."""
import json
import re
from collections import defaultdict
from html.parser import HTMLParser
from urllib.parse import unquote, urlsplit
from urllib.robotparser import RobotFileParser
from xml.etree import ElementTree

from build_site import DATA, OUT, SITE_TIMEZONE, SITE_URL
from syndication import timestamp


class Head(HTMLParser):
    def __init__(self):
        super().__init__()
        self.canonical = self.description = ""
        self.alternates = {}
        self.redirect = False

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == "meta" and attrs.get("name") == "description":
            self.description = attrs.get("content")
        if tag == "meta" and attrs.get("http-equiv", "").lower() == "refresh":
            self.redirect = True
        if tag == "link" and attrs.get("rel") == "canonical":
            self.canonical = attrs.get("href")
        if tag == "link" and attrs.get("rel") == "alternate" and attrs.get("hreflang"):
            self.alternates[attrs.get("hreflang")] = attrs.get("href")


def ordered_comments(comments):
    ids = {c["id"] for c in comments}
    roots, replies = [], defaultdict(list)
    for c in comments:
        (replies[c["parent"]] if c.get("parent") in ids else roots).append(c)
    def thread(c):
        yield c["id"]
        for reply in replies[c["id"]]:
            yield from thread(reply)
    return [i for c in sorted(roots, key=lambda c: c["date"], reverse=True) for i in thread(c)]


def main():
    for alias, target in (("feed", "zh/rss.xml"), ("feed/rss2", "zh/rss.xml"), ("feed/atom", "zh/atom.xml"),
                          ("comments/feed", "comments/rss.xml")):
        assert (OUT / alias / "index.html").read_bytes() == (OUT / target).read_bytes(), alias
    comment_links = ElementTree.parse(OUT / "comments/rss.xml").findall("./channel/item/link")
    for link in comment_links:
        u = urlsplit(link.text)
        assert u.fragment.startswith("comment-") and f'id="{u.fragment}"' in (
            OUT / unquote(u.path.strip("/")) / "index.html").read_text(encoding="utf-8"), link.text
    entries = ElementTree.parse(OUT / "sitemap.xml").findall("./{*}url")
    locations = [e.findtext("{*}loc") for e in entries]
    dates = {e.findtext("{*}loc"): e.findtext("{*}lastmod") for e in entries}
    archived = {e["url"]: ordered_comments(e["comments"]) for e in json.loads(DATA.read_text())["entries"] if e["comments"]}
    urls = set(locations)
    assert urls and len(urls) == len(locations), "Empty or duplicated sitemap"
    for url in urls:
        path = urlsplit(url).path
        assert path.startswith(("/en/", "/zh/")) and url == SITE_URL + path, url
        file = OUT / unquote(path.strip("/")) / "index.html"
        head = Head()
        head.feed(file.read_text(encoding="utf-8").partition("</head>")[0])
        assert head.canonical == url and not head.redirect, url
        assert head.description and head.description.strip() != "OmegaXYZ", url
        assert head.alternates == {lang: SITE_URL + "/" + lang + "/" + path[4:] for lang in ("zh", "en")}, url
        assert set(head.alternates.values()) <= urls, url
    for lang in ("zh", "en"):
        rows = json.loads((OUT / lang / "search-index.json").read_text(encoding="utf-8"))
        assert rows, lang
        assert len({row["url"] for row in rows}) == len(rows), f"Duplicate {lang} search URLs"
        documents = set()
        for row in rows:
            path = row["url"]
            assert path.startswith(f"/{lang}/") and SITE_URL + path in urls, path
            if row["kind"] in ("post", "page"):
                page = (OUT / unquote(path.strip("/")) / "index.html").read_text(encoding="utf-8")
                term = path[len(lang) + 2:]
                mounted = row["kind"] == "post" or term in ("comment/", "makefriends/")
                assert ("data-giscus-mount" in page) == mounted, path
                if mounted:
                    assert f'data-giscus-term="{term}"' in page, path
                if term in archived:
                    pattern = r'\bid="comment-(\d+)"'
                    assert [int(i) for i in re.findall(pattern, page)] == archived[term], path
                    if lang == "zh":
                        old = (OUT / unquote(term) / "index.html").read_text(encoding="utf-8")
                        assert [int(i) for i in re.findall(pattern, old)] == archived[term], term
                if row["kind"] == "post":
                    ld = json.loads(re.search(r'<script type="application/ld\+json">(.*?)</script>', page, re.S)[1])
                    assert ld["datePublished"] <= ld["dateModified"] == dates[SITE_URL + path], path
                    assert ld["author"]["name"] == "Yi Xu", path
            if row.get("markdown"):
                assert row["markdown"] == path + "index.md"
                folder = OUT / unquote(path.strip("/"))
                md = (folder / "index.md").read_text(encoding="utf-8")
                assert md.startswith("# ") and f"<{SITE_URL}{path}>" in md
                expected = 2 if row["kind"] == "post" else 0
                assert ('<article class="article" data-post-reader>' in page) == (row["kind"] == "post"), path
                assert page.count("data-md-copy") == page.count('<a type="text/markdown" href="index.md">') == expected, path
                assert '<link rel="alternate" type="text/markdown" href="index.md">' in page, path
                documents.add(SITE_URL + path)
        rss = ElementTree.parse(OUT / lang / "rss.xml")
        atom = ElementTree.parse(OUT / lang / "atom.xml")
        guids = [node.text for node in rss.findall("./channel/item/guid")]
        ids = [node.text for node in atom.findall("./{*}entry/{*}id")]
        for e in atom.findall("./{*}entry"):
            day = timestamp(e.findtext("{*}updated")).astimezone(SITE_TIMEZONE).date().isoformat()
            assert dates[e.findtext("{*}id")] == day, e.findtext("{*}id")
        assert guids == ids and len(set(ids)) == len(ids) == min(50, len(documents))
        assert set(ids) <= documents
        graph_dir = OUT / lang / "article-graph"
        graph_file, = graph_dir.glob("graph-*.json")
        assert graph_file.name in (graph_dir / "index.html").read_text(encoding="utf-8")
        graph = json.loads(graph_file.read_text(encoding="utf-8"))
        nodes, terms = graph["nodes"], graph["terms"]
        expected = {row["url"] for row in rows if row["kind"] == "post"}
        guide = (OUT / "llms.txt").read_text(encoding="utf-8")
        assert f"{SITE_URL}/{lang}/articles.json" in guide
        articles = json.loads((OUT / lang / "articles.json").read_text(encoding="utf-8"))
        assert len(articles) == len(expected) and {a["url"] for a in articles} == {SITE_URL + p for p in expected}
        assert [a["published"] for a in articles] == sorted((a["published"] for a in articles), reverse=True)
        for a in articles:
            assert a["url"] in documents and a["markdown"] == a["url"] + "index.md"
            assert a["alternate"] in urls and a["alternate"] != a["url"]
            assert a["published"] <= a["updated"] == dates[a["url"]]
        assert len(nodes) == len(expected) and {n["url"] for n in nodes} == expected
        counts = [0] * len(terms)
        for i, n in enumerate(nodes):
            for t in set(n["terms"]):
                counts[t] += 1
            assert len(n["near"]) <= 5 and i not in n["near"]
            assert all(set(n["terms"]).intersection(nodes[j]["terms"]) for j in n["near"])
        assert counts == [t["count"] for t in terms], "Graph topic counts do not match posts"
    robots = RobotFileParser()
    robots.parse((OUT / "robots.txt").read_text(encoding="utf-8").splitlines())
    assert robots.can_fetch("Baiduspider", "/zh/") and robots.can_fetch("Googlebot", "/en/")
    assert not robots.can_fetch("GPTBot", "/zh/")
    assert SITE_URL + "/sitemap.xml" in (robots.site_maps() or [])
    print(f"Verified {len(urls)} canonical pages, bilingual search indexes and origin robots.txt")


if __name__ == "__main__":
    main()
