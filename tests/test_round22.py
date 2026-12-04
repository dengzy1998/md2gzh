"""Round 22 seeded malformed markup, Unicode, and serialization cases."""
from html import escape
from html.parser import HTMLParser
import random

import pytest

from md2gzh import convert
from md2gzh.dom import parse_fragment, serialize
from md2gzh.engine import _protect_parser_markers


UNICODE = "中𠀀😀éＡ\u200d\u2067\u2028\ufdd0&<>\"'"


class VisibleText(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.parts = []

    def handle_data(self, data):
        self.parts.append(data)


@pytest.mark.parametrize("seed", range(5000))
def test_random_unicode_dom_text_and_attributes_serialize_stably(seed):
    rng = random.Random(0x220201 + seed)
    value = "".join(rng.choice(UNICODE) for _ in range(1 + seed % 120))
    source = '<p title="' + escape(value, quote=True) + '">' + escape(value) + "</p>"
    first = serialize(parse_fragment(source))
    second = serialize(parse_fragment(first))
    assert first == second
    assert first == '<p title="' + escape(value, quote=True) + '">' + escape(value, quote=False) + "</p>"


@pytest.mark.parametrize("seed", range(4500))
def test_malformed_html_markdown_and_control_markers_keep_public_boundary(seed):
    rng = random.Random(0x220202 + seed)
    tokens = ("<![", "]]>", "<!--", "-->", "<p", "</q>", "&;", "&#xD800;", "**", "[x](",
              "`", "\\", "\x00", "\x02", "\x03", "中", "𠀀", "\u2028", "\u2067", "style", ">")
    source = "".join(rng.choice(tokens) for _ in range(1 + seed % 120))
    try:
        result = convert(source, preview=bool(seed & 1), footnotes=bool(seed & 2))
    except ValueError:
        return
    assert result and len(result.encode("utf-8")) < 32 * 1024 * 1024


@pytest.mark.parametrize("seed", range(4000))
def test_caller_private_use_and_supplementary_chars_do_not_collide_with_markers(seed):
    rng = random.Random(0x220203 + seed)
    caller = "".join(chr(rng.choice((rng.randrange(0xE000, 0xF900),
                                    rng.randrange(0xF0000, 0x100000),
                                    rng.randrange(0x100000, 0x110000))))
                     for _ in range(1 + seed % 50))
    source = "\x02" + caller + "\x03"
    protected, pairs = _protect_parser_markers(source)
    assert len(pairs) == 2 and len({placeholder for placeholder, _ in pairs}) == 2
    for placeholder, marker in pairs:
        assert placeholder not in source
        protected = protected.replace(placeholder, marker)
    assert protected == source


@pytest.mark.parametrize("seed", range(5162))
def test_random_markdown_conversion_is_deterministic_and_utf8(seed):
    rng = random.Random(0x220204 + seed)
    atoms = ("中", "𠀀", "😀", "é", "**bold**", "[x](https://example.test/字)",
             "<b>raw</b>", "`code`", "\x02", "\x03", "&amp;", "\u2028", "\u2067")
    source = " ".join(rng.choice(atoms) for _ in range(1 + seed % 45))
    first = convert(source, preview=bool(seed & 1))
    second = convert(source, preview=bool(seed & 1))
    assert first == second
    first.encode("utf-8", "strict")


def test_unmatched_link_bracket_complexity_is_rejected_before_markdown_parser():
    with pytest.raises(ValueError, match="inline complexity"):
        convert("[" * 513 + "x")


def test_large_bracket_bearing_paragraph_is_rejected_before_repeated_scans():
    source = "[" * 100 + "x" * 100_000
    with pytest.raises(ValueError, match="inline complexity"):
        convert(source)
