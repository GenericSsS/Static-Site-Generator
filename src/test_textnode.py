import unittest

from textnode import TextNode, TextType


class TestTextNode(unittest.TestCase):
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


if __name__ == "__main__":
    unittest.main()
