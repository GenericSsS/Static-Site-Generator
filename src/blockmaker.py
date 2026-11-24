def markdown_to_blocks(markdown):
    return list(filter(lambda x: x != "", [x.strip() for x in markdown.split("\n\n")]))
