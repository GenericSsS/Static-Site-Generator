from enum import Enum

TextType = Enum("TextType", ["PLAIN", "BOLD", "ITALIC", "CODE", "LINK", "IMAGE"])


class TextNode:
    def __init__(self, text: str, text_type: TextType, url=None):
        self.text, self.text_type, self.url = text, text_type, url

    def __eq__(self, other):
        return (
            self.text == other.text
            and self.text_type == other.text_type
            and self.url == other.url
        )

    def __repr__(self):
        return f"TextNode({self.text}, {self.text_type}, {self.url})"
