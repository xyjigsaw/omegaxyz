"""Regression checks for preparing and publishing bilingual drafts."""
import io
import json
import unittest
from contextlib import ExitStack, redirect_stdout
from html.parser import HTMLParser
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from bs4 import BeautifulSoup

import build_site as site
from archive_posts import archive_posts


class Links(HTMLParser):
    def __init__(self):
        super().__init__()
        self.hrefs = []
        self.anchors = []

    def handle_starttag(self, tag, attrs):
        if tag == "a":
            values = dict(attrs)
            self.anchors.append(values)
            self.hrefs.append(values.get("href"))


class Publishing(unittest.TestCase):
    def setUp(self):
        stack = ExitStack()
        self.addCleanup(stack.close)
        self.root = Path(stack.enter_context(TemporaryDirectory()))
        self.posts = self.root / "content/posts"
        self.posts.mkdir(parents=True)
        self.out = self.root / "docs"
        for name, value in {"ROOT": self.root, "POSTS_DIR": self.posts, "OUT": self.out,
                            "EXTRA_ENTRIES": self.root / "extra.json", "DATA": self.root / "site.json"}.items():
            stack.enter_context(patch.object(site, name, value))
        stack.enter_context(patch.object(site, "fetch_giscus_discussions", return_value={}))
        stack.enter_context(redirect_stdout(io.StringIO()))
        site.DATA.write_text('{"entries":[]}')

    def draft(self, name, body):
        p = self.posts / name
        p.parent.mkdir(exist_ok=True)
        p.write_text(body, encoding="utf-8")
        return p

    def test_retired_formula_cache_falls_back_to_tex(self):
        img = '<img src="https://omegaxyz.com/wp-content/ql-cache/x.svg" class="ql-img-inline-formula" alt="a &lt; b">'
        rewrite = lambda tag: site.rewrite_content(tag, "en", self.out / "en/index.html", {})
        self.assertEqual(rewrite(img), r"\(a &lt; b\)")
        self.assertEqual(rewrite(img.replace("inline-formula", "displayed-equation")), r"\[a &lt; b\]")
        self.assertIn("<img", rewrite(img.replace("omegaxyz.com", "example.com")))
        self.assertIn("<img", rewrite(img.replace("ql-img-inline-formula", "photo")))

    def test_math_is_literal_inside_code(self):
        text = site.md_inline(r"Show `$x$`, ``code ` $$y$$``, then $a_b$ and **bold**.")
        self.assertEqual(text, "Show <code>$x$</code>, <code>code ` $$y$$</code>, then $a_b$ and <strong>bold</strong>.")
        self.assertNotIn("\x00", text)

    def test_reader_dependencies_follow_rendered_content(self):
        for body, math, code in [
            ("<p>Plain text and <code>$x$</code></p>", False, False),
            (r"<p>\[x^2\]</p>", True, False),
            (r"<pre><code>$x$</code></pre>", False, True),
            (r"<pre>code</pre><p>$x$</p>", True, True),
            (r"<p>&#92;(x&#92;)</p>", True, False),
        ]:
            page = site.layout(self.out / "zh/post/index.html", "zh", "Test", body, article_assets=True)
            self.assertEqual("katex.min.css" in page, math)
            self.assertEqual("auto-render.min.js" in page, math)
            self.assertEqual("highlight.min.js" in page, code)
            self.assertIn('property="og:type" content="article"', page)

    def test_reserved_aliases_do_not_get_overwritten(self):
        for url in ("feed", "feed/atom", "comments/feed", "wp-content/uploads/hello", "idaily", "mypage/wallpaper"):
            self.draft("new.md", f"---\ntitle: Test\ndate: 2026-12-01\ntype: page\nurl: {url}\n---\nBody")
            with self.subTest(url=url), self.assertRaisesRegex(ValueError, "reserved URL"):
                site.load_site()
        self.draft("new.md", "---\ntitle: Feed Guide\ndate: 2026-12-01\ntype: page\nurl: feed-guide\n---\nBody")
        self.assertEqual(site.load_site()["entries"][0]["url"], "feed-guide/")

    def test_discussion_permalink_snapshot_and_fallback(self):
        self.draft("new.md", "---\ntitle: Test\ndate: 2026-01-01\n---\nBody")
        term = "2026/01/01/new/"
        with patch.dict(site.os.environ, WRITE_FEED_STATE="1"), patch.object(site, "fetch_giscus_discussions",
                return_value={term: {"number": 42, "count": 2}, "unrelated": {"number": 10, "count": 1}}):
            site.load_site()
        self.assertEqual(set(json.loads((self.root/"data/discussion-state.json").read_text())), {term})
        with patch.object(site, "fetch_giscus_discussions", return_value=None):
            entry, = site.load_site()["entries"]
        for lang in ("zh", "en"):
            output = site.render_giscus(entry, lang)
            self.assertIn('href="https://github.com/xyjigsaw/omegaxyz/discussions/42"', output)
            self.assertIn(f'data-giscus-term="{term}"', output)
        self.assertEqual(site.entry_comment_count(entry), 2)
        entry.pop("_discussion_url")
        self.assertIn("discussions?discussions_q=", site.render_giscus(entry, "zh"))

    def test_external_article_link_policy(self):
        current = self.out / "en/index.html"
        external = '//cdn.omegaxyz.com/fig.webp'
        link = f"<a title='Open &gt; full size' href='{external}' rel='nofollow ugc opener' target='_self'><img src='{external}'></a>"
        internal = '<a href="/zh/">Home</a><a href="#section">Contents</a><a href="mailto:a@example.org">Mail</a>'
        code = '&lt;a href="https://example.org/"&gt;'
        script = "<script>const sample = '<a href=\"https://example.org/\">';</script>"
        markup = site.rewrite_content(link + "\n" + internal + code + script, "en", current, {})
        anchors = Links()
        anchors.feed(markup)
        first, *rest = anchors.anchors
        self.assertEqual(first["href"], external)
        self.assertEqual(first["target"], "_blank")
        self.assertEqual(set(first["rel"].split()), {"nofollow", "ugc", "noopener", "noreferrer"})
        self.assertEqual(first["title"], "Open > full size")
        self.assertTrue(all("target" not in a for a in rest))
        self.assertIn(internal + code + script, markup)
        self.assertEqual(site.ArticleLinks().apply(markup), markup)

    def test_legacy_internal_targets_follow_rewritten_destination(self):
        current = self.out / "zh/entry/index.html"
        links = ["/", "../post/", "?year=2018", "#notes", "//www.omegaxyz.com/zh/",
                 "https://en.omegaxyz.com/en/", "https://omegaxyz.com/old-post/"]
        media = "https://omegaxyz.com/wp-content/uploads/2018/01/photo.jpg"
        mail = "mailto:reader@example.org"
        markup = "".join(f'<a target="_BLANK" rel="nofollow" href="{url}">link</a>' for url in [*links, media, mail])
        result = site.rewrite_content(markup, "zh", current, {"old-post/": {"zh": "zh/new-post/"}})
        parser = Links()
        parser.feed(result)
        internal, image, email = parser.anchors[:-2], *parser.anchors[-2:]
        self.assertEqual([a["href"] for a in internal], links[:-1] + ["../new-post/index.html"])
        self.assertTrue(all("target" not in a and a["rel"] == "nofollow" for a in internal))
        self.assertEqual((image["href"], image["target"]), (site.CDN + "/2018/01/photo.jpg", "_blank"))
        self.assertEqual((email["href"], email["target"]), (mail, "_BLANK"))

    def test_migrated_media_keeps_resolution_and_query(self):
        for suffix in (".png", "-300x150.png"):
            for prefix in ("http://120.26.77.114/wp-content/uploads", "/wp-content/uploads", site.CDN):
                self.assertEqual(site.asset_url(f"{prefix}/2017/08/混淆矩阵{suffix}?v=2#view"),
                                 f"{site.CDN}/2017/08/confusion-matrix{suffix}?v=2#view")
        external = "https://another.example/wp-content/uploads/2017/08/混淆矩阵.png"
        self.assertEqual(site.asset_url(external), external)

    def test_invalid_primary_leaves_last_build_in_place(self):
        self.out.mkdir()
        stamp = self.out / "index.html"
        stamp.write_text("previous site")
        for filename in ("new.md", "archive/old.md"):
            for header, field in (("date: 2026-01-01", "title"), ("title: Post", "date"),
                                  ('title: "  "\ndate: 2026-01-01', "title"),
                                  ("title: Post\ndate: # required", "date"),
                                  ("title: Post\ndate: 2026-02-30", "date")):
                with self.subTest(filename=filename, field=field):
                    p = self.draft(filename, f"---\n{header}\n---\nbody")
                    with self.assertRaisesRegex(ValueError, f"{p.name}: .*{field}"):
                        site.main()
                    self.assertEqual(stamp.read_text(), "previous site")
                    p.unlink()
        site.EXTRA_ENTRIES.write_text(json.dumps([{"title_zh": "Title", "date": ""}]))
        with self.assertRaisesRegex(ValueError, "extra.json.*date"):
            site.main()
        self.assertEqual(stamp.read_text(), "previous site")

    def test_archive_batch_rejects_either_collision_before_moving_anything(self):
        self.draft("a-first.md", "intact")
        self.draft("z-last.md", "incoming")
        for name in ("z-last.md", "z-last.en.md"):
            dst = self.draft("archive/" + name, "original")
            with self.assertRaisesRegex(ValueError, name):
                site.load_markdown_entries()
            with self.assertRaisesRegex(ValueError, name):
                archive_posts(self.posts)
            self.assertEqual(dst.read_text(), "original")
            self.assertEqual((self.posts / "z-last.md").read_text(), "incoming")
            self.assertEqual((self.posts / "a-first.md").read_text(), "intact")
            self.assertFalse((self.posts / "archive/a-first.md").exists())
            dst.unlink()

    def test_article_and_page_share_route_guard_before_build(self):
        self.out.mkdir()
        stamp = self.out / "index.html"
        stamp.write_text("previous")
        header = "---\ntitle: Test\ndate: 2026-12-01\n"
        self.draft("first.md", header + "url: same/\n---\npost")
        for url in ("/same/", "SAME", "zh/other", "tag/ios", "../bad", "index.html", "pages", "archive/page/2"):
            with self.subTest(url=url):
                self.draft("second.md", header + f"type: page\nurl: {url}\n---\npage")
                with self.assertRaisesRegex(ValueError, "second.md.*URL"):
                    site.main()
                self.assertEqual(stamp.read_text(), "previous")

    def test_no_implicit_replacement_of_imported_page(self):
        site.DATA.write_text(json.dumps({"entries": [{"url": "policy/", "comments": [{"id": 17}]}]}))
        self.draft("policy.md", "---\ntitle: Test\ndate: 2026-01-01\ntype: page\n---\n")
        with self.assertRaisesRegex(ValueError, "policy.md.*duplicate URL.*site.json"):
            site.load_site()

    def test_case_conflicts_are_scoped_to_one_taxonomy(self):
        self.draft("one.md", "---\ntitle: First\ndate: 2026-01-01\ntags: ios\ncategories: iOS\n---\n")
        site.load_site()
        self.draft("two.md", "---\ntitle: Second\ndate: 2026-01-02\ntags: iOS\n---\n")
        with self.assertRaisesRegex(ValueError, "conflicting tags slugs"):
            site.load_site()

    def test_editorial_metadata_and_page_defaults(self):
        header = "---\ntitle: Test\ndate: 2026-01-01\n"
        for extra, problem in (("type: pages", "type"), ("modified: 2026-01-01 invalid", "modified"),
                               ("tags: ../bad", "slug"), ("tags: en|x/y|EN", "slug")):
            self.draft("sample.md", header + extra + "\n---\n")
            with self.assertRaisesRegex(ValueError, "sample.md.*" + problem):
                site.load_site()
        for value in ("2026-1-1", "2026-01-01 31:00"):
            with self.assertRaisesRegex(ValueError, "invalid date"):
                site.validate_post_header("title", value, "source")
        self.draft("sample.md", header + "type: page\ncategories: tech\ntags: ios, iPad|ipad|iPad\n---\n")
        entry, = site.load_site()["entries"]
        self.assertEqual(entry["url"], "sample/")
        self.assertEqual([t["slug"] for t in entry["categories"]], ["tech"])
        self.assertEqual([t["slug"] for t in entry["tags"]], ["ios", "ipad"])
        self.draft("archive/unmatched.en.md", "Translation")
        with self.assertRaisesRegex(ValueError, "unmatched.en.md.*no matching"):
            site.load_site()

    def test_future_image_only_post_gets_viewer_in_both_languages(self):
        image = "![Photo](https://cdn.omegaxyz.com/photo.webp)"
        self.draft("image.md", "---\ntitle: Photo\ndate: 2027-01-01\n---\n" + image)
        self.draft("image.en.md", image)
        site.main()
        for lang in ("zh", "en"):
            doc = BeautifulSoup((self.out/lang/"2027/01/01/image/index.html").read_text(), "html.parser")
            self.assertIsNotNone(doc.select_one(".article-content img"))
            self.assertIsNone(doc.select_one(".article-content a"))
            self.assertIsNotNone(doc.select_one("dialog .shot-zoom"))
            self.assertIsNotNone(doc.select_one('script[src*="article-images.js"]'))

    def test_terms_grouped_and_catalog_products_discoverable(self):
        self.draft("note.md", "---\ntitle: Note\ndate: 2027-01-01\ncategories: tech, web\ntags: alpha, beta\n---\nBody")
        product = ("new-work", "New Work", "https://example.org/", "https://example.org/icon.svg", None, "示例", "Example")
        with patch("app_gallery.RESEARCH_PRODUCTS", (product,)):
            site.main()
        for lang in ("zh", "en"):
            def read(route):
                return BeautifulSoup((self.out/lang/route/"index.html").read_text(), "html.parser")
            home = read("")
            for route, selector in (("", ".latest-row"), ("archive", ".archive-item"),
                                    ("tag/alpha", ".archive-item"), ("category/tech", ".archive-item"),
                                    ("2027/01/01/note", ".article")):
                item = (read(route) if route else home).select_one(selector)
                self.assertEqual([t.get_text() for t in item.select(".post-terms dt")],
                                 ["分类", "标签"] if lang == "zh" else ["Categories", "Tags"])
                self.assertEqual(len(item.select(".term-pill")), 4)
                self.assertFalse(item.select("[data-label]"))
            for route in ("categories", "tags"):
                directory = read(route)
                self.assertFalse(directory.select(".term-cloud [data-label]"))
                self.assertEqual(directory.select_one('.tag-cloud a strong').text, "1")
            self.assertIsNotNone(home.select_one('[data-work="new-work"]'))
            for doc in (home, read("search")):
                self.assertIsNotNone(doc.select_one('template[data-product-name="New Work"]'))

    def test_directory_captions_follow_build_inputs(self):
        self.draft("first.md", "---\ntitle: First\ndate: 2024-01-01\n---\nBody")
        routes = ("article-graph", "archive", "webhistory", "friends", "comment")
        pages = {r: {"url": r + "/", "title_en": r, "title_zh": r} for r in routes}
        for n in (1, 2):
            if n == 2:
                self.draft("next.md", "---\ntitle: Next\ndate: 2027-12-31\n---\nBody")
            pages["comment"]["_total_comment_count"] = n + 3
            with patch.object(site, "TIMELINE", [{"date": f"2024.01.0{i+1}"} for i in range(n)]), \
                 patch.object(site, "FRIEND_LINKS", [("site", "name", "https://example.org", "")] * n + [("retired", "", "", "")]):
                model = site.load_site()
                for lang in ("zh", "en"):
                    directory = BeautifulSoup(site.render_home_directory(model, lang, self.out / lang / "index.html", pages), "html.parser")
                    caption = lambda k: directory.select_one(f'[data-plate="{k}"] small').get_text()
                    for route in ("article-graph", "webhistory", "friends", "comment"):
                        self.assertEqual(int(caption(route).split()[0]), n + (3 if route == "comment" else 0))
                    self.assertEqual(caption("archive"), "2024" if n == 1 else "2024 – 2027")

    def test_new_page_directory_groups(self):
        for name, group in (("news", ""), ("guide", "page_group: navigation\n"), ("webhistory", ""),
                            ("privacy", ""), ("apps", ""), ("idevtools-privacy", "")):
            self.draft(name + ".md", f"---\ntype: page\ntitle: {name}\ndate: 2026-12-01\n{group}---\nBody")
        model = site.load_site()
        for lang in ("zh", "en"):
            site.render_pages_index(model, lang)
            doc = BeautifulSoup((self.out/lang/"pages/index.html").read_text(), "html.parser")
            self.assertEqual([s["data-group"] for s in doc.select(".page-group")], ["site", "navigation", "products"])
            self.assertEqual([a["href"] for a in doc.select(".page-group .page-card")],
                             ["../webhistory/index.html", "https://cv.omegaxyz.com/", "../news/index.html",
                              "../privacy/index.html", "../guide/index.html", "../apps/index.html", "../idevtools-privacy/index.html"])
            for route in ("news", "guide"):
                self.assertIsNotNone(doc.select_one(f'[data-plate="{route}"] .directory-art svg path'))
        self.draft("typo.md", "---\ntype: page\ntitle: Typo\ndate: 2026-12-01\npage_group: prodcuts\n---\nBody")
        with self.assertRaisesRegex(ValueError, "typo.md.*page_group"):
            site.load_site()

    def test_local_links_and_bilingual_archive_round_trip(self):
        urls = ["/zh/policy/", "/en/policy/index.html?one=1&two=2#privacy",
                "https://omegaxyz.com/zh/policy/index.html", "#privacy", "?a=1&b=2",
                "/not-a-published-page/", "/assets/site.css", "https://example.org/x?a=1&b=2#case"]
        links = "\n\n".join(f"[Link]({url})" for url in urls)
        self.draft("post.md", "---\ntitle_zh: Article\ndate: 2026-01-01\n---\n" + links)
        self.draft("post.en.md", "Translation\n\n" + links)
        self.draft("policy.md", "---\ntitle: Policy\ndate: 2026-01-01\ntype: page\nurl: policy/\n---\nPolicy body")
        self.draft("example.md", "template")
        self.draft("README.md", "instructions")
        site.main()
        def pages():
            result = []
            for lang in ("zh", "en"):
                page = self.out / lang / "2026/01/01/post/index.html"
                result.append(page.read_bytes())
                a = Links()
                a.feed(result[-1].decode())
                for url in urls:
                    self.assertIn(url, a.hrefs)
                    link = next(anchor for anchor in a.anchors if anchor.get("href") == url)
                    if url.startswith("https://example.org/"):
                        self.assertEqual(link["target"], "_blank")
                        self.assertEqual(set(link["rel"].split()), {"noopener", "noreferrer"})
                    else:
                        self.assertNotEqual(link.get("target"), "_blank")
                translation = "Translation" in result[-1].decode()
                self.assertEqual(translation, lang == "en")
                self.assertIn("Policy body", (self.out / lang / "policy/index.html").read_text())
                self.assertFalse((self.out / "not-a-published-page").exists())
                self.assertTrue((self.out / "assets/site.css").is_file())
            return result
        before = pages()
        archive_posts(self.posts)
        self.assertEqual({p.name for p in self.posts.glob("*.md")}, {"example.md", "README.md"})
        self.assertEqual({p.name for p in (self.posts / "archive").iterdir()}, {"post.md", "post.en.md", "policy.md"})
        site.main()
        self.assertEqual(pages(), before)

    def test_later_translation_cannot_overwrite_existing_translation(self):
        self.draft("archive/article.md", "---\ntitle: Test\ndate: 2026-01-01\n---\nOriginal")
        self.draft("article.en.md", "First translation")
        self.assertIn("First translation", site.load_markdown_entries()[0]["content_en"])
        archive_posts(self.posts)
        self.draft("article.en.md", "Duplicate")
        with self.assertRaisesRegex(ValueError, "article.en.md already exists"):
            archive_posts(self.posts)
        self.assertEqual((self.posts / "archive/article.en.md").read_text(), "First translation")

    def test_explicit_redirect_cannot_replace_a_real_page(self):
        page = self.out / "zh/policy/index.html"
        page.parent.mkdir(parents=True)
        page.write_text("existing policy")
        with self.assertRaisesRegex(ValueError, "overwrite"):
            site.render_redirect("zh/policy/", "zh/search/")
        self.assertEqual(page.read_text(), "existing policy")
        for _ in range(2):
            site.render_redirect("old-policy/", "zh/policy/")
        with self.assertRaisesRegex(ValueError, "overwrite"):
            site.render_redirect("old-policy/", "en/policy/")

    def test_known_wordpress_links_still_migrate(self):
        current = self.out / "en/article/index.html"
        mapping = {"old/": {"zh": "zh/old/", "en": "en/old/"}}
        self.assertEqual(site.rewrite_url("/old/?sort=date#comment-19", "en", current, mapping),
                         "../old/index.html?sort=date#comment-19")
        self.assertEqual(site.rewrite_url("/wp-content/uploads/2017/a.jpg?w=42", "en", current, mapping),
                         site.CDN + "/2017/a.jpg?w=42")


if __name__ == "__main__":
    unittest.main()
