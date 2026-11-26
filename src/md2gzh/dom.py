"""A small standard-library HTML tree shared by the output transformations."""

from dataclasses import dataclass, field
from html import escape
from html.parser import HTMLParser
from typing import Dict, Iterator, List, Optional, Union


VOID_ELEMENTS = frozenset({
    "area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta",
    "param", "source", "track", "wbr",
})


@dataclass
class Comment:
    """A raw HTML comment, retained during conversion."""

    text: str


@dataclass
class Element:
    """An HTML element; an empty tag denotes a transparent document root."""

    tag: str
    attrs: Dict[str, Optional[str]] = field(default_factory=dict)
    children: List["Node"] = field(default_factory=list)
    theme_key: Optional[str] = None


Node = Union[Element, Comment, str]


class FragmentParser(HTMLParser):
    """Parse a fragment, dropping style blocks and class/id attributes."""

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.root = Element("")
        self.stack = [self.root]
        self.dropping_style = False

    def handle_starttag(self, tag: str, attrs: List[tuple]) -> None:
        if tag == "style":
            self.dropping_style = True
            return
        if self.dropping_style:
            return
        node = Element(tag, {key: value for key, value in attrs if key not in {"class", "id"}})
        self.stack[-1].children.append(node)
        if tag not in VOID_ELEMENTS:
            self.stack.append(node)

    def handle_startendtag(self, tag: str, attrs: List[tuple]) -> None:
        if tag == "style" or self.dropping_style:
            return
        self.handle_starttag(tag, attrs)
        if tag not in VOID_ELEMENTS:
            self.handle_endtag(tag)

    def handle_endtag(self, tag: str) -> None:
        if self.dropping_style:
            if tag == "style":
                self.dropping_style = False
            return
        for index in range(len(self.stack) - 1, 0, -1):
            if self.stack[index].tag == tag:
                del self.stack[index:]
                break

    def handle_data(self, data: str) -> None:
        if not self.dropping_style:
            self.stack[-1].children.append(data)

    def handle_comment(self, data: str) -> None:
        if not self.dropping_style:
            self.stack[-1].children.append(Comment(data))


def parse_fragment(html: str) -> Element:
    """Parse generated HTML without relying on a browser or third-party DOM."""
    parser = FragmentParser()
    parser.feed(html)
    parser.close()
    return parser.root


def elements(root: Element) -> Iterator[Element]:
    """Yield elements in document order, including the given root."""
    yield root
    for child in root.children:
        if isinstance(child, Element):
            yield from elements(child)


def serialize(node: Node) -> str:
    """Serialize escaped text and attributes, preserving code whitespace."""
    if isinstance(node, str):
        return escape(node, quote=False)
    if isinstance(node, Comment):
        return "<!--" + node.text + "-->"
    # Script elements use HTML's raw-text parsing mode. Escaping their text
    # would silently rewrite author HTML; this formatter is not a sanitizer.
    children = "".join(
        child if node.tag == "script" and isinstance(child, str) else serialize(child)
        for child in node.children
    )
    if not node.tag:
        return children
    attrs = "".join(
        " " + key if value is None else f' {key}="{escape(value, quote=True)}"'
        for key, value in node.attrs.items()
    )
    opening = f"<{node.tag}{attrs}>"
    return opening if node.tag in VOID_ELEMENTS else opening + children + f"</{node.tag}>"
