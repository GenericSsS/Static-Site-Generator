import unittest

from generator import extract_title
from htmlnode import HTMLNode, LeafNode, ParentNode
from markdown_refactor import (
    BlockType,
    block_to_block_type,
    markdown_to_blocks,
    markdown_to_html_node,
)
from nodemaker import (
    extract_markdown_images,
    extract_markdown_links,
    split_nodes_delimiter,
    split_nodes_image,
    split_nodes_link,
    text_to_textnodes,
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
                    TextNode(
                        "**Now** the bold word is at the other edge!", TextType.PLAIN
                    )
                ],
                "**",
                TextType.BOLD,
            ),
            [
                TextNode("Now", TextType.BOLD),
                TextNode(" the bold word is at the other edge!", TextType.PLAIN),
            ],
        )
        self.assertEqual(
            split_nodes_delimiter(
                [
                    TextNode(
                        "Wow, **two** bolded words in **one** TextNode!", TextType.PLAIN
                    )
                ],
                "**",
                TextType.BOLD,
            ),
            [
                TextNode("Wow, ", TextType.PLAIN),
                TextNode("two", TextType.BOLD),
                TextNode(" bolded words in ", TextType.PLAIN),
                TextNode("one", TextType.BOLD),
                TextNode(" TextNode!", TextType.PLAIN),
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

    def test_split_images(self):
        self.assertEqual(
            split_nodes_image(
                [
                    TextNode(
                        "This is text with an ![image](https://i.imgur.com/zjjcJKZ.png) in the middle",
                        TextType.PLAIN,
                    )
                ]
            ),
            [
                TextNode("This is text with an ", TextType.PLAIN),
                TextNode("image", TextType.IMAGE, "https://i.imgur.com/zjjcJKZ.png"),
                TextNode(" in the middle", TextType.PLAIN),
            ],
        )
        self.assertEqual(
            split_nodes_image(
                [
                    TextNode(
                        "Wow, ![two](https://i.imgur.com/zjjcJKZ.png) images in ![one](https://i.imgur.com/3elNhQu.png) TextNode!",
                        TextType.PLAIN,
                    )
                ]
            ),
            [
                TextNode("Wow, ", TextType.PLAIN),
                TextNode("two", TextType.IMAGE, "https://i.imgur.com/zjjcJKZ.png"),
                TextNode(" images in ", TextType.PLAIN),
                TextNode("one", TextType.IMAGE, "https://i.imgur.com/3elNhQu.png"),
                TextNode(" TextNode!", TextType.PLAIN),
            ],
        )
        self.assertEqual(
            split_nodes_image(
                [
                    TextNode(
                        "And ![now](https://i.imgur.com/zjjcJKZ.png), there's",
                        TextType.PLAIN,
                    ),
                    TextNode(
                        "multiple ![nodes](https://i.imgur.com/3elNhQu.png) to filter!",
                        TextType.PLAIN,
                    ),
                ]
            ),
            [
                TextNode("And ", TextType.PLAIN),
                TextNode("now", TextType.IMAGE, "https://i.imgur.com/zjjcJKZ.png"),
                TextNode(", there's", TextType.PLAIN),
                TextNode("multiple ", TextType.PLAIN),
                TextNode("nodes", TextType.IMAGE, "https://i.imgur.com/3elNhQu.png"),
                TextNode(" to filter!", TextType.PLAIN),
            ],
        )
        self.assertEqual(
            split_nodes_image(
                [
                    TextNode(
                        "This is text with a [link](https://i.imgur.com/zjjcJKZ.png) in the middle",
                        TextType.PLAIN,
                    )
                ]
            ),
            [
                TextNode(
                    "This is text with a [link](https://i.imgur.com/zjjcJKZ.png) in the middle",
                    TextType.PLAIN,
                )
            ],
        )
        self.assertEqual(
            split_nodes_image([TextNode("Preprocessed text", TextType.PLAIN)]),
            [TextNode("Preprocessed text", TextType.PLAIN)],
        )

    def test_split_links(self):
        self.assertEqual(
            split_nodes_link(
                [
                    TextNode(
                        "This is text with a [link](https://i.imgur.com/zjjcJKZ.png) in the middle",
                        TextType.PLAIN,
                    )
                ]
            ),
            [
                TextNode("This is text with a ", TextType.PLAIN),
                TextNode("link", TextType.LINK, "https://i.imgur.com/zjjcJKZ.png"),
                TextNode(" in the middle", TextType.PLAIN),
            ],
        )
        self.assertEqual(
            split_nodes_link(
                [
                    TextNode(
                        "Wow, [two](https://i.imgur.com/zjjcJKZ.png) links in [one](https://i.imgur.com/3elNhQu.png) TextNode!",
                        TextType.PLAIN,
                    )
                ]
            ),
            [
                TextNode("Wow, ", TextType.PLAIN),
                TextNode("two", TextType.LINK, "https://i.imgur.com/zjjcJKZ.png"),
                TextNode(" links in ", TextType.PLAIN),
                TextNode("one", TextType.LINK, "https://i.imgur.com/3elNhQu.png"),
                TextNode(" TextNode!", TextType.PLAIN),
            ],
        )
        self.assertEqual(
            split_nodes_link(
                [
                    TextNode(
                        "And [now](https://i.imgur.com/zjjcJKZ.png), there's",
                        TextType.PLAIN,
                    ),
                    TextNode(
                        "multiple [nodes](https://i.imgur.com/3elNhQu.png) to filter!",
                        TextType.PLAIN,
                    ),
                ]
            ),
            [
                TextNode("And ", TextType.PLAIN),
                TextNode("now", TextType.LINK, "https://i.imgur.com/zjjcJKZ.png"),
                TextNode(", there's", TextType.PLAIN),
                TextNode("multiple ", TextType.PLAIN),
                TextNode("nodes", TextType.LINK, "https://i.imgur.com/3elNhQu.png"),
                TextNode(" to filter!", TextType.PLAIN),
            ],
        )
        self.assertEqual(
            split_nodes_link(
                [
                    TextNode(
                        "This is text with an ![image](https://i.imgur.com/zjjcJKZ.png) in the middle",
                        TextType.PLAIN,
                    )
                ]
            ),
            [
                TextNode(
                    "This is text with an ![image](https://i.imgur.com/zjjcJKZ.png) in the middle",
                    TextType.PLAIN,
                )
            ],
        )
        self.assertEqual(
            split_nodes_link([TextNode("Preprocessed text", TextType.PLAIN)]),
            [TextNode("Preprocessed text", TextType.PLAIN)],
        )

    def test_text_to_textnodes(self):
        self.assertEqual(
            text_to_textnodes(
                "This is **text** with an _italic_ word and a `code block` and an ![obi wan image](https://i.imgur.com/fJRm4Vk.jpeg) and a [link](https://boot.dev)"
            ),
            [
                TextNode("This is ", TextType.PLAIN),
                TextNode("text", TextType.BOLD),
                TextNode(" with an ", TextType.PLAIN),
                TextNode("italic", TextType.ITALIC),
                TextNode(" word and a ", TextType.PLAIN),
                TextNode("code block", TextType.CODE),
                TextNode(" and an ", TextType.PLAIN),
                TextNode(
                    "obi wan image", TextType.IMAGE, "https://i.imgur.com/fJRm4Vk.jpeg"
                ),
                TextNode(" and a ", TextType.PLAIN),
                TextNode("link", TextType.LINK, "https://boot.dev"),
            ],
        )


class TestBlocks(unittest.TestCase):
    def test_markdown_to_blocks(self):
        self.assertEqual(
            markdown_to_blocks("""
This is **bolded** paragraph

This is another paragraph with _italic_ text and `code` here
This is the same paragraph on a new line

- This is a list
- with items"""),
            [
                "This is **bolded** paragraph",
                "This is another paragraph with _italic_ text and `code` here\nThis is the same paragraph on a new line",
                "- This is a list\n- with items",
            ],
        )
        self.assertEqual(
            markdown_to_blocks("""
ONE BILLION NEWLINES










BOTTOM TEXT"""),
            ["ONE BILLION NEWLINES", "BOTTOM TEXT"],
        )
        self.assertEqual(
            markdown_to_blocks("""
This is markdown

            with leading

and trailing whitespace.             """),
            ["This is markdown", "with leading", "and trailing whitespace."],
        )
        self.assertEqual(markdown_to_blocks(""), [])

    def test_block_to_blocktype(self):
        self.assertEqual(block_to_block_type("#### This is a header"), BlockType.HEAD)
        self.assertEqual(
            block_to_block_type(
                """```
This is a code block
This should return CODE```"""
            ),
            BlockType.CODE,
        )
        self.assertEqual(
            block_to_block_type(
                """> This is a quote block
>This should return QUOTE"""
            ),
            BlockType.QUOTE,
        )
        self.assertEqual(
            block_to_block_type(
                """- This is an unordered list
- This should return UNORDER"""
            ),
            BlockType.UNORDER,
        )
        self.assertEqual(
            block_to_block_type(
                """1. This is an ordered list
2. Each line will be analyzed seperately
3. This should return ORDER"""
            ),
            BlockType.ORDER,
        )
        self.assertEqual(block_to_block_type("#####False header"), BlockType.PARA)
        self.assertEqual(block_to_block_type("```False code```"), BlockType.PARA)
        self.assertEqual(
            block_to_block_type(
                """-This is a false list
-This should return PARA"""
            ),
            BlockType.PARA,
        )
        self.assertEqual(
            block_to_block_type(
                """1.This is a false ordered list
2.This should return PARA"""
            ),
            BlockType.PARA,
        )
        self.assertEqual(
            block_to_block_type(
                """1. This is another false ordered list
3. The numbers are out of order
2. This should return PARA"""
            ),
            BlockType.PARA,
        )

    def test_markdown_to_html_node(self):
        self.assertEqual(
            markdown_to_html_node(
                "# TEST\n\nThis is a test for the _markdown to html node_ function.\nIt should **hopefully** return a node with proper [HTML](https://en.wikipedia.org/wiki/HTML) syntax.\n\n## OUTPUT\n\nIf this function works, it will:\n\n1. Separate the markdown into various blocks.\n2. Transform the markdown syntax into _HTML syntax_.\n3. Wrap everything up into one HTMLNode.\n4. **Not crash spectacularly.**\n\n### CODE BLOCKS\n\nCode blocks need to he handled differently from other blocks.\n\n```\nFor instance, this code block should have **no** parsing done to it.\nEven though there are _various_ cases of special syntax```"
            ).to_html(),
            '<div><h1>TEST</h1><p>This is a test for the <i>markdown to html node</i> function. It should <b>hopefully</b> return a node with proper <a href="https://en.wikipedia.org/wiki/HTML">HTML</a> syntax.</p><h2>OUTPUT</h2><p>If this function works, it will:</p><ol><li>Separate the markdown into various blocks.</li><li>Transform the markdown syntax into <i>HTML syntax</i>.</li><li>Wrap everything up into one HTMLNode.</li><li><b>Not crash spectacularly.</b></li></ol><h3>CODE BLOCKS</h3><p>Code blocks need to he handled differently from other blocks.</p><pre><code>For instance, this code block should have **no** parsing done to it.\nEven though there are _various_ cases of special syntax</code></pre></div>',
        )


class TestGenerator(unittest.TestCase):
    def test_extract_title(self):
        self.assertEqual(extract_title("# Hello world!"), "Hello world!")
        self.assertEqual(extract_title("\n# Newline test"), "Newline test")
        self.assertRaises(ValueError, extract_title, "## Fake title")


if __name__ == "__main__":
    unittest.main()
