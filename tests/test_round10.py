"""Round 10: Markdown parser, DOM and URL adversarial properties."""
import random
from html import escape
from urllib.parse import urlsplit

import pytest

from md2gzh import convert
from md2gzh.dom import elements, parse_fragment
from md2gzh.transform import transform_html


@pytest.mark.parametrize('seed', range(160))
def test_nested_lists_and_unicode_inline_markup_preserve_all_leaf_text(seed, inspect_html):
    rng = random.Random(0xA800 + seed)
    leaves = ['L' + ''.join(rng.choice('中A😀𠀀\u0301\u200d\u00a0 &<>') for _ in range(20)) + 'R' for _ in range(4)]
    # Four-space nesting and escaped prose are Python-Markdown syntax.
    source = '\n'.join([f'- **{escape(leaves[0])}**', f'    - `{leaves[1]}`',
                        f'        - *{escape(leaves[2])}*', f'- **{escape(leaves[3])}**'])
    doc = inspect_html(convert(source, theme=('classic', 'minimal', 'ink')[seed % 3]))
    # Read the outer list once: parent li text already includes nested li text.
    rendered = doc.all('ul')[0].text
    expected = ''.join(ch for leaf in leaves for ch in leaf)
    assert ''.join(ch for ch in rendered if not ch.isspace()) == ''.join(ch for ch in expected if not ch.isspace())
    assert len(doc.all('ul')) == 3
    assert len(doc.all('li')) == 4
    assert [n.text for n in doc.all('strong')] == [leaves[0], leaves[3]]
    assert [n.text for n in doc.all('code')] == [leaves[1]]
    assert [n.text for n in doc.all('em')] == [leaves[2]]


@pytest.mark.parametrize('seed', range(140))
def test_trusted_raw_html_attributes_and_styles_survive_transform(seed, inspect_html):
    rng = random.Random(0xA900 + seed)
    payload = ''.join(rng.choice('中A😀𠀀\u0301\u200d &<>"\'') for _ in range(24))
    html = f'<section id="rm" class="rm"><div data-x="{escape(payload, quote=True)}"><a href="https://e.test/{seed}?q=a&amp;b=c" onclick="bad()" style="color:blue">{escape(payload)}</a></div></section>'
    output = transform_html(html, {'body':'color:black', 'a':'font-weight:bold'})
    tree = parse_fragment(output)
    independent = inspect_html(output).all('a')
    assert len(independent) == 1 and independent[0].text == payload
    nodes = list(elements(tree))
    section = next(node for node in nodes if node.tag == 'section')
    div = next(node for node in nodes if node.tag == 'div')
    anchor = next(node for node in nodes if node.tag == 'a')
    assert 'id' not in section.attrs and 'class' not in section.attrs
    assert all('id' not in node.attrs and 'class' not in node.attrs for node in nodes)
    assert div.attrs['data-x'] == payload
    assert anchor.children == [payload]
    assert anchor.attrs['href'] == f'https://e.test/{seed}?q=a&b=c'
    assert anchor.attrs['style'] == 'font-weight:bold; color:blue;'
    # Raw author HTML is trusted; event handlers are intentionally preserved.
    assert anchor.attrs['onclick'] == 'bad()'
    assert independent[0].attrs == anchor.attrs


@pytest.mark.parametrize('seed', range(140))
def test_markdown_links_encode_unicode_urls_and_keep_endnotes_unique(seed, inspect_html):
    rng = random.Random(0xAA00 + seed)
    target = f'https://例え.test/中😀/{seed}?q=a%20b&tag={rng.choice(["𠀀", "e\u0301", "片段"])}'
    source = f'[第一]({target}) and [第二](<{target}>)'
    linked = inspect_html(convert(source))
    assert [n.attrs['href'] for n in linked.all('a')] == [target, target]
    assert [n.text for n in linked.all('a')] == ['第一', '第二']
    doc = inspect_html(convert(source, footnotes=True))
    assert [node.text for node in doc.all('sup')] == ['[1]', '[1]']
    endnotes = doc.all('li')
    assert len(endnotes) == 1
    assert endnotes[0].text == target
    assert urlsplit(endnotes[0].text).hostname == '例え.test'


@pytest.mark.parametrize('seed', range(120))
def test_fence_delimiters_and_escaped_raw_html_remain_structural(seed, inspect_html):
    rng = random.Random(0xAB00 + seed)
    fence = '`' * (3 + seed % 5)
    code = ''.join(rng.choice('中A😀𠀀<>&\u0301\u200d{}[]') for _ in range(35))
    html = f'<p title="{escape(code, quote=True)}">{escape(code)}</p>'
    source = f'前言 {seed}\n\n{fence}html\n{html}\n{fence}\n\n结尾 {seed}'
    output = convert(source, preview=bool(seed % 2), theme=('classic','minimal','ink')[seed % 3])
    doc = inspect_html(output)
    assert [node.text for node in doc.all('p') if node.text.startswith('前言') or node.text.startswith('结尾')] == [f'前言 {seed}', f'结尾 {seed}']
    code_nodes = doc.all('code')
    assert [n.text for n in code_nodes] == [html + '\n']
    assert [n.text for n in doc.all('pre')] == [html + '\n']
    assert len(doc.all('p')) == 2
    assert not doc.all('script')


@pytest.mark.parametrize('seed', range(80))
def test_theme_transform_preserves_trusted_attrs_and_unicode(seed):
    rng = random.Random(0xAC00 + seed)
    value = ''.join(rng.choice('中A😀𠀀\u0301\u200d') for _ in range(50))
    html = f'<div id="x" class="y" onclick="evil"><span title="{escape(value, quote=True)}">{escape(value)}</span></div>'
    tree = parse_fragment(transform_html(html, {'body':'margin:0', 'span':'color:red'}))
    nodes = list(elements(tree))
    assert all('id' not in node.attrs and 'class' not in node.attrs for node in nodes)
    assert next(node for node in nodes if node.tag == 'div').attrs['onclick'] == 'evil'
    span = next(node for node in nodes if node.tag == 'span')
    assert span.attrs['title'] == value
    assert span.children == [value]
