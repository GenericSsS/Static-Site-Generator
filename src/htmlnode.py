class HTMLNode:
    def __init__(self, tag=None, value=None, children=None, props=None):
        self.tag, self.value, self.children, self.props = tag, value, children, props

    def to_html(self):
        raise NotImplementedError

    def props_to_html(self):
        if self.props is not None:
            result = ""
            for prop in self.props:
                result += f' {prop}="{self.props[prop]}"'
            return result
        return ""

    def __repr__(self):
        return f"{self}\n-tag: {self.tag}\n-value: {self.value}\n-children: {self.children}\n-props:\n{self.props_to_html()}"


class LeafNode(HTMLNode):
    def __init__(self, tag, value, props=None):
        super().__init__(tag, value, None, props)

    def to_html(self):
        if self.value is None:
            raise ValueError("No text!")
        if self.tag is not None:
            if self.props is not None:
                return (
                    f'<{self.tag} href="{self.props["href"]}">{self.value}</{self.tag}>'
                    if "href" in self.props
                    else f'<{self.tag} src="{self.props["src"]}" alt="{self.props["alt"]}">'
                )
            return f"<{self.tag}>{self.value}</{self.tag}>"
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
        children_to_html = ""
        for child in self.children:
            children_to_html += child.to_html()
        return f"<{self.tag}>{children_to_html}</{self.tag}>"
