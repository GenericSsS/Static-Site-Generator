import unittest

from htmlnode import HTMLNode, LeafNode


class TestHTMLNode(unittest.TestCase):
    def test_props_to_html(self):
        self.assertEqual(
            HTMLNode(
                props={
                    "href": "https://www.google.com",
                    "target": "_blank",
                }
            ).props_to_html(),
            ' href="https://www.google.com" target="_blank"',
        )
        self.assertEqual(HTMLNode().props_to_html(), "")

    def test_leaf_to_html_p(self):
        self.assertEqual(
            LeafNode("p", "Hello, world!").to_html(), "<p>Hello, world!</p>"
        )
        self.assertEqual(
            LeafNode(None, value="Hello, world!").to_html(), "Hello, world!"
        )
        self.assertEqual(
            LeafNode("a", "Click me!", {"href": "https://www.google.com"}).to_html(),
            '<a href="https://www.google.com">Click me!</a>',
        )


if __name__ == "__main__":
    unittest.main()
