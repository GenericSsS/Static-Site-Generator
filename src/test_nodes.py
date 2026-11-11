import unittest

from htmlnode import HTMLNode, LeafNode, ParentNode
from textnode import TextNode, TextType, text_node_to_html_node


class TestNodes(unittest.TestCase):
    def test_eq(self):
        self.assertEqual(
            TextNode("test", TextType.PLAIN), TextNode("test", TextType.PLAIN)
        )
        self.assertEqual(
            TextNode("italic", TextType.ITALIC), TextNode("italic", TextType.ITALIC)
        )
        self.assertEqual(
            TextNode("link", TextType.LINK, "https://www.boot.dev/"),
            TextNode("link", TextType.LINK, "https://www.boot.dev/"),
        )
        self.assertNotEqual(
            TextNode("test", TextType.PLAIN), TextNode("different", TextType.PLAIN)
        )
        self.assertNotEqual(
            TextNode("test", TextType.PLAIN), TextNode("test", TextType.BOLD)
        )
        self.assertNotEqual(
            TextNode("test", TextType.PLAIN),
            TextNode("test", TextType.LINK, "https://www.google.com/"),
        )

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

    def test_leaf_to_html(self):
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
        self.assertRaises(ValueError, LeafNode("error", None).to_html)

    def test_parent_to_html_with_children(self):
        self.assertEqual(
            ParentNode("div", [LeafNode("span", "child")]).to_html(),
            "<div><span>child</span></div>",
        )
        self.assertEqual(
            ParentNode(
                "div", [ParentNode("span", [LeafNode("b", "grandchild")])]
            ).to_html(),
            "<div><span><b>grandchild</b></span></div>",
        )
        self.assertEqual(
            ParentNode(
                "div", [LeafNode("span", "child"), LeafNode("span", "otherchild")]
            ).to_html(),
            "<div><span>child</span><span>otherchild</span></div>",
        )
        self.assertEqual(ParentNode("p", []).to_html(), "<p></p>")
        self.assertRaises(ValueError, ParentNode("error", None).to_html)
        self.assertRaises(ValueError, ParentNode(None, []).to_html)

    def test_text_to_html(self):
        self.assertEqual(
            text_node_to_html_node(TextNode("Hello world!", TextType.PLAIN)).to_html(),
            "Hello world!",
        )
        self.assertEqual(
            text_node_to_html_node(
                TextNode("Click me!", TextType.LINK, "https://www.google.com")
            ).to_html(),
            '<a href="https://www.google.com">Click me!</a>',
        )
        self.assertEqual(
            text_node_to_html_node(
                TextNode("Cool photo", TextType.IMAGE, "Insert Link Here")
            ).to_html(),
            '<img src="Insert Link Here" alt="Cool photo">',
        )


if __name__ == "__main__":
    unittest.main()
