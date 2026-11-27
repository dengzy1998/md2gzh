"""Images, code preservation, raw HTML, Unicode, and preview behavior."""

from pathlib import Path

import pytest

from md2gzh import convert
from md2gzh.transform import wrap_preview


def test_image_keeps_src_alt_title_and_caption(inspect_html):
    doc = inspect_html(convert('![山水 & 光影](https://example.com/a.png "图片标题")'))
    img = doc.all("img")[0]
    assert img.attrs["src"] == "https://example.com/a.png"
    assert img.attrs["alt"] == "山水 & 光影"
    assert img.attrs["title"] == "图片标题"
    caption = doc.all("span")[0]
    assert caption.text == "山水 & 光影"
    assert "display: block" in caption.attrs["style"]
    assert "font-size: 12px" in caption.attrs["style"]


def test_empty_alt_has_no_caption(inspect_html):
    doc = inspect_html(convert("![](pic.png)"))
    assert len(doc.all("img")) == 1
    assert not doc.all("span")


def test_raw_image_without_alt_has_no_caption(inspect_html):
    assert not inspect_html(convert('<img src="pic.png">')).all("span")


def test_multiple_images_have_one_caption_each(inspect_html):
    doc = inspect_html(convert("![一](one.png)\n\n![二](two.png)\n\n![](three.png)"))
    assert [node.text for node in doc.all("span")] == ["一", "二"]


def test_caption_text_is_escaped_instead_of_becoming_html(inspect_html):
    doc = inspect_html(convert('<img src="pic.png" alt="&lt;script&gt; &amp; 字">'))
    assert not doc.all("script")
    assert doc.all("span")[0].text == "<script> & 字"


def test_fenced_language_code_escaped_and_whitespace_preserved(inspect_html):
    content = '<div class="foo">& hello</div>\n  indent\n\ttab\n\n'
    html = convert("```html\n" + content + "```\n")
    doc = inspect_html(html)
    pre = doc.all("pre")[0]
    assert pre.text == content
    assert not doc.all("div")
    assert "&lt;div" in html
    assert "class" not in doc.all("code")[0].attrs
    assert "white-space: pre" in pre.attrs["style"]


def test_inline_and_block_code_styles_are_distinct(inspect_html):
    doc = inspect_html(convert("`inline`\n\n```\nblock\n```"))
    inline, block = doc.all("code")
    assert "padding: 0.15em 0.35em" in inline.attrs["style"]
    assert "padding: 0;" in block.attrs["style"]
    assert "background-color: transparent" in block.attrs["style"]
    assert inline.attrs["style"] != block.attrs["style"]


def test_indented_code_preserved(inspect_html):
    pre = inspect_html(convert("    first\n      second\n")).all("pre")[0]
    assert pre.text == "first\n  second\n"
    assert "white-space: pre" in pre.attrs["style"]


def test_literal_style_markup_inside_code_is_not_dropped(inspect_html):
    doc = inspect_html(convert('```html\n<style>.x { color: red }</style>\n```'))
    assert doc.all("code")[0].text == "<style>.x { color: red }</style>\n"
    assert not doc.all("style")


@pytest.mark.parametrize("fence", ["```", "~~~~"])
@pytest.mark.parametrize("content", ["\tfirst\n  \n\t\tsecond\n", "first  \n\nlast\t \n", "<p> & 中文\n"])
def test_fenced_whitespace_preserved_for_supported_fence_types(fence, content, inspect_html):
    doc = inspect_html(convert(fence + "text\n" + content + fence))
    assert doc.all("pre")[0].text == content


def test_multiple_fences_preserve_whitespace_and_prose(inspect_html):
    source = "Before\n\n```\n\tone\n```\n\nBetween\n\n~~~\n  \n\ttwo\n~~~\n\nAfter"
    doc = inspect_html(convert(source))
    assert [node.text for node in doc.all("pre")] == ["\tone\n", "  \n\ttwo\n"]
    assert [node.text for node in doc.all("p")] == ["Before", "Between", "After"]


def test_entities_are_not_double_escaped(inspect_html):
    html = convert("Fish &amp; chips &lt;3 &#20013; &#x6587; ©")
    assert "&amp;amp;" not in html
    assert inspect_html(html).all("p")[0].text == "Fish & chips <3 中 文 ©"


def test_raw_html_attrs_boolean_attrs_and_comments_preserved(inspect_html):
    html = convert('<!-- 作者注释 -->\n\n<details open><summary title="a &amp; b">展开</summary>内容</details>')
    doc = inspect_html(html)
    assert "<!-- 作者注释 -->" in html
    assert "open" in doc.all("details")[0].attrs
    assert doc.all("summary")[0].attrs["title"] == "a & b"


def test_raw_script_text_is_preserved_not_silently_rewritten():
    source = '<script>if (a < b && b > 0) { console.log("author HTML"); }</script>'
    assert source in convert(source)


def test_cjk_paragraph_text_is_byte_identical(inspect_html):
    text = "春天来了，花开了。你好，世界！“写完粘贴”，不再排版一小时。\n中文、English 与 emoji 🌱；数字 １２３ —— 都保留。"
    actual = inspect_html(convert(text)).all("p")[0].text
    assert actual.encode("utf-8") == text.encode("utf-8")


def test_chinese_article_fixture_preserves_each_text_passage(inspect_html):
    source = (Path(__file__).parent / "fixtures" / "chinese.md").read_text(encoding="utf-8")
    doc = inspect_html(convert(source))
    assert doc.all("h1")[0].text == "写完粘贴，不再排版一小时。"
    assert doc.all("p")[0].text == "你好，创作者！中文标点：，。！？；：“”‘’（）【】——…… 都应原样保留。"
    assert doc.all("li")[0].text == "本地转换，免费使用。"


def test_preview_has_doctype_viewport_and_phone_container(inspect_html):
    html = convert("# 预览", preview=True)
    assert html.lower().startswith("<!doctype html>")
    doc = inspect_html(html)
    assert doc.all("html")[0].attrs["lang"] == "zh-CN"
    assert len(doc.all("body")) == 1
    assert "max-width: 375px" in doc.all("main")[0].attrs["style"]
    assert any(node.attrs.get("name") == "viewport" for node in doc.all("meta"))
    assert '<meta charset="utf-8">' in html
    assert "<style" not in html
    assert " class=" not in html
    assert " id=" not in html


def test_preview_contains_identical_fragment(rich_source):
    fragment = convert(rich_source, footnotes=True)
    assert fragment in convert(rich_source, footnotes=True, preview=True)


def test_preview_title_is_html_escaped(inspect_html):
    html = wrap_preview("<p>ok</p>", '</title><script>alert("x")</script>')
    doc = inspect_html(html)
    assert not doc.all("script")
    assert doc.all("title")[0].text == '</title><script>alert("x")</script>'


def test_default_output_is_only_fragment(inspect_html):
    html = convert("# Title")
    assert html.startswith("<section style=")
    doc = inspect_html(html)
    assert not doc.all("html")
    assert not doc.all("body")
    assert "<!doctype" not in html.lower()


@pytest.mark.parametrize("source", ["", "\n", "   \n\n"])
def test_empty_input_yields_valid_empty_fragment(source, inspect_html):
    doc = inspect_html(convert(source))
    assert len(doc.all("section")) == 1
    assert not doc.all("p")


@pytest.mark.parametrize("codepoint", range(0x4E00, 0x4E66))
def test_large_unicode_corpus_round_trips_as_text(codepoint, inspect_html):
    text = chr(codepoint) + " & < > 😀"
    paragraph = inspect_html(convert(text)).all("p")[0]
    assert paragraph.text == text
