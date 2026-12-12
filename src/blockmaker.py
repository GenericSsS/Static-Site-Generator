import re
from enum import Enum

from htmlnode import LeafNode, ParentNode
from nodemaker import text_to_textnodes
from textnode import text_node_to_html_node

BlockType = Enum("BlockType", ["PARA", "HEAD", "CODE", "QUOTE", "UNORDER", "ORDER"])


def markdown_to_blocks(markdown):
    return list(filter(lambda x: x != "", [x.strip() for x in markdown.split("\n\n")]))


def block_to_block_type(markdown):
    if re.fullmatch(r"#{1,6} .*", markdown):
        return BlockType.HEAD
    elif re.fullmatch(r"```\n.*```", markdown, re.DOTALL):
        return BlockType.CODE
    elif re.fullmatch(r"(?:>.*\n?)*", markdown):
        return BlockType.QUOTE
    elif re.fullmatch(r"(?:- .*\n?)*", markdown):
        return BlockType.UNORDER
    passes = True
    for index, line in enumerate(markdown.split("\n")):
        if not line.startswith(f"{index + 1}. "):
            passes = False
            break
    return BlockType.ORDER if passes else BlockType.PARA


def markdown_to_html_node(markdown):
    blocks = markdown_to_blocks(markdown)
    full_node = ParentNode("div", [])
    parent = None
    for block in blocks:
        match block_to_block_type(block):
            case BlockType.PARA:
                parent = ParentNode("p", [])
                residue = ""
            case BlockType.HEAD:
                hashes = re.match(r"#*", block)
                if hashes:
                    parent = ParentNode(f"h{len(hashes.group())}", [])
                residue = r"#+ "
            case BlockType.CODE:
                parent = ParentNode("pre", [])
                residue = "```\n*"
            case BlockType.QUOTE:
                parent = ParentNode("blockquote", [])
                residue = "> "
            case BlockType.UNORDER:
                parent = ParentNode("ul", [])
                residue = "- "
            case BlockType.ORDER:
                parent = ParentNode("ol", [])
                residue = r"[1-9]\. "
        if parent is not None:
            cleaned = re.sub(residue, "", block)
            parent.children = (
                [LeafNode("code", cleaned)]
                if parent.tag == "pre"
                else [
                    ParentNode(
                        "li",
                        [
                            text_node_to_html_node(noed)
                            for noed in text_to_textnodes(node)
                        ],
                    )
                    for node in cleaned.split("\n")
                ]
                if parent.tag == "ol" or parent.tag == "ul"
                else [
                    text_node_to_html_node(node)
                    for node in text_to_textnodes(cleaned.replace("\n", " "))
                ]
            )
            full_node.children.append(parent)
    return full_node
