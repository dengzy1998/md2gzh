"""Round-6 Unicode, URL and API-boundary probes."""

import random

import pytest

from md2gzh import convert
from md2gzh.footnotes import is_external
from md2gzh.themes import validate_theme


@pytest.mark.parametrize("href", [" https://example.com ", "\thttps://example.com\t", "\nhttps://example.com\n", " //example.com "])
def test_footnote_urls_are_trimmed_for_copyable_endnotes(href):
    html = convert(f'<a href="{href}">link</a>', footnotes=True)
    assert "https://example.com" in html or "//example.com" in html
    assert "  https://" not in html
    assert "\thttps://" not in html


@pytest.mark.parametrize("href", ["https://example.com", "HTTPS://EXAMPLE.COM", "mailto:user@example.com", "//example.com", "custom+scheme:value", "data:text/plain,x"])
def test_external_scheme_detection_remains_case_and_punctuation_safe(href):
    assert is_external(href)


@pytest.mark.parametrize("href", ["", "#anchor", "relative/path", " ./local", "?query=1", "mailto"])
def test_local_links_remain_local(href):
    assert not is_external(href)


@pytest.mark.parametrize("mapping", [{"p": "\ud800"}, {"\udfff": "color: red;"}, {"body": "\ud800\udfff"}])
def test_theme_surrogates_raise_documented_value_error(mapping):
    with pytest.raises(ValueError, match="UTF-8"):
        validate_theme(mapping)
    with pytest.raises(ValueError, match="UTF-8"):
        convert("text", theme_overrides=mapping)


@pytest.mark.parametrize("seed", range(160))
def test_seeded_malformed_markdown_unicode_is_deterministic(seed):
    rng = random.Random(seed + 0x6800)
    alphabet = '<>/!=\"\'&;#x0123中𠀀😀\u0301\u200d\n\t\r\f\v\u2028\u2029[]()*_`!\\:-?% '
    source = "".join(rng.choice(alphabet) for _ in range(rng.randrange(0, 900)))
    def render():
        try:
            value = convert(source, footnotes=bool(seed & 1))
            value.encode("utf-8")
            return ("html", value)
        except (ValueError, UnicodeError, RecursionError) as exc:
            return ("error", str(exc))
    assert render() == render()


@pytest.mark.parametrize("text", ["\u2028", "\u2029", "\u0085", "\u00a0", "\u2007", "\u3000", "\ud800", "\udfff"])
def test_unicode_edge_text_is_preserved_or_rejected_before_output(text):
    if 0xD800 <= ord(text) <= 0xDFFF:
        with pytest.raises(UnicodeError):
            convert(text)
    else:
        html = convert("before" + text + "after")
        assert "before" in html and "after" in html


@pytest.mark.parametrize("size", [0, 1, 2, 8, 32, 128])
def test_empty_and_repeated_unicode_documents_have_stable_fragment_shape(size):
    html = convert("中😀" * size)
    assert html.startswith("<section ")
    assert html == convert("中😀" * size)
