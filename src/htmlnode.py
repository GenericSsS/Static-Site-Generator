class HTMLNode:
    def __init__(self, tag=None, value=None, children=None, props=None):
        self.tag, self.value, self.children, self.props = tag, value, children, props

    def to_html(self):
        raise NotImplementedError

    def props_to_html(self):
        try:
            result = ""
            for prop in self.props:
                result += f' {prop}="{self.props[prop]}"'
            return result
        except Exception:
            return ""

    def __repr__(self):
        return f"{self}\n-tag: {self.tag}\n-value: {self.value}\n-children: {self.children}\n-props:\n{self.props_to_html()}"
