"""A small standard-library HTML tree shared by the output transformations."""

from dataclasses import dataclass, field
from html import escape
from html.parser import HTMLParser
from typing import Dict, Iterator, List, Optional, Union

from .safeio import MAX_INPUT_BYTES

MAX_NESTING = 100
MAX_NODES = 100_000
MAX_OUTPUT_BYTES = 32 * 1024 * 1024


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
        self.node_count = 0

    def _append_node(self, node: Node) -> None:
        self.node_count += 1
        if self.node_count > MAX_NODES:
            raise ValueError("HTML node count exceeds limit")
        self.stack[-1].children.append(node)

    def handle_starttag(self, tag: str, attrs: List[tuple]) -> None:
        if tag == "style":
            self.dropping_style = True
            return
        if self.dropping_style:
            return
        if len(self.stack) >= MAX_NESTING:
            raise ValueError("HTML nesting exceeds limit")
        node = Element(tag, {key: value for key, value in attrs if key not in {"class", "id"}})
        self._append_node(node)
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
            self._append_node(data)

    def handle_comment(self, data: str) -> None:
        if not self.dropping_style:
            self._append_node(Comment(data))


def parse_fragment(html: str) -> Element:
    """Parse generated HTML without relying on a browser or third-party DOM."""
    if len(html) > MAX_INPUT_BYTES * 4:
        raise ValueError("HTML exceeds size limit")
    try:
        encoded_size = len(html.encode("utf-8"))
    except UnicodeEncodeError as exc:
        # Preserve the public UnicodeError/ValueError exception hierarchy.
        raise UnicodeEncodeError(exc.encoding, exc.object, exc.start, exc.end,
                                 "HTML must contain valid UTF-8 text") from exc
    if encoded_size > MAX_INPUT_BYTES * 4:
        raise ValueError("HTML exceeds size limit")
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
    """Serialize escaped chunks under a total UTF-8 output budget."""
    def chunks(item):
        if isinstance(item, str):
            yield escape(item, quote=False)
            return
        if isinstance(item, Comment):
            yield "<!--" + item.text + "-->"
            return
        if item.tag:
            attrs = "".join(
                " " + key if value is None else f' {key}="{escape(value, quote=True)}"'
                for key, value in item.attrs.items()
            )
            yield f"<{item.tag}{attrs}>"
            if item.tag in VOID_ELEMENTS:
                return
        for child in item.children:
            # Preserve the explicitly trusted author-HTML contract for scripts.
            if item.tag == "script" and isinstance(child, str):
                yield child
            else:
                yield from chunks(child)
        if item.tag:
            yield f"</{item.tag}>"

    parts, total = [], 0
    for part in chunks(node):
        total += len(part.encode("utf-8"))
        if total > MAX_OUTPUT_BYTES:
            raise ValueError("HTML output size limit exceeded")
        parts.append(part)
    return "".join(parts)
