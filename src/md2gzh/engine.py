"""Python-Markdown configuration with verbatim fenced-code whitespace."""

import re
from typing import List

from markdown import Markdown, util
from markdown.extensions.fenced_code import FencedBlockPreprocessor
from markdown.preprocessors import NormalizeWhitespace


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
    converter = Markdown(extensions=["fenced_code", "tables", "sane_lists"])
    converter.preprocessors.register(
        PreserveFencedWhitespace(converter), "normalize_whitespace", 30,
    )
    return converter.convert(source)
