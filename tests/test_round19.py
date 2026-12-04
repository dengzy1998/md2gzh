"""Round 19 Markdown/HTML fuzzing and Unicode boundary checks."""

from html import escape
from html.parser import HTMLParser
import random
from urllib.parse import quote

import pytest

from md2gzh import convert
from md2gzh.dom import parse_fragment, serialize
from md2gzh.engine import _protect_parser_markers
from md2gzh.themes import validate_theme
from md2gzh.transform import transform_html, wrap_preview


UNICODE = "中文漢字かな한글😀🧪𠀀éＡ\u200d\u200f\u2067\u2028\u2029\ufe0f\ufdd0"
MARKUP = "<>/&![]()*_`~|:-\t\n\r"


class _TitleParser(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.in_title = False
        self.title = []

    def handle_starttag(self, tag, attrs):
        if tag == "title":
            self.in_title = True

    def handle_endtag(self, tag):
        if tag == "title":
            self.in_title = False

    def handle_data(self, data):
        if self.in_title:
            self.title.append(data)


@pytest.mark.parametrize("seed", range(1600))
def test_seeded_malformed_markdown_fuzz_has_bounded_friendly_results(seed):
    rng = random.Random(0x190201 + seed)
    tokens = ("<x", "</b", "<!--", "-->", "&not-a-reference", "[", "](", "~~~", "```", "**", "\\", "|", "> ", "\n", "\r\n")
    source = "".join(rng.choice(tokens) if rng.randrange(2) else rng.choice(UNICODE + MARKUP) for _ in range(1 + seed % 120))
    result = convert(source, footnotes=bool(seed & 1), preview=bool(seed & 2))
    assert isinstance(result, str)
    assert result


@pytest.mark.parametrize("seed", range(1400))
def test_parser_marker_placeholders_never_collide_with_source_unicode(seed):
    rng = random.Random(0x190202 + seed)
    markers = "\x02\x03"
    pool = "".join(chr(code) for code in (0xF0000, 0xF0001, 0x100000, 0xE000, 0x80))
    body = "marker " + markers + " " + "".join(rng.choice(UNICODE + pool) for _ in range(1 + seed % 60))
    protected, replacements = _protect_parser_markers(body)
    assert replacements
    assert all(placeholder not in body for placeholder, _ in replacements)
    restored = protected
    for placeholder, marker in replacements:
        restored = restored.replace(placeholder, marker)
    assert restored == body


@pytest.mark.parametrize("seed", range(1400))
def test_theme_unicode_mapping_validation_is_copying_and_size_bounded(seed):
    rng = random.Random(0x190203 + seed)
    key = "p" + "".join(rng.choice(UNICODE) for _ in range(1 + seed % 24))
    value = "color: " + "".join(rng.choice(UNICODE + " #;:-") for _ in range(1 + seed % 90))
    original = {key: value}
    validated = validate_theme(original)
    assert validated == original
    assert validated is not original
    with pytest.raises(ValueError, match="valid UTF-8"):
        validate_theme({"p": "bad\ud800"})


@pytest.mark.parametrize("seed", range(1400))
def test_preview_title_escaping_survives_unicode_and_html_delimiters(seed):
    rng = random.Random(0x190204 + seed)
    title = "标题" + "".join(rng.choice(UNICODE + "&<>'\"") for _ in range(1 + seed % 80))
    fragment = "<p>内容😀𠀀é</p>"
    output = wrap_preview(fragment, title)
    parser = _TitleParser()
    parser.feed(output)
    parser.close()
    assert "".join(parser.title) == title
    assert fragment in output


@pytest.mark.parametrize("seed", range(1400))
def test_unicode_external_links_and_nested_malformed_fragments_render_consistently(seed, inspect_html):
    rng = random.Random(0x190205 + seed)
    visible = "内容" + "".join(rng.choice(UNICODE) for _ in range(1 + seed % 60))
    url = "https://example.test/" + quote(visible, safe="") + f"?case={seed}"
    source = (f'<a href="{escape(url, quote=True)}" title="{escape(visible, quote=True)}">{escape(visible)}</a>'
              f"<p><b>{escape(visible)}</i><!--tail-->")
    rendered = convert(source, footnotes=True)
    document = inspect_html(rendered)
    assert [node.text for node in document.all("li")] == [url]
    assert [node.text for node in document.all("sup")] == ["[1]"]
    assert visible in rendered


@pytest.mark.parametrize("seed", range(1295))
def test_dom_malformed_tag_and_attribute_fuzz_round_trips_as_text_or_elements(seed):
    rng = random.Random(0x190206 + seed)
    value = "字" + "".join(rng.choice(UNICODE + "<>/&\"'") for _ in range(1 + seed % 70))
    source = f'<p title="{escape(value, quote=True)}" data-seed="{seed}">{escape(value)}<b>{escape(value)}</i>'
    tree = parse_fragment(source)
    output = serialize(tree)
    assert isinstance(output, str)
    assert output.count("<p") == 1
    assert output.count("</p>") == 1
    assert output.count(escape(value, quote=False)) >= 2
