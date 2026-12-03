import io
import unittest
from unittest.mock import Mock
from urllib.error import HTTPError

from check_new_covers import LIMIT, cover_size, report


class CoverAdviceTests(unittest.TestCase):
    url = "https://cdn.omegaxyz.com/cover.webp"

    def entry(self, slug, **fields):
        return {"type": "post", "url": slug + "/", "title_zh": slug, **fields}

    def test_only_new_posts_and_the_effective_cover(self):
        entries = [self.entry("old", thumbnail="old"), self.entry("page", type="page", thumbnail="page"),
                   self.entry("no-image"), self.entry("explicit", thumbnail=self.url, content_zh='<img src="other">'),
                   self.entry("first-image", content_zh=f'<img src="{self.url}">')]
        measure = Mock(return_value=LIMIT + 1)
        summary = report(entries, {"zh/old/": []}, measure)
        measure.assert_called_once_with(self.url)
        self.assertEqual(summary.count("超过 150 KiB"), 2)
        self.assertIn("first-image", summary)

    def test_threshold_and_unreachable(self):
        entries = [self.entry("new", thumbnail=self.url)]
        self.assertNotIn("超过", report(entries, {}, lambda _: LIMIT))
        self.assertIn("已跳过", report(entries, {}, Mock(side_effect=TimeoutError())))

    def test_safe_requests_and_bounded_fallback(self):
        fetch = Mock()
        self.assertIsNone(cover_size("https://external.example/image", fetch))
        fetch.assert_not_called()
        head = io.BytesIO()
        head.headers = {"Content-Length": str(LIMIT + 100)}
        fetch.return_value = head
        self.assertEqual(cover_size(self.url, fetch), LIMIT + 100)
        self.assertEqual(fetch.call_args.args[0].get_method(), "HEAD")
        fetch.side_effect = [HTTPError(self.url, 405, "", {}, None), io.BytesIO(b"a" * (LIMIT * 2))]
        self.assertEqual(cover_size(self.url, fetch), LIMIT + 1)
