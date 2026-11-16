import unittest

from htmlnode import HTMLNode, LeafNode, ParentNode
from nodemaker import (
    extract_markdown_images,
    extract_markdown_links,
    split_nodes_delimiter,
)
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
                props={"href": "https://www.google.com", "target": "_blank"}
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

    def test_split_nodes_delimitter(self):
        self.assertEqual(
            split_nodes_delimiter(
                [TextNode("This is text with a `code block` word", TextType.PLAIN)],
                "`",
                TextType.CODE,
            ),
            [
                TextNode("This is text with a ", TextType.PLAIN),
                TextNode("code block", TextType.CODE),
                TextNode(" word", TextType.PLAIN),
            ],
        )
        self.assertEqual(
            split_nodes_delimiter(
                [TextNode("This is text with an _italic_ word", TextType.PLAIN)],
                "_",
                TextType.ITALIC,
            ),
            [
                TextNode("This is text with an ", TextType.PLAIN),
                TextNode("italic", TextType.ITALIC),
                TextNode(" word", TextType.PLAIN),
            ],
        )
        self.assertEqual(
            split_nodes_delimiter(
                [TextNode("Now the bold word is at the **edge!**", TextType.PLAIN)],
                "**",
                TextType.BOLD,
            ),
            [
                TextNode("Now the bold word is at the ", TextType.PLAIN),
                TextNode("edge!", TextType.BOLD),
            ],
        )
        self.assertEqual(
            split_nodes_delimiter(
                [
                    TextNode("And **now**, there's", TextType.PLAIN),
                    TextNode("multiple **nodes** to filter!", TextType.PLAIN),
                ],
                "**",
                TextType.BOLD,
            ),
            [
                TextNode("And ", TextType.PLAIN),
                TextNode("now", TextType.BOLD),
                TextNode(", there's", TextType.PLAIN),
                TextNode("multiple ", TextType.PLAIN),
                TextNode("nodes", TextType.BOLD),
                TextNode(" to filter!", TextType.PLAIN),
            ],
        )
        self.assertEqual(
            split_nodes_delimiter(
                [TextNode("Preprocessed text", TextType.BOLD)], "_", TextType.ITALIC
            ),
            [TextNode("Preprocessed text", TextType.BOLD)],
        )
        with self.assertRaises(ValueError):
            split_nodes_delimiter(
                [TextNode("open **delimiter", TextType.PLAIN)], "**", TextType.BOLD
            )

    def test_extract_markdown_images(self):
        self.assertListEqual(
            extract_markdown_images(
                "This is text with an ![image](https://i.imgur.com/zjjcJKZ.png)"
            ),
            [("image", "https://i.imgur.com/zjjcJKZ.png")],
        )
        self.assertEqual(
            extract_markdown_images(
                "This is text with a ![rick roll](https://i.imgur.com/aKaOqIh.gif) and ![obi wan](https://i.imgur.com/fJRm4Vk.jpeg)"
            ),
            [
                ("rick roll", "https://i.imgur.com/aKaOqIh.gif"),
                ("obi wan", "https://i.imgur.com/fJRm4Vk.jpeg"),
            ],
        )
        self.assertListEqual(
            extract_markdown_images(
                "This is text with a [link](https://i.imgur.com/zjjcJKZ.png)"
            ),
            [],
        )

    def test_extract_markdown_links(self):
        self.assertListEqual(
            extract_markdown_links(
                "This is text with a [link](https://i.imgur.com/zjjcJKZ.png)"
            ),
            [("link", "https://i.imgur.com/zjjcJKZ.png")],
        )
        self.assertEqual(
            extract_markdown_links(
                "This is text with a link [to boot dev](https://www.boot.dev) and [to youtube](https://www.youtube.com/@bootdotdev)"
            ),
            [
                ("to boot dev", "https://www.boot.dev"),
                ("to youtube", "https://www.youtube.com/@bootdotdev"),
            ],
        )
        self.assertListEqual(
            extract_markdown_links(
                "This is text with an ![image](https://i.imgur.com/zjjcJKZ.png)"
            ),
            [],
        )


if __name__ == "__main__":
    unittest.main()
