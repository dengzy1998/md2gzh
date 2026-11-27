"""Theme/footnote interactions and raw HTML fidelity through the public API."""
from html import escape
import pytest
from md2gzh import convert
from md2gzh.transform import transform_html
from md2gzh.themes import get_theme


@pytest.mark.parametrize('theme', ['classic', 'minimal', 'ink'])
@pytest.mark.parametrize('notes', [False, True])
@pytest.mark.parametrize('source,tag,text', [
    ('# 中文', 'h1', '中文'), ('## English', 'h2', 'English'),
    ('**强调**', 'strong', '强调'), ('*斜体*', 'em', '斜体'),
    ('`<x> & y`', 'code', '<x> & y'), ('> 引用', 'blockquote', '引用'),
    ('- 甲\n- 乙', 'ul', '甲'), ('1. first\n2. second', 'ol', 'first'),
    ('[网址](https://example.org)', 'p', '网址'),
    ('![说明](pic.png)', 'span', '说明'),
    ('```text\n\t<&>\n```', 'code', '\t<&>'),
    ('|列|值|\n|--|--|\n|甲|乙|', 'td', '甲'),
])
def test_article_element_contract(theme, notes, source, tag, text, inspect_html):
    output = convert(source, theme=theme, footnotes=notes)
    doc = inspect_html(output)
    assert any(text in node.text for node in doc.all(tag))
    assert all(node.attrs.get('style') for node in doc.all(tag))
    assert 'class=' not in output and ' id=' not in output
    assert output == convert(source, theme=theme, footnotes=notes)
    if 'https://' in source:
        assert len(doc.all('sup')) == int(notes)
        assert len(doc.all('a')) == int(not notes)


@pytest.mark.parametrize('theme', ['classic', 'minimal', 'ink'])
@pytest.mark.parametrize('notes', [False, True])
@pytest.mark.parametrize('tag', ['aside', 'section', 'div', 'p', 'span', 'strong', 'em', 'blockquote', 'li', 'h3', 'code', 'pre'])
def test_raw_author_html_cleanup_and_text_fidelity(theme, notes, tag, inspect_html):
    text = '中 & <literal> "quoted" 😀'
    source = f'<{tag} class="old" id="old" style="color: rebeccapurple;">{escape(text)}</{tag}>'
    output = transform_html(source, get_theme(theme), footnotes=notes)
    node = inspect_html(output).all(tag)[0 if tag != 'section' else 1]
    assert node.text == text
    assert node.attrs['style'].endswith('color: rebeccapurple;')
    assert 'class' not in node.attrs and 'id' not in node.attrs


@pytest.mark.parametrize('theme', ['classic', 'minimal', 'ink'])
@pytest.mark.parametrize('wrapper', ['span', 'strong', 'em', 'div'])
def test_nested_raw_links_are_all_numbered(theme, wrapper, inspect_html):
    source = f'<a href="https://outer.example"><{wrapper}><a href="https://inner.example">inner</a></{wrapper}></a>'
    doc = inspect_html(transform_html(source, get_theme(theme), footnotes=True))
    assert not doc.all('a')
    assert [n.text for n in doc.all('li')] == ['https://outer.example', 'https://inner.example']
    assert sorted(n.text for n in doc.all('sup')) == ['[1]', '[2]']
    assert doc.all(wrapper)
