"""Element styling, theme-specific properties, and inline-only guarantees."""

import pytest

from md2gzh import convert


ELEMENTS = [
    ("# Title", "h1", ("font-size: 26px", "font-weight: bold")),
    ("## Title", "h2", ("font-size: 22px", "font-weight: bold")),
    ("### Title", "h3", ("font-size: 19px", "font-weight: bold")),
    ("#### Title", "h4", ("font-size: 17px", "font-weight: bold")),
    ("##### Title", "h5", ("font-size: 16px", "font-weight: bold")),
    ("###### Title", "h6", ("font-size: 15px", "font-weight: bold")),
    ("Paragraph", "p", ("margin:", "line-height:")),
    ("[Link](https://example.com)", "a", ("color:", "text-decoration: underline")),
    ("**Bold**", "strong", ("font-weight: bold", "color:")),
    ("*Italic*", "em", ("font-style: italic",)),
    ("> Quote", "blockquote", ("border-left:", "padding:")),
    ("- Item", "ul", ("list-style-type: disc", "padding-left:")),
    ("1. Item", "ol", ("list-style-type: decimal", "padding-left:")),
    ("- Item", "li", ("margin:", "line-height:")),
    ("---", "hr", ("border-top:", "margin:")),
    ("![](pic.png)", "img", ("max-width: 100%", "height: auto")),
    ("| A | B |\n|---|---|\n| a | b |", "table", ("border-collapse: collapse", "width: 100%")),
    ("| A |\n|---|\n| a |", "th", ("border: 1px solid", "padding: 8px 12px")),
    ("| A |\n|---|\n| a |", "td", ("border: 1px solid", "padding: 8px 12px")),
    ("`code`", "code", ("font-family:", "background-color:")),
    ("```python\nx = 1\n```", "pre", ("white-space: pre", "overflow-x: auto")),
]


@pytest.mark.parametrize("theme", ["classic", "minimal", "ink"])
@pytest.mark.parametrize("source,tag,properties", ELEMENTS, ids=[case[1] for case in ELEMENTS])
def test_each_element_is_inline_styled(source, tag, properties, theme, inspect_html):
    node = inspect_html(convert(source, theme=theme)).all(tag)[0]
    assert node.attrs["style"]
    for expected in properties:
        assert expected in node.attrs["style"]


@pytest.mark.parametrize("theme", ["classic", "minimal", "ink"])
@pytest.mark.parametrize("footnotes", [False, True])
def test_rich_fragment_has_no_style_elements_classes_or_ids(theme, footnotes, rich_source, inspect_html):
    html = convert(rich_source, theme=theme, footnotes=footnotes)
    assert "<style" not in html.lower()
    # The literal code sample contains class= as escaped text; it is no attribute.
    document = inspect_html(html)
    def check(node):
        assert node.tag != "style"
        assert "class" not in node.attrs
        assert "id" not in node.attrs
        for child in node.children:
            check(child)
    check(document)


def test_rich_document_literal_guarantees(inspect_html):
    html = convert('# Hello\n\nText **bold**.\n\n```python\nprint("hi")\n```\n\n<div class="x" id="y">raw</div>')
    assert "<style" not in html
    assert " class=" not in html
    assert " id=" not in html
    assert inspect_html(html).all("div")[0].text == "raw"


def test_raw_html_style_block_and_attributes_are_removed(inspect_html):
    source = '<style>.secret { color: red; }</style>\n\n<section class="outer" id="outer"><p CLASS="x" ID="y">kept</p></section>'
    html = convert(source)
    assert "<style" not in html.lower()
    assert ".secret" not in html
    assert " class=" not in html
    assert " id=" not in html
    assert inspect_html(html).all("p")[0].text == "kept"


def test_existing_inline_style_has_final_precedence(inspect_html):
    html = convert('<p style="color: purple; line-height: 3;" title="保留">原始 HTML</p>')
    node = inspect_html(html).all("p")[0]
    assert "margin:" in node.attrs["style"]
    assert node.attrs["style"].endswith("color: purple; line-height: 3;")
    assert node.attrs["title"] == "保留"


def test_table_alignment_survives_theme_defaults(inspect_html):
    table = '| Left | Right |\n| :--- | ---: |\n| a | b |'
    cells = inspect_html(convert(table)).all("td")
    assert cells[1].attrs["style"].endswith("text-align: right;")


def test_soft_line_break_does_not_enable_nl2br(inspect_html):
    doc = inspect_html(convert("first line\nsecond line\n\nthird paragraph"))
    assert len(doc.all("p")) == 2
    assert not doc.all("br")
    assert doc.all("p")[0].text == "first line\nsecond line"


def test_markdown_explicit_line_break_is_preserved(inspect_html):
    assert len(inspect_html(convert("first  \nsecond")).all("br")) == 1


def test_attr_list_extension_is_disabled(inspect_html):
    doc = inspect_html(convert("# Heading {#custom .special}"))
    assert "{#custom .special}" in doc.all("h1")[0].text
    assert "id" not in doc.all("h1")[0].attrs


def test_sane_lists_keep_list_types_separate(inspect_html):
    doc = inspect_html(convert("- bullet\n\n1. numbered"))
    assert len(doc.all("ul")) == 1
    assert len(doc.all("ol")) == 1
