"""Round 21 deterministic malformed markup, DOM, theme, and preview tests."""
from html import escape, unescape
import random
import pytest

from md2gzh import convert
from md2gzh.dom import parse_fragment, serialize
from md2gzh.engine import _protect_parser_markers
from md2gzh.themes import validate_theme
from md2gzh.transform import wrap_preview


UNICODE = "中𠀀😀ééＡ\u200d\u2067\u2028\ufdd0&<>\"'"


@pytest.mark.parametrize("seed", range(4000))
def test_escaped_unicode_dom_round_trip_is_stable(seed):
    rng = random.Random(0x210201 + seed)
    text = "".join(rng.choice(UNICODE) for _ in range(1 + seed % 120))
    source = "<p title=\"safe\">" + escape(text) + "<br></p>"
    first = serialize(parse_fragment(source))
    second = serialize(parse_fragment(first))
    assert second == first
    assert first == '<p title="safe">' + escape(text, quote=False) + "<br></p>"


@pytest.mark.parametrize("seed", range(4000))
def test_malformed_markdown_tokens_stay_bounded_and_utf8(seed):
    rng = random.Random(0x210202 + seed)
    tokens = ("<![", "]]>", "<!--", "-->", "<p", "</b>", "&;", "&#xD800;",
              "[x](", "**", "~~", "`", "\\", "\x02", "\x03", "中", "𠀀",
              "\u2028", "\u200d", "\x00", "style", "script", ">")
    source = "".join(rng.choice(tokens) for _ in range(1 + seed % 100))
    try:
        output = convert(source, footnotes=bool(seed & 1), preview=bool(seed & 2))
    except ValueError:
        # Documented parser resource and invalid UTF-8 boundaries may reject.
        return
    encoded = output.encode("utf-8")
    assert encoded and len(encoded) < 32 * 1024 * 1024
    assert output.startswith("<!doctype html>" if seed & 2 else "<section ")


@pytest.mark.parametrize("seed", range(3000))
def test_theme_validation_returns_owned_mapping_for_random_unicode(seed):
    rng = random.Random(0x210203 + seed)
    text = "".join(rng.choice("中𠀀😀ééＡ #;:-0123456789")
                   for _ in range(1 + seed % 80))
    original = {"p": "color: #333;", "caption": text}
    result = validate_theme(original)
    assert result == original and result is not original
    result["p"] = "changed"
    assert original["p"] == "color: #333;"


@pytest.mark.parametrize("seed", range(1000))
def test_parser_marker_placeholders_avoid_caller_private_use_scalars(seed):
    rng = random.Random(0x210205 + seed)
    caller_markers = "".join(chr(0xF0000 + rng.randrange(0x1000))
                             for _ in range(1 + seed % 30))
    source = "\x02" + caller_markers + "\x03"
    protected, replacements = _protect_parser_markers(source)
    assert len(replacements) == 2
    assert all(placeholder not in source for placeholder, _ in replacements)
    for placeholder, marker in replacements:
        protected = protected.replace(placeholder, marker)
    assert protected == source


@pytest.mark.parametrize("seed", range(2356))
def test_preview_title_html_escaping_round_trips_random_unicode(seed):
    rng = random.Random(0x210204 + seed)
    title = "".join(rng.choice(UNICODE) for _ in range(1 + seed % 90))
    page = wrap_preview("<p>body</p>", title)
    encoded_title = page.split("<title>", 1)[1].split("</title>", 1)[0]
    assert unescape(encoded_title) == title
    assert page.startswith("<!doctype html>") and page.endswith("</html>\n")
