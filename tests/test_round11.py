"""Round 11: fresh URL, Unicode, DOM and UTF-8 boundary probes."""

import random

import md2gzh.dom as dom
import md2gzh.engine as engine
from inspect import signature
from html import escape

import pytest

from md2gzh.dom import parse_fragment, serialize
from md2gzh.engine import render_markdown
from md2gzh.footnotes import is_external
from md2gzh.themes import validate_theme
from md2gzh.transform import convert, transform_html, wrap_preview


@pytest.mark.parametrize("seed", range(220))
def test_round11_external_url_classifier_handles_scheme_edges(seed):
    schemes = ["http", "https", "mailto", "ftp", "custom+v1", "web+demo", "urn"]
    scheme = schemes[seed % len(schemes)]
    assert is_external(f"  {scheme}:{seed}  ")
    assert is_external(f"//example.test/{seed}")
    assert not is_external(f"#section-{seed}")
    assert not is_external(f"docs/page-{seed}.html")


@pytest.mark.parametrize("seed", range(180))
def test_round11_theme_validation_copies_unicode_mappings(seed):
    value = f"font-family: '测试😀{seed}'; line-height: 1.8;"
    source = {"p": value, "caption": "color: #888;"}
    result = validate_theme(source)
    assert result == source and result is not source
    source["p"] = "changed"
    assert result["p"] == value


@pytest.mark.parametrize("seed", range(180))
def test_round11_preview_titles_are_escaped_and_unicode_safe(seed):
    title = f"预览 <{seed}> & \"😀\""
    fragment = f"<section>正文 {seed} · 中</section>"
    output = wrap_preview(fragment, title)
    assert output.startswith("<!doctype html>\n<html")
    assert f"<title>{escape(title)}</title>" in output
    assert fragment in output


@pytest.mark.parametrize("seed", range(140))
def test_round11_fragment_parser_roundtrips_safe_attributes(seed):
    html = f'<p data-seed="{seed}" title="中😀">文本 {seed}</p><!-- note {seed} -->'
    root = parse_fragment(html)
    output = serialize(root)
    assert f'data-seed="{seed}"' in output
    assert 'title="中😀"' in output
    assert f"文本 {seed}" in output and f"note {seed}" in output
    assert "class=" not in output and " id=" not in output


@pytest.mark.parametrize("seed", range(60))
def test_round11_markdown_unicode_and_fenced_code_remain_renderable(seed):
    source = f"# 标题 {seed}\n\n正文 **中😀** {seed}.\n\n```python\n\tprint('中😀')  # {seed}\n```\n"
    rendered = render_markdown(source)
    assert "<h1>" in rendered and "<strong>中😀</strong>" in rendered
    assert "\tprint('中😀')" in rendered
    output = convert(source, preview=(seed % 2 == 0), title=f"文章 {seed}")
    assert "中😀" in output


@pytest.mark.parametrize("name", ["convert", "transform_html", "wrap_preview", "parse_fragment", "serialize",
                                   "is_external"])
def test_round11_public_signature_inventory_is_stable(name):
    namespace = {**globals()}
    assert signature(namespace[name]).parameters


def test_round11_convert_rejects_unpaired_surrogates_as_value_error():
    with pytest.raises(ValueError, match="valid UTF-8"):
        convert("bad\ud800")


def test_round11_transform_html_rejects_unpaired_surrogates_as_value_error():
    with pytest.raises(ValueError, match="valid UTF-8"):
        transform_html("<p>bad\ud800</p>", validate_theme({"p": ""}))



@pytest.mark.parametrize("seed", range(48))
@pytest.mark.parametrize("kind", ["markdown", "html"])
def test_round11_oversize_input_is_rejected_before_utf8_allocation(seed, kind, monkeypatch):
    limit = 8 + seed
    module = engine if kind == "markdown" else dom
    operation = render_markdown if kind == "markdown" else parse_fragment
    monkeypatch.setattr(module, "MAX_INPUT_BYTES", limit)
    effective_limit = limit if kind == "markdown" else limit * 4
    class EncodingTrap(str):
        def encode(self, *args, **kwargs):
            raise AssertionError("oversized input was encoded before the character-count guard")
    with pytest.raises(ValueError, match="exceeds size limit"):
        operation(EncodingTrap("x" * (effective_limit + 1)))


@pytest.mark.parametrize("seed", range(48))
@pytest.mark.parametrize("kind", ["markdown", "html"])
def test_round11_utf8_byte_budget_remains_independent_of_character_count(seed, kind, monkeypatch):
    limit = 8 + seed
    module = engine if kind == "markdown" else dom
    operation = render_markdown if kind == "markdown" else parse_fragment
    monkeypatch.setattr(module, "MAX_INPUT_BYTES", limit)
    effective_limit = limit if kind == "markdown" else limit * 4
    source = "😀" * (effective_limit // 4 + 1)
    assert len(source) <= effective_limit < len(source.encode("utf-8"))
    with pytest.raises(ValueError, match="exceeds size limit"):
        operation(source)


@pytest.mark.parametrize("seed", range(120))
def test_round11_seeded_html_recovery_has_stable_canonical_output(seed, inspect_html):
    rng = random.Random(0xD110 + seed)
    tokens = ["中😀e\u0301", "&amp;", "&#x20000;", "<p class='drop' id='gone'>", "</p>",
              "<div title='中&amp;😀'>", "</div>", "<br>", "<strong>", "</strong>",
              "<!-- retained -->", "<style>drop me</style>", "&unknown;", "<img alt='图片'>"]
    source = "".join(rng.choice(tokens) for _ in range(rng.randrange(1, 50)))
    output = serialize(parse_fragment(source))
    assert serialize(parse_fragment(output)) == output
    root = inspect_html(output)
    for tag in ("p", "div", "br", "strong", "img"):
        for node in root.all(tag):
            assert "class" not in node.attrs and "id" not in node.attrs
    assert not root.all("style")


@pytest.mark.parametrize("seed", range(48))
def test_round11_url_footnotes_preserve_unicode_and_deduplicate_exactly(seed, inspect_html):
    url = f"https://example.test/字😀/{seed}?x=1&y=2#e\u0301"
    local = f"#段落-{seed}"
    raw = f'<p><a href="{escape(url, quote=True)}">甲</a> / <a href="{escape(url, quote=True)}">乙</a> <a href="{local}">本地</a></p>'
    output = transform_html(raw, {}, footnotes=True)
    root = inspect_html(output)
    assert [node.text for node in root.all("sup")] == ["[1]", "[1]"]
    assert [node.text for node in root.all("li")] == [url]
    assert [node.attrs.get("href") for node in root.all("a")] == [local]


@pytest.mark.parametrize("seed", range(20))
@pytest.mark.parametrize("field", ["key", "value"])
def test_round11_oversize_theme_avoids_encoding_copy(seed, field):
    class EncodingTrap(str):
        def encode(self, *args, **kwargs):
            raise AssertionError("oversize theme was encoded before budget rejection")
    large = EncodingTrap("x" * (256 * 1024 + seed + 1))
    theme = {large: "x"} if field == "key" else {"p": large}
    with pytest.raises(ValueError, match="theme exceeds size limit"):
        validate_theme(theme)


@pytest.mark.parametrize("seed", range(20))
def test_round11_theme_aggregate_budget_stops_before_encoding_next_value(seed):
    class EncodingTrap(str):
        def encode(self, *args, **kwargs):
            raise AssertionError("exhausted theme budget still encoded a value")
    first = "x" * (256 * 1024 - 4 - seed)
    second = EncodingTrap("x" * (4 + seed))
    assert 1 + len(first) <= 256 * 1024 < 1 + len(first) + 1 + len(second)
    with pytest.raises(ValueError, match="theme exceeds size limit"):
        validate_theme({"p": first, "a": second})


@pytest.mark.parametrize("codepoint", [0xD800, 0xD801, 0xDBFE, 0xDBFF, 0xDC00, 0xDC01, 0xDFFE, 0xDFFF])
@pytest.mark.parametrize("entry", ["convert", "render_markdown", "parse_fragment", "transform_html"])
def test_round11_surrogate_errors_preserve_unicode_exception_metadata(codepoint, entry):
    source = "AB" + chr(codepoint) + "中"
    operation = globals()[entry]
    with pytest.raises(UnicodeEncodeError, match="valid UTF-8") as caught:
        if entry == "transform_html":
            operation(source, {})
        else:
            operation(source)
    assert isinstance(caught.value, ValueError)
    assert caught.value.encoding == "utf-8" and caught.value.object == source
    assert caught.value.start == 2 and caught.value.end == 3
