"""External-link numbering, deduplication, local links, and linked images."""

import pytest

from md2gzh import convert
from md2gzh.footnotes import is_external


def test_external_links_get_ordered_superscripts_and_endnotes(inspect_html):
    doc = inspect_html(convert("[甲](https://one.example) 与 [乙](https://two.example)", footnotes=True))
    assert [node.text for node in doc.all("sup")] == ["[1]", "[2]"]
    assert doc.all("p")[0].text == "甲[1] 与 乙[2]"
    assert not doc.all("a")
    assert doc.all("h2")[-1].text == "链接 / Links"
    assert [node.text for node in doc.all("li")] == ["https://one.example", "https://two.example"]
    outer = doc.all("section")[0]
    assert outer.children[-1].tag == "section"


def test_duplicate_url_reuses_number(inspect_html):
    source = "[A](https://a.example) [B](https://b.example) [Again](https://a.example)"
    doc = inspect_html(convert(source, footnotes=True))
    assert [node.text for node in doc.all("sup")] == ["[1]", "[2]", "[1]"]
    assert len(doc.all("li")) == 2


@pytest.mark.parametrize("url", ["#anchor", "relative.md", "/local/path", "../other.html", "", "?query=value"])
def test_internal_links_are_untouched(url, inspect_html):
    doc = inspect_html(convert(f'<a href="{url}">local</a>', footnotes=True))
    assert doc.all("a")[0].attrs["href"] == url
    assert not doc.all("sup")
    assert not doc.all("h2")


@pytest.mark.parametrize("url", ["http://example.com", "https://example.com", "//example.com/path", "mailto:editor@example.com", "ftp://example.com/a"])
def test_external_url_forms_are_footnoted(url, inspect_html):
    doc = inspect_html(convert(f"[link]({url})", footnotes=True))
    assert doc.all("sup")[0].text == "[1]"
    assert doc.all("li")[0].text == url


def test_image_links_are_not_footnoted_or_counted(inspect_html):
    source = "[![photo](pic.png)](https://image.example)\n\n[Text](https://text.example)"
    doc = inspect_html(convert(source, footnotes=True))
    assert len(doc.all("a")) == 1
    assert doc.all("a")[0].attrs["href"] == "https://image.example"
    assert [node.text for node in doc.all("sup")] == ["[1]"]
    assert doc.all("li")[0].text == "https://text.example"
    assert doc.all("img")[0].attrs["src"] == "pic.png"


def test_standalone_images_are_not_footnotes(inspect_html):
    doc = inspect_html(convert("![alt](https://example.com/img.png)", footnotes=True))
    assert not doc.all("sup")
    assert not doc.all("ol")


def test_footnotes_off_keeps_styled_external_links(inspect_html):
    doc = inspect_html(convert("[Text](https://example.com)"))
    link = doc.all("a")[0]
    assert link.text == "Text"
    assert link.attrs["href"] == "https://example.com"
    assert "color:" in link.attrs["style"]
    assert not doc.all("sup")


def test_link_markup_is_preserved_when_unwrapped(inspect_html):
    doc = inspect_html(convert("[**Bold** and *italic*](https://example.com)", footnotes=True))
    assert doc.all("strong")[0].text == "Bold"
    assert doc.all("em")[0].text == "italic"
    assert doc.all("p")[0].text == "Bold and italic[1]"


def test_endnote_urls_are_escaped_and_not_parsed_as_html(inspect_html):
    source = '<a href="https://example.com/?a=1&amp;b=&lt;script&gt;">safe</a>'
    html = convert(source, footnotes=True)
    doc = inspect_html(html)
    assert doc.all("li")[0].text == "https://example.com/?a=1&b=<script>"
    assert not doc.all("script")
    assert "&lt;script&gt;" in html


def test_references_and_endnote_list_receive_inline_styles(inspect_html):
    doc = inspect_html(convert("[link](https://example.com)", footnotes=True))
    for tag in ("sup", "h2", "ol", "li"):
        assert doc.all(tag)[0].attrs["style"]


def test_numbering_is_reset_between_conversions(inspect_html):
    convert("[first](https://first.example)", footnotes=True)
    doc = inspect_html(convert("[next](https://next.example)", footnotes=True))
    assert doc.all("sup")[0].text == "[1]"


def test_no_links_means_no_endnote_heading():
    assert "链接 / Links" not in convert("Only prose.", footnotes=True)


def test_url_detection_tolerates_whitespace_and_scheme_case():
    assert is_external(" HTTPS://example.com ")
    assert not is_external(" #anchor ")
