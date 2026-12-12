import hashlib
import json
from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest.mock import patch

import check_live_release as live
import publish_state as state


class Release(unittest.TestCase):
    def test_old_article_edit_is_checked_independently_of_feed_order(self):
        old = {"zh/new/": ["a"], "en/new/": ["b"], "en/old/": ["c"]}
        changed = {**old, "en/old/": ["d"], "zh/backdated/": ["e"]}
        self.assertEqual(live.changed_pages(old, changed), ["zh/backdated/", "en/old/"])
        self.assertEqual(live.changed_pages(old, old), [])

    def test_retry_docs_only_and_newer_manuscript(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            repo, remote, bundle = root/"working", root/"remote.git", root/"bundle"
            subprocess.run(["git", "init", "-q", "--bare", str(remote)], check=True)
            subprocess.run(["git", "init", "-q", "-b", "master", str(repo)], check=True)
            git = lambda *args: state.git(*args, root=repo).stdout.strip()
            git("config", "user.name", "Writer")
            git("config", "user.email", "fixture@example.invalid")
            git("remote", "add", "origin", str(remote))
            posts = repo/"content/posts"
            posts.mkdir(parents=True)
            for name in ("new.md", "new.en.md"):
                (posts/name).write_text(name)
            bundle.mkdir()
            (repo/"data").mkdir()
            (repo/".gitignore").write_bytes((Path(__file__).resolve().parents[1]/".gitignore").read_bytes())
            for name in state.STATE:
                (bundle/name).write_text('{"new":1}')
                if name != "discussion-state.json":
                    (repo/"data"/name).write_text("{}")
            git("add", ".")
            git("commit", "-qm", "manuscript")
            source = git("rev-parse", "HEAD")
            git("push", "-qu", "origin", "master")
            (repo/"README.md").write_text("Updated instructions")
            git("add", "README.md")
            git("commit", "-qm", "docs only")
            git("push")
            self.assertEqual(state.disposition(repo, source, state.remote_tip(repo)), "ready")
            state.finalize(repo, source, bundle)
            archived = state.remote_tip(repo)
            self.assertEqual(state.disposition(repo, source, archived), "finalized")
            for name in ("new.md", "new.en.md"):
                self.assertEqual(git("show", archived+":content/posts/archive/"+name), name)
            self.assertEqual(git("show", archived+":README.md"), "Updated instructions")
            for name in state.STATE:
                self.assertEqual(git("show", archived+":data/"+name), '{"new":1}')
            state.finalize(repo, source, bundle)
            self.assertEqual(state.remote_tip(repo), archived)
            git("merge", "--ff-only", archived)
            (posts/"another.md").write_text("another author edit")
            git("add", ".")
            git("commit", "-qm", "another manuscript")
            git("push")
            newest = state.remote_tip(repo)
            self.assertEqual(state.disposition(repo, archived, newest), "superseded")
            state.finalize(repo, archived, bundle)
            self.assertEqual(state.remote_tip(repo), newest)
            self.assertEqual(git("show", newest+":content/posts/another.md"), "another author edit")

    @patch("builtins.print")
    def test_completed_deploy_with_wrong_public_response_is_not_accepted(self, _print):
        rss = b"<rss><channel><item><link>https://omegaxyz.com/zh/page/#comment-12</link><pubDate>today</pubDate></item></channel></rss>"
        atom = b'<feed xmlns="http://www.w3.org/2005/Atom"><entry><id>x</id><updated>today</updated></entry></feed>'
        feeds = {p: atom if "atom" in p else rss for p in live.FEEDS}
        fixture = {"release.json": b'{"revision":"abc"}', "sitemap.xml": b"map", live.CDN_LOGO:b"\xff\xd8\xff", **feeds,
                   "zh/page/": b'<div id="comment-12">', **{p: f'<link rel="canonical" href="{live.ORIGIN}/{p}">'.encode()
                                                          for p in ("zh/", "en/")}}
        receipt = {"revision":"abc", "files":{"sitemap.xml":hashlib.sha256(b"map").hexdigest()},
                   "feeds":{p:live.feed_rows(xml) for p, xml in feeds.items()}}
        read = lambda path: fixture[path.partition("?")[0]]
        for key, value in (("release.json", b'{"revision":"old"}'), ("sitemap.xml", b"old"),
                           ("comments/feed/", rss+b"<script/>"), ("zh/page/", b"missing anchor"),
                           (live.CDN_LOGO, b"<html>not an image</html>")):
            with self.subTest(key=key), patch.dict(fixture, {key:value}), self.assertRaises(RuntimeError):
                live.verify(receipt, read, attempts=1, delay=0)
        live.verify(json.loads(json.dumps(receipt)), read, attempts=1, delay=0)
        receipt["pages"] = ["zh/", "en/"]
        receipt["files"]["assets/site.css"] = live.digest(b"new")
        fixture["assets/site.css"] = b"new"
        with self.assertRaises(RuntimeError):
            live.verify(receipt, read, attempts=1, delay=0)
        for path in receipt["pages"]:
            fixture[path] += b'<meta name="site-revision" content="abc">'
        live.verify(receipt, read, attempts=1, delay=0)
        fixture["assets/site.css"] = b"stale"
        with self.assertRaises(RuntimeError):
            live.verify(receipt, read, attempts=1, delay=0)
