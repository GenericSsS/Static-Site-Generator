VOID_TAGS = {
    "area",
    "base",
    "br",
    "col",
    "embed",
    "hr",
    "img",
    "input",
    "link",
    "meta",
    "source",
    "track",
    "wbr",
}


class HTMLNode:
    def __init__(self, tag=None, value=None, children=None, props=None):
        self.tag, self.value, self.children, self.props = tag, value, children, props

    def to_html(self):
        raise NotImplementedError

    def props_to_html(self):
        return (
            "".join([f' {prop}="{self.props[prop]}"' for prop in self.props])
            if self.props is not None
            else ""
        )

    def __repr__(self):
        return f"{self}\n-tag: {self.tag}\n-value: {self.value}\n-children: {self.children}\n-props:\n{self.props_to_html()}"


class LeafNode(HTMLNode):
    def __init__(self, tag, value, props=None):
        super().__init__(tag, value, None, props)

    def to_html(self):
        if self.value is None:
            raise ValueError("No text!")
        if self.tag is not None:
            return (
                f"<{self.tag}{self.props_to_html()}>{self.value}</{self.tag}>"
                if self.tag not in VOID_TAGS
                else f"<{self.tag}{self.props_to_html()}>"
            )
        return self.value

    def __repr__(self):
        return f"{self}\n-tag: {self.tag}\n-value: {self.value}\n-props:\n{self.props_to_html()}"


class ParentNode(HTMLNode):
    def __init__(self, tag, children, props=None):
        super().__init__(tag, None, children, props)

    def to_html(self):
        if self.tag is None:
            raise ValueError("No tag!")
        if self.children is None:
            raise ValueError("No children!")
        return f"<{self.tag}>{''.join([child.to_html() for child in self.children])}</{self.tag}>"
