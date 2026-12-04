"""Python-Markdown configuration with verbatim fenced-code whitespace."""

import re
from itertools import chain
from typing import List

from markdown import Markdown, util
from markdown.extensions.fenced_code import FencedBlockPreprocessor
from markdown.preprocessors import NormalizeWhitespace

from .safeio import MAX_INPUT_BYTES

MAX_INLINE_MARKERS = 4096
MAX_BRACKET_MARKERS = 512
MAX_BRACKET_SCAN_WORK = 8_000_000
_PARSER_MARKERS = (util.STX, util.ETX)


def _protect_parser_markers(source: str):
    """Temporarily replace source marker code points with unused scalars.

    Python-Markdown uses STX and ETX internally. Passing those characters
    through its whitespace preprocessor as caller text would make them look
    like parser sentinels, so keep them distinct until conversion finishes.
    """
    if not any(marker in source for marker in _PARSER_MARKERS):
        return source, ()

    occupied = bytearray(0x110000)
    for char in source:
        occupied[ord(char)] = 1

    replacements = []
    candidates = chain(
        range(0xF0000, 0x100000),
        range(0x100000, 0x110000),
        range(0xE000, 0xF900),
        range(0x80, 0xD800),
    )
    for marker in _PARSER_MARKERS:
        placeholder = next((chr(codepoint) for codepoint in candidates
                            if not occupied[codepoint]), None)
        if placeholder is None:
            raise ValueError("Markdown contains no available placeholder character")
        occupied[ord(placeholder)] = 1
        replacements.append((placeholder, marker))
        source = source.replace(marker, placeholder)
    return source, tuple(replacements)


class PreserveFencedWhitespace(NormalizeWhitespace):
    """Normalize prose without expanding tabs or trimming blank code lines.

    Python-Markdown normally expands tabs before its fenced-code extension
    runs. Use that extension's own fence matcher to leave code bodies alone,
    while retaining the normal whitespace rules everywhere else.
    """

    def run(self, lines: List[str]) -> List[str]:
        source = "\n".join(lines).replace(util.STX, "").replace(util.ETX, "")
        source = source.replace("\r\n", "\n").replace("\r", "\n") + "\n\n"

        def normalize(text: str) -> str:
            # Inline substitutions repeatedly copy their containing block.
            # Bound formatting density outside fenced code, not code contents.
            for block in re.split(r"\n[ \t]*\n", text):
                bracket_count = sum(char in "[]" for char in block)
                marker_count = sum(char in "\\`*_[]!<" for char in block)
                if (bracket_count > MAX_BRACKET_MARKERS
                        or (bracket_count > 1
                            and bracket_count * len(block) > MAX_BRACKET_SCAN_WORK)
                        or marker_count > MAX_INLINE_MARKERS):
                    raise ValueError("Markdown inline complexity exceeds limit")
            return re.sub(r"(?<=\n) +\n", "\n", text.expandtabs(self.md.tab_length))

        pieces = []
        end = 0
        for match in FencedBlockPreprocessor.FENCED_BLOCK_RE.finditer(source):
            start, stop = match.span("code")
            pieces.extend([normalize(source[end:start]), source[start:stop]])
            end = stop
        pieces.append(normalize(source[end:]))
        return "".join(pieces).split("\n")


def render_markdown(source: str) -> str:
    """Render only the supported extensions, preserving fenced-code bodies."""
    if len(source) > MAX_INPUT_BYTES:
        raise ValueError("Markdown exceeds size limit")
    try:
        encoded_size = len(source.encode("utf-8"))
    except UnicodeEncodeError as exc:
        # Preserve the public UnicodeError/ValueError exception hierarchy.
        raise UnicodeEncodeError(exc.encoding, exc.object, exc.start, exc.end,
                                 "Markdown must contain valid UTF-8 text") from exc
    if encoded_size > MAX_INPUT_BYTES:
        raise ValueError("Markdown exceeds size limit")
    source, replacements = _protect_parser_markers(source)
    source = source.lstrip("\ufeff")
    converter = Markdown(extensions=["fenced_code", "tables", "sane_lists"])
    converter.preprocessors.register(
        PreserveFencedWhitespace(converter), "normalize_whitespace", 30,
    )
    try:
        rendered = converter.convert(source)
        for placeholder, marker in replacements:
            rendered = rendered.replace(placeholder, marker)
        return rendered
    except RecursionError as exc:
        raise ValueError("Markdown nesting exceeds limit") from exc
