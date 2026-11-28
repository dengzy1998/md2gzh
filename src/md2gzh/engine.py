"""Python-Markdown configuration with verbatim fenced-code whitespace."""

import re
from typing import List

from markdown import Markdown, util
from markdown.extensions.fenced_code import FencedBlockPreprocessor
from markdown.preprocessors import NormalizeWhitespace

from .safeio import MAX_INPUT_BYTES

MAX_INLINE_MARKERS = 4096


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
                if sum(char in "\\`*_[]!<" for char in block) > MAX_INLINE_MARKERS:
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
    source = source.lstrip("\ufeff")
    converter = Markdown(extensions=["fenced_code", "tables", "sane_lists"])
    converter.preprocessors.register(
        PreserveFencedWhitespace(converter), "normalize_whitespace", 30,
    )
    try:
        return converter.convert(source)
    except RecursionError as exc:
        raise ValueError("Markdown nesting exceeds limit") from exc
