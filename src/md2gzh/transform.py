"""Convert Markdown to inline-only article HTML and optional local previews."""

from html import escape
from typing import Mapping, Optional, Union

from .dom import MAX_OUTPUT_BYTES, Element, parse_fragment, serialize
from .engine import render_markdown
from .footnotes import add_footnotes
from .themes import get_theme, validate_theme


def _add_captions(parent: Element) -> None:
    """Place a block-displayed caption after each image with nonempty alt text."""
    children = []
    for child in parent.children:
        children.append(child)
        if isinstance(child, Element):
            _add_captions(child)
            alt = child.attrs.get("alt") or ""
            if child.tag == "img" and alt:
                children.append(Element("span", children=[alt], theme_key="caption"))
    parent.children = children


def _apply_styles(node: Element, theme: Mapping[str, str], parent_tag: str = "", _budget=None) -> None:
    """Apply tag defaults before source inline CSS so author intent wins."""
    if _budget is None:
        _budget = [0]
    key = node.theme_key or node.tag
    if node.tag == "code" and parent_tag == "pre":
        key = "pre code"
    default = theme.get(key, "").strip()
    author = (node.attrs.get("style") or "").strip()
    combined = "; ".join(part.rstrip(";") for part in (default, author) if part)
    if combined:
        _budget[0] += len(combined.encode("utf-8")) + 1
        if _budget[0] > MAX_OUTPUT_BYTES:
            raise ValueError("HTML output size limit exceeded during styling")
        node.attrs["style"] = combined + ";"
    for child in node.children:
        if isinstance(child, Element):
            _apply_styles(child, theme, node.tag, _budget)


def transform_html(html: str, theme: Mapping[str, str], *, footnotes: bool = False) -> str:
    """Clean and style an HTML fragment using a resolved theme dictionary."""
    resolved = validate_theme(theme)
    tree = parse_fragment(html)
    root = Element("section", children=tree.children, theme_key="body")
    if footnotes:
        add_footnotes(root)
    _add_captions(root)
    _apply_styles(root, resolved)
    return serialize(root)


def wrap_preview(fragment: str, title: str = "md2gzh preview") -> str:
    """Wrap an article fragment in a phone-width standalone preview page."""
    if not isinstance(title, str) or not isinstance(fragment, str):
        raise ValueError("preview title and fragment must be strings")

    prefix = ('<!doctype html>\n<html lang="zh-CN">\n<head>\n'
              '<meta charset="utf-8">\n'
              '<meta name="viewport" content="width=device-width, initial-scale=1">\n<title>')
    middle = ('</title>\n</head>\n'
              '<body style="margin: 0; padding: 16px; background-color: #eeeeee;">\n'
              '<main style="max-width: 375px; margin: 0 auto; padding: 20px; '
              'box-sizing: border-box; background-color: #ffffff;">\n')
    suffix = "\n</main>\n</body>\n</html>\n"

    def utf8_size(value: str, budget: int) -> int:
        size = 0
        for char in value:
            code = ord(char)
            if 0xD800 <= code <= 0xDFFF:
                raise ValueError("preview content must contain valid UTF-8 text")
            size += 1 if code <= 0x7F else 2 if code <= 0x7FF else 3 if code <= 0xFFFF else 4
            if size > budget:
                raise ValueError("HTML output size limit exceeded")
        return size

    fixed_size = len(prefix) + len(middle) + len(suffix)
    remaining = MAX_OUTPUT_BYTES - fixed_size
    fragment_size = utf8_size(fragment, remaining)
    remaining -= fragment_size
    title_size = 0
    for char in title:
        code = ord(char)
        if 0xD800 <= code <= 0xDFFF:
            raise ValueError("preview content must contain valid UTF-8 text")
        if char == "&":
            title_size += 5
        elif char in "<>":
            title_size += 4
        elif char in {'"', "'"}:
            title_size += 6
        else:
            title_size += 1 if code <= 0x7F else 2 if code <= 0x7FF else 3 if code <= 0xFFFF else 4
        if title_size > remaining:
            raise ValueError("HTML output size limit exceeded")

    return prefix + escape(title) + middle + fragment + suffix


def convert(
    source: str,
    *,
    theme: Union[str, Mapping[str, str]] = "classic",
    theme_overrides: Optional[Mapping[str, str]] = None,
    footnotes: bool = False,
    preview: bool = False,
    title: str = "md2gzh preview",
) -> str:
    """Render Markdown with built-in or custom inline styles.

    A mapping theme extends classic. ``theme_overrides`` replaces individual
    keys of the selected theme. Raw HTML is preserved, except style elements
    and class/id attributes; this function is not an untrusted-HTML sanitizer.
    """
    if isinstance(theme, str):
        resolved = get_theme(theme)
    else:
        resolved = get_theme(overrides=validate_theme(theme))
    if theme_overrides is not None:
        resolved.update(validate_theme(theme_overrides))
    rendered = render_markdown(source)
    fragment = transform_html(rendered, resolved, footnotes=footnotes)
    return wrap_preview(fragment, title) if preview else fragment
