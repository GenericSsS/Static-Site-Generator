import unittest

from htmlnode import HTMLNode


class TestHTMLNode(unittest.TestCase):
    def test_props_to_html(self):
        test_node = HTMLNode(props={"href": "https://www.google.com","target": "_blank",})
        self.assertEqual(test_node.props_to_html(), ' href="https://www.google.com" target="_blank"')
        self.assertEqual(HTMLNode().props_to_html(), "")

if __name__ == "__main__":
    unittest.main()
