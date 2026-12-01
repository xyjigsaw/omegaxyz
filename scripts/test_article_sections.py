import unittest

from bs4 import BeautifulSoup
from article_sections import add_sections


class ArticleSections(unittest.TestCase):
    def test_existing_ids_duplicates_numbering_and_excluded_markup(self):
        source = ('<h1>题目</h1><pre><h2>code</h2></pre><h2 id="kept">Kept</h2>\n'
                  '<h2 title="a > b">A <i>test</i></h2><h3>A test</h3><i id="section-3"></i>')
        html, refs = add_sections(source)
        self.assertEqual(refs, [("题目", "sec-题目"), ("Kept", "kept"), ("A test", "sec-a-test"),
                                ("A test", "sec-a-test-2")])
        soup = BeautifulSoup(html, "html.parser")
        self.assertEqual(soup.select_one("#section-3-2").parent["id"], "sec-a-test")
        self.assertEqual(soup.select_one("#heading-1").parent["id"], "sec-题目")
        self.assertIn('<pre><h2>code</h2></pre>', html)
        self.assertIn('title="a > b"', html)
        newer = add_sections("<h2>Introduction</h2>" + source)[1]
        self.assertEqual(refs, newer[1:])
