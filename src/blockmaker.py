import re
from enum import Enum

BlockType = Enum("BlockType", ["PARA", "HEAD", "CODE", "QUOTE", "UNORDER", "ORDER"])


def markdown_to_blocks(markdown):
    return list(filter(lambda x: x != "", [x.strip() for x in markdown.split("\n\n")]))


def block_to_block_type(markdown):
    if re.match(r"#{1,6} ", markdown):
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
