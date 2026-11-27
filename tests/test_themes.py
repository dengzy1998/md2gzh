"""Theme selection, overrides, validation, and isolation between conversions."""

import pytest

from md2gzh import convert
from md2gzh.themes import THEMES, get_theme, validate_theme


@pytest.mark.parametrize("theme,font_size,color", [
    ("classic", "15px", "#333333"),
    ("minimal", "14px", "#444444"),
    ("ink", "16px", "#3e352e"),
])
def test_body_properties_change_with_theme(theme, font_size, color, inspect_html):
    section = inspect_html(convert("text", theme=theme)).all("section")[0]
    assert "font-size: " + font_size in section.attrs["style"]
    assert "color: " + color in section.attrs["style"]


@pytest.mark.parametrize("theme,accent", [("classic", "#1a7f37"), ("minimal", "#222222"), ("ink", "#b03a2e")])
def test_heading_theme_accents(theme, accent, inspect_html):
    assert accent in inspect_html(convert("# 标题", theme=theme)).all("h1")[0].attrs["style"]


def test_ink_warm_background_and_large_line_height(inspect_html):
    style = inspect_html(convert("text", theme="ink")).all("section")[0].attrs["style"]
    assert "background-color: #faf7ef" in style
    assert "line-height: 2" in style


def test_custom_theme_mapping_overrides_one_key_and_keeps_others(inspect_html):
    doc = inspect_html(convert("# Heading\n\nText **bold**", theme={"h1": "color: blue;"}))
    assert doc.all("h1")[0].attrs["style"] == "color: blue;"
    assert "line-height: 1.8" in doc.all("p")[0].attrs["style"]
    assert "font-weight: bold" in doc.all("strong")[0].attrs["style"]


def test_custom_theme_can_extend_raw_html_element(inspect_html):
    doc = inspect_html(convert("<aside>note</aside>", theme_overrides={"aside": "color: purple;"}))
    assert doc.all("aside")[0].attrs["style"] == "color: purple;"


def test_custom_caption_and_block_code_keys(inspect_html):
    doc = inspect_html(convert("![alt](pic.png)\n\n```\nx\n```", theme_overrides={"caption": "font-size: 11px;", "pre code": "color: blue;"}))
    assert doc.all("span")[0].attrs["style"] == "font-size: 11px;"
    assert doc.all("code")[0].attrs["style"] == "color: blue;"


def test_custom_theme_body_key_applies_to_fragment(inspect_html):
    style = inspect_html(convert("Text", theme_overrides={"body": "font-size: 18px;"})).all("section")[0].attrs["style"]
    assert style == "font-size: 18px;"


def test_theme_dictionary_return_is_independent():
    theme = get_theme()
    theme["h1"] = "changed"
    assert get_theme()["h1"] != "changed"
    assert THEMES["minimal"]["h1"] != "changed"


def test_overrides_do_not_leak_to_later_conversions():
    convert("text", theme_overrides={"p": "color: purple;"})
    assert "purple" not in convert("text")


@pytest.mark.parametrize("invalid", [[], "css", 42, None, {"p": 12}, {1: "color: red;"}, {"p": None}])
def test_invalid_theme_data_rejected(invalid):
    with pytest.raises(ValueError, match="mapping element names to CSS strings"):
        validate_theme(invalid)


def test_unknown_theme_lists_available_names():
    with pytest.raises(ValueError, match="available themes: classic, minimal, ink"):
        convert("text", theme="missing")


def test_empty_theme_overrides_keep_base():
    assert get_theme(overrides={}) == get_theme()


@pytest.mark.parametrize("theme", [None, 0, False, [], (), {"p": None}])
def test_convert_rejects_invalid_theme_instead_of_defaulting(theme):
    with pytest.raises(ValueError, match="mapping element names to CSS strings"):
        convert("text", theme=theme)


@pytest.mark.parametrize("theme", ["classic", "minimal", "ink"])
@pytest.mark.parametrize("preview", [False, True])
@pytest.mark.parametrize("footnotes", [False, True])
def test_theme_override_and_link_modes_compose(theme, preview, footnotes, inspect_html):
    source = "# 中 English\n\n[link](https://example.com/?a=1&b=2)\n\n![说明](image.png)"
    html = convert(source, theme=theme, preview=preview, footnotes=footnotes,
                   title="<Title & test>", theme_overrides={"p": "color: purple;"})
    doc = inspect_html(html)
    assert "color: purple;" in doc.all("p")[0].attrs["style"]
    assert len(doc.all("sup")) == int(footnotes)
    assert len(doc.all("a")) == int(not footnotes)
    assert doc.all("img")[0].attrs["alt"] == "说明"
    assert "说明" in html
    assert html.startswith("<!doctype html>") == preview
    if preview:
        assert "&lt;Title &amp; test&gt;" in html
