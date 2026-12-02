import unittest

from bs4 import BeautifulSoup
from article_sections import add_sections


class ArticleSections(unittest.TestCase):
    def test_imported_toc_removed_without_changing_citations_or_authored_content(self):
        heading = '<h2 data-x=">">One</h2><h3>Two</h3>'
        marker = '<nav class="inline-toc side-box" data-toc=""></nav>'
        code = '<pre><code>' + marker + '</code></pre><p><code>[toc]</code></p>'
        authored = '<nav><a href="#old">Contents</a></nav><p>工作目录</p>'
        original = add_sections(heading + code + authored)
        self.assertEqual(add_sections(marker + heading + '<p>[[ToC]]</p>' + code + authored), original)
        self.assertEqual(add_sections('<p id="old">[toc]</p>' + marker), ('<span id="old"></span>', []))
        self.assertEqual(add_sections('<blockquote><p>[toc]</p></blockquote>')[0],
                         '<blockquote><p>[toc]</p></blockquote>')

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
