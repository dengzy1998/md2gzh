"""Turn external article links into numbered references and URL endnotes."""

import re
from typing import Dict, List

from .dom import Element, Node, elements


def is_external(href: str) -> bool:
    """Recognize absolute and protocol-relative URLs, leaving local links alone."""
    href = href.strip()
    return href.startswith("//") or bool(re.match(r"^[a-zA-Z][a-zA-Z0-9+.-]*:", href))


def add_footnotes(root: Element) -> None:
    """Mutate a tree, reusing numbers for identical URLs; skip image links."""
    numbers: Dict[str, int] = {}

    def replace_links(parent: Element) -> None:
        updated: List[Node] = []
        for child in parent.children:
            if not isinstance(child, Element):
                updated.append(child)
                continue
            raw_href = child.attrs.get("href") or ""
            href = raw_href.strip()
            image_link = child.tag == "a" and any(node.tag == "img" for node in elements(child))
            if child.tag == "a" and is_external(href) and not image_link:
                number = numbers.setdefault(href, len(numbers) + 1)
                # Raw author HTML may contain nested anchors. Reserve the
                # outer number first, then process descendants before unwrapping.
                replace_links(child)
                updated.extend(child.children)
                updated.append(Element("sup", children=[f"[{number}]"]))
            else:
                replace_links(child)
                updated.append(child)
        parent.children = updated

    replace_links(root)
    if numbers:
        notes = Element("section", children=[
            Element("h2", children=["链接 / Links"]),
            Element("ol", children=[
                Element("li", children=[url]) for url in numbers
            ]),
        ])
        root.children.extend(["\n", notes])
