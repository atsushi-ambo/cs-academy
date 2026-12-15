import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "exercises"))
import practice


class RenderTag(unittest.TestCase):
    def test_plain_and_escaped_text(self):
        self.assertEqual(practice.render_tag("p", "Hello"), "<p>Hello</p>")
        self.assertEqual(
            practice.render_tag("p", "2 < 3 & 4 > 1"),
            "<p>2 &lt; 3 &amp; 4 &gt; 1</p>",
        )

    def test_attributes_escaped(self):
        self.assertEqual(
            practice.render_tag("a", "Docs", {"href": "/docs?a=1&b=2", "class": "btn"}),
            '<a href="/docs?a=1&amp;b=2" class="btn">Docs</a>',
        )


class CssSpecificity(unittest.TestCase):
    def test_counts_and_comparison(self):
        self.assertEqual(practice.css_specificity("#nav .item a"), (1, 1, 1))
        self.assertEqual(practice.css_specificity(".card .title"), (0, 2, 0))
        self.assertEqual(practice.css_specificity("main ul li"), (0, 0, 3))
        self.assertGreater(
            practice.css_specificity("#hero"),
            practice.css_specificity(".a .b .c"),
        )


class TotalBoxWidth(unittest.TestCase):
    def test_content_box(self):
        self.assertEqual(
            practice.total_box_width(200, padding=10, border=2, margin=8, border_box=False),
            240,
        )

    def test_border_box(self):
        self.assertEqual(
            practice.total_box_width(200, padding=10, border=2, margin=8, border_box=True),
            216,
        )


if __name__ == "__main__":
    unittest.main()
