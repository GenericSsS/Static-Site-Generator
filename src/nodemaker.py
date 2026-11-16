import re

from textnode import TextNode


def split_nodes_delimiter(old_nodes, delimiter, text_type):
    new_nodes = []
    for node in old_nodes:
        if node.text.count(delimiter) % 2 == 1:
            raise ValueError("Unclosed delimitters!")
        split_text = node.text.split(delimiter)
        for i in range(len(split_text)):
            split_text[i] = (
                TextNode(split_text[i], text_type)
                if i % 2 == 1
                else TextNode(split_text[i], node.text_type)
            )
        new_nodes.extend(list(filter(lambda x: x.text != "", split_text)))
    return new_nodes


def extract_markdown_images(text):
    return re.findall(r"!\[(.*?)\]\((.*?)\)", text)


def extract_markdown_links(text):
    return re.findall(r"(?<!!)\[(.*?)\]\((.*?)\)", text)
