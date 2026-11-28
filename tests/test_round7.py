"""Round-7 seeded Markdown, theme-copy and HTML boundary probes."""

import random

import pytest

from md2gzh import convert
from md2gzh.themes import get_theme, validate_theme


MARKDOWN_ALPHABET = "abcXYZ0123 中日かな한😀𠀀\u0301\u200d\u2028\u2029\t<>&[]()*_`!\\:-?%"


@pytest.mark.parametrize("seed", range(110))
def test_seeded_markdown_documents_render_deterministically(seed):
    rng = random.Random(seed + 0x7500)
    pieces = ["".join(rng.choice(MARKDOWN_ALPHABET) for _ in range(rng.randrange(1, 100)))
              for _ in range(1 + seed % 8)]
    source = f"# 標題 {seed}\n\n" + "\n\n".join(pieces)
    if seed % 3 == 0:
        source += f"\n\n```txt\n  中  {seed}\n```\n"
    first = convert(source, footnotes=bool(seed % 2))
    second = convert(source, footnotes=bool(seed % 2))
    assert first == second
    assert first.startswith("<section ") and first.endswith("</section>")
    first.encode("utf-8")


@pytest.mark.parametrize("seed", range(60))
def test_theme_mappings_are_copied_and_keep_unicode_css(seed):
    theme = {"body": f"font-family: '中文 {seed}'; color: #{seed:06x};", "p": "line-height: 2;"}
    original = dict(theme)
    checked = validate_theme(theme)
    checked["body"] = "color: red;"
    html = convert("正文", theme=theme)
    assert theme == original
    assert "中文" in html and f"#{seed:06x}" in html
    theme_copy = get_theme("classic", theme)
    theme_copy.clear()
    assert "body" in get_theme("classic")


@pytest.mark.parametrize("seed", range(40))
def test_seeded_external_link_whitespace_and_deduplication(seed):
    padding = " " * (seed % 3 + 1)
    url = f"https://example.test/{seed}?q=中"
    source = f'<a href="{padding}{url}{padding}">one</a> and <a href="{url}">two</a>'
    result = convert(source, footnotes=True)
    assert result.count(url) == 1
    assert "[1]" in result and "  https://" not in result


@pytest.mark.parametrize("seed", range(80))
def test_seeded_raw_html_cleanup_is_stable(seed):
    rng = random.Random(seed + 0x7600)
    text = "".join(rng.choice("中A😀 <>&") for _ in range(1 + seed % 30))
    source = f'<article class="remove" id="{seed}"><p data-seed="{seed}">{text}</p><style>.x{{color:red}}</style></article>'
    result = convert(source)
    assert result == convert(source)
    assert "class=" not in result and " id=" not in result and "<style" not in result
    assert f'data-seed="{seed}"' in result


@pytest.mark.parametrize("mapping", [None, [], {"p": 1}, {1: "color: red;"}, {"p": "\ud800"}])
def test_round7_invalid_theme_mappings_have_stable_value_errors(mapping):
    with pytest.raises(ValueError):
        validate_theme(mapping)

