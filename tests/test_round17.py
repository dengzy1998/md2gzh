"""Round 17: parser-marker, Unicode, malformed-input and dependency-boundary fuzzing."""
from html import escape
import random

import pytest

from md2gzh import convert
from md2gzh.dom import parse_fragment, serialize
from md2gzh.engine import render_markdown
from md2gzh.themes import get_theme, validate_theme
from md2gzh.transform import transform_html, wrap_preview


SCALARS = "中𠀀\U000323b0カ한😀e\u0301\u200d\u2067\u2069\u2028\u2029\ue000\ufffeＡ！abc"
PUNCT = "<>[]{}()\\`*_!#&;:/?\x00\x01\x02\x03\x7f"


@pytest.mark.parametrize("seed", range(700))
def test_python_markdown_parser_markers_remain_literal_in_every_context(seed):
    rng = random.Random(0x170201 + seed)
    value = "".join(rng.choice(SCALARS) for _ in range(1 + seed % 40))
    source = (f"before \x02{value}\x03 after\n\n"
              f"`\x02{value}\x03`\n\n"
              f"~~~text\n\x02{value}\x03\t\n~~~\n\n"
              f"[\x02{value}\x03](https://example.test/{seed})")
    output = render_markdown(source)
    assert "\x02" in output and "\x03" in output
    assert value in output
    assert output == render_markdown(source)


@pytest.mark.parametrize("seed", range(700))
def test_malformed_markdown_and_unicode_conversion_is_deterministic(seed):
    rng = random.Random(0x170202 + seed)
    tokens = ["<", ">", "</div>", "<!--", "-->", "&amp;", "&#xD800;", "**", "`", "[", "](",
              "<style>x{color:red}</style>", "<p class=gone id=gone>", "\n\n", "\x02", "\x03"]
    source = "".join(rng.choice(tokens + ["".join(rng.choice(SCALARS + PUNCT) for _ in range(6))])
                     for _ in range(5 + seed % 75))
    first = convert(source, theme=("classic", "minimal", "ink")[seed % 3], footnotes=bool(seed & 1))
    second = convert(source, theme=("classic", "minimal", "ink")[seed % 3], footnotes=bool(seed & 1))
    assert first == second
    assert first.startswith("<section") and first.endswith("</section>")
    assert len(first.encode("utf-8")) < 300000
    assert ' class="' not in first and ' id="' not in first


@pytest.mark.parametrize("seed", range(700))
def test_unicode_fenced_code_links_and_captions_round_trip(seed, inspect_html):
    rng = random.Random(0x170203 + seed)
    value = "".join(rng.choice(SCALARS) for _ in range(1 + seed % 60))
    url = f"https://例え.test/{seed}?q=字&x=1"
    source = (f'<p>{escape(value)}</p>\n\n~~~text\n{value}\t  \n~~~\n\n'
              f'<a href="{escape(url, quote=True)}">{escape(value)}</a>\n\n'
              f'<img src="x" alt="{escape(value, quote=True)}">')
    document = inspect_html(convert(source, theme=("classic", "minimal", "ink")[seed % 3], footnotes=True))
    assert document.all("p")[0].text == value
    assert [node.text for node in document.all("code")] == [value + "\t  \n"]
    assert [node.text for node in document.all("li")] == [url]
    assert [node.attrs["alt"] for node in document.all("img")] == [value]
    assert [node.text for node in document.all("span")] == [value]


@pytest.mark.parametrize("seed", range(700))
def test_external_link_numbering_is_preorder_stable_for_unicode_urls(seed, inspect_html):
    rng = random.Random(0x170204 + seed)
    urls = [f"https://例え.test/{seed}/{i}?v=字😀" for i in range(5)]
    chosen = [rng.choice(urls) for _ in range(14)]
    source = " ".join(f'<a href="{escape(url, quote=True)}">{i}字</a>'
                       for i, url in enumerate(chosen))
    numbers = {}
    for url in chosen:
        numbers.setdefault(url, len(numbers) + 1)
    document = inspect_html(transform_html(source, {}, footnotes=True))
    assert [node.text for node in document.all("li")] == list(numbers)
    assert [node.text for node in document.all("sup")] == [f"[{numbers[url]}]" for url in chosen]


@pytest.mark.parametrize("seed", range(700))
def test_theme_validation_rejects_surrogates_and_preserves_mapping_ownership(seed):
    rng = random.Random(0x170205 + seed)
    valid = {"p": "color:" + "".join(rng.choice(SCALARS[:8]) for _ in range(10))}
    original = dict(valid)
    resolved = validate_theme(valid)
    resolved["p"] = "changed"
    assert valid == original
    with pytest.raises(ValueError):
        validate_theme({"p": "\ud800"})
    with pytest.raises(ValueError):
        validate_theme({"\udfff": "color:red"})
    assert get_theme("classic", valid)["p"] == valid["p"]


@pytest.mark.parametrize("seed", range(700))
def test_preview_unicode_escaping_and_budget_boundaries_are_exact(seed, monkeypatch):
    import md2gzh.transform as module
    rng = random.Random(0x170206 + seed)
    title = "".join(rng.choice(SCALARS + '&<>"\'') for _ in range(1 + seed % 45))
    fragment = "<section>" + "字😀e\u0301" * (seed % 35) + "</section>"
    expected = wrap_preview(fragment, title)
    size = len(expected.encode("utf-8"))
    monkeypatch.setattr(module, "MAX_OUTPUT_BYTES", size)
    assert wrap_preview(fragment, title) == expected
    monkeypatch.setattr(module, "MAX_OUTPUT_BYTES", size - 1)
    with pytest.raises(ValueError, match="size limit"):
        wrap_preview(fragment, title)


@pytest.mark.parametrize("seed", range(700))
def test_malformed_html_tree_serialization_is_repeatable_and_escaped(seed):
    rng = random.Random(0x170207 + seed)
    tokens = ["<", ">", "</p>", "<p class=x id=y>", "<!--x-->", "&amp;", "&#0;", "<br>", "<img src=x>"]
    html = "".join(rng.choice(tokens + ["".join(rng.choice(SCALARS) for _ in range(5))])
                   for _ in range(5 + seed % 60))
    first = serialize(parse_fragment(html))
    second = serialize(parse_fragment(html))
    assert first == second
    assert " class=" not in first and " id=" not in first
    assert len(first.encode("utf-8")) < 400000


@pytest.mark.parametrize("seed", range(700))
def test_raw_author_html_styles_are_composed_without_mutating_theme(seed, inspect_html):
    rng = random.Random(0x170208 + seed)
    value = "".join(rng.choice(SCALARS) for _ in range(20))
    theme = {"body": f"--seed:{seed};", "span": "color:red;", "code": "font-weight:bold;"}
    before = dict(theme)
    html = f'<span class="drop" id="drop" style="color:blue">{escape(value)}</span><code>{escape(value)}</code>'
    document = inspect_html(transform_html(html, theme))
    assert document.all("span")[0].text == value
    assert document.all("span")[0].attrs["style"] == "color:red; color:blue;"
    assert document.all("code")[0].attrs["style"] == "font-weight:bold;"
    assert theme == before


@pytest.mark.parametrize("seed", range(1100))
def test_marker_placeholders_do_not_collide_with_literal_or_entity_private_use(seed, inspect_html):
    rng = random.Random(0x173101 + seed)
    private = "".join(chr(0xF0000 + i) for i in range(seed % 29 + 1))
    tail = chr(rng.randrange(0x100000, 0x10FFFE))
    literal = "\x02" + private + tail + "\x03"
    source = literal + " &#983040; &#xF0001;"
    document = inspect_html(convert(source))
    assert document.all("p")[0].text == literal + " " + chr(0xF0000) + " " + chr(0xF0001)
    assert render_markdown(source) == render_markdown(source)


@pytest.mark.parametrize("seed", range(1100))
def test_unicode_markdown_input_budget_uses_bytes_at_exact_boundary(seed, monkeypatch):
    import md2gzh.engine as module
    rng = random.Random(0x173102 + seed)
    source = "\x02" + "".join(rng.choice(SCALARS) for _ in range(1 + seed % 70)) + "\x03"
    expected = render_markdown(source)
    size = len(source.encode("utf-8"))
    monkeypatch.setattr(module, "MAX_INPUT_BYTES", size)
    assert render_markdown(source) == expected
    monkeypatch.setattr(module, "MAX_INPUT_BYTES", size - 1)
    with pytest.raises(ValueError, match="size limit"):
        render_markdown(source)


@pytest.mark.parametrize("seed", range(1100))
def test_forged_dependency_sentinels_stay_literal_in_code_and_prose(seed, inspect_html):
    marker = ("wzxhzdk:", "klzzwxh:", "hzzhzkh:")[seed % 3] + str(seed)
    value = "\x02" + marker + "\x03"
    source = value + "\n\n~~~text\n" + value + "\t \n~~~"
    document = inspect_html(convert(source))
    assert document.all("p")[0].text == value
    assert document.all("code")[0].text == value + "\t \n"
