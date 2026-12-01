"""Round 15: malformed syntax, balanced trees, link traversal and isolation."""
from copy import deepcopy
from html import escape
import random

import pytest

from md2gzh import convert
from md2gzh.dom import Element, elements, parse_fragment, serialize
from md2gzh.themes import get_theme
from md2gzh.transform import transform_html


def text_for(rng, count):
    return ''.join(rng.choice('中𠀀\U000323b0😀e\u0301\u200d\u2067\u2069\ue001\ufffe&<>"') for _ in range(count))


@pytest.mark.parametrize('seed', range(600))
def test_seeded_malformed_html_and_markdown_are_deterministic_and_bounded(seed, inspect_html):
    rng = random.Random(0xA15001 + seed)
    tokens = ['<', '>', '</p>', '<p class="gone" id="gone">', '<!--', '-->',
              '<![BOGUS]>', '<![CDATA[x]]>', '&amp;', '&#xD800;', '&#0;',
              '<style>x{color:red}</style>', '<img alt="字&amp;" src="x">',
              '**', '`', '[', '](https://example.test)', '\\', '\n\n', '字😀']
    source = ''.join(rng.choice(tokens) for _ in range(rng.randrange(5, 80)))
    for operation in (lambda s: transform_html(s, {}, footnotes=bool(seed % 2)),
                      lambda s: convert(s, footnotes=bool(seed % 2))):
        output = operation(source)
        assert output == operation(source)
        assert output.startswith('<section') and output.endswith('</section>')
        assert len(output.encode('utf-8')) < 100000
        parsed = inspect_html(output)
        def walk(node):
            yield node
            for child in node.children:
                yield from walk(child)
        assert all(node.tag != 'style' and not ({'class', 'id'} & node.attrs.keys()) for node in walk(parsed))


@pytest.mark.parametrize('seed', range(400))
def test_nested_external_anchors_reserve_preorder_numbers_and_image_subtrees_remain_links(seed, inspect_html):
    rng = random.Random(0xA15002 + seed)
    urls = [f'https://例え.test/{seed}/{i}?x=字&y=1' for i in range(4)]
    outer, inner = rng.choice(urls), rng.choice(urls)
    local = '#local'
    image = rng.choice(urls)
    tail = rng.choice(urls)
    html = (f'<a href="{escape(outer, quote=True)}">outer'
            f'<a href="{escape(inner, quote=True)}">inner</a>end</a>'
            f'<a href="{local}">local</a>'
            f'<a href="{escape(image, quote=True)}"><span><img src="x" alt="caption"></span></a>'
            f'<a href="{escape(tail, quote=True)}">tail</a>')
    numbers = {}
    for url in (outer, inner, tail):
        numbers.setdefault(url, len(numbers) + 1)
    output = inspect_html(transform_html(html, {}, footnotes=True))
    assert [n.text for n in output.all('sup')] == [f'[{numbers[u]}]' for u in (inner, outer, tail)]
    assert [n.text for n in output.all('li')] == list(numbers)
    assert [n.attrs['href'] for n in output.all('a')] == [local, image]
    assert len(output.all('img')) == 1
    assert [n.text for n in output.all('span') if n.text == 'caption']


@pytest.mark.parametrize('seed', range(500))
def test_balanced_generated_trees_roundtrip_text_attributes_and_document_order(seed):
    rng = random.Random(0xA15003 + seed)
    expected_text, expected_tags = [], []
    def build(depth):
        tag = rng.choice(['p', 'em', 'strong', 'aside', 'span', 'article'])
        expected_tags.append(tag)
        value = text_for(rng, rng.randrange(1, 20))
        expected_text.append(value)
        node = Element(tag, {'data-text': value, 'title': value}, [value])
        if depth:
            node.children.extend(build(depth - 1) for _ in range(rng.randrange(1, 3)))
        return node
    tree = build(1 + seed % 4)
    before = deepcopy(tree)
    html = serialize(tree)
    parsed = parse_fragment(html)
    assert serialize(parsed) == html
    assert [node.tag for node in elements(parsed) if node.tag] == expected_tags
    def data(node):
        return ''.join(child if isinstance(child, str) else data(child) for child in node.children)
    assert data(parsed) == ''.join(expected_text)
    assert tree == before
    assert [(n.attrs['data-text'], n.attrs['title']) for n in elements(parsed) if n.tag] == [(s, s) for s in expected_text]


@pytest.mark.parametrize('seed', range(500))
def test_unicode_scalars_remain_literal_in_markdown_code_links_and_captions(seed, inspect_html):
    rng = random.Random(0xA15004 + seed)
    # Explicit HTML escaping isolates text semantics from Markdown punctuation.
    value = text_for(rng, 30)
    url = f'https://例え.test/{seed}?q=字&x=1'
    source = (f'<p>{escape(value)}</p>\n\n'
              f'~~~text\n{value}\t  \n~~~\n\n'
              f'<a href="{escape(url, quote=True)}">{escape(value)}</a>\n\n'
              f'<img src="x" alt="{escape(value, quote=True)}">')
    output = inspect_html(convert(source, theme=('classic', 'minimal', 'ink')[seed % 3], footnotes=True))
    assert output.all('p')[0].text == value
    assert [n.text for n in output.all('code')] == [value + '\t  \n']
    assert [n.text for n in output.all('li')] == [url]
    assert [n.text for n in output.all('sup')] == ['[1]']
    assert [n.attrs['alt'] for n in output.all('img')] == [value]
    assert [n.text for n in output.all('span')] == [value]


@pytest.mark.parametrize('seed', range(300))
def test_html_node_and_depth_budgets_count_exact_tree_structure(seed, monkeypatch):
    import md2gzh.dom as dom
    count = 1 + seed % 50
    # Each empty element contributes one node; each comment contributes one.
    source = ('<i></i><!--x-->' * count)
    monkeypatch.setattr(dom, 'MAX_NODES', count * 2)
    assert len(parse_fragment(source).children) == count * 2
    monkeypatch.setattr(dom, 'MAX_NODES', count * 2 - 1)
    with pytest.raises(ValueError, match='node count'):
        parse_fragment(source)
    monkeypatch.setattr(dom, 'MAX_NODES', 100000)
    depth = 2 + seed % 30
    source = '<div>' * depth + '字' + '</div>' * depth
    monkeypatch.setattr(dom, 'MAX_NESTING', depth + 1)
    assert serialize(parse_fragment(source)) == source
    monkeypatch.setattr(dom, 'MAX_NESTING', depth)
    with pytest.raises(ValueError, match='nesting'):
        parse_fragment(source)


@pytest.mark.parametrize('seed', range(400))
def test_caption_and_author_styles_follow_exact_precedence_without_mutating_mapping(seed, inspect_html):
    rng = random.Random(0xA15005 + seed)
    value = text_for(rng, 25)
    theme = {'body': f'--seed:{seed}', 'img': 'width:70%;', 'caption': 'display:block; color:green;',
             'span': 'color:red;', 'pre code': 'white-space:pre;', 'code': 'color:blue;'}
    before = deepcopy(theme)
    html = (f'<img src="x" alt="{escape(value, quote=True)}" style="width:20%">'
            f'<span style="color:orange">{escape(value)}</span>'
            '<pre><code class="gone">code</code></pre><code>inline</code>')
    output = inspect_html(transform_html(html, theme))
    assert output.all('img')[0].attrs['style'] == 'width:70%; width:20%;'
    assert [n.text for n in output.all('span')] == [value, value]
    assert [n.attrs['style'] for n in output.all('span')] == ['display:block; color:green;', 'color:red; color:orange;']
    assert [n.attrs['style'] for n in output.all('code')] == ['white-space:pre;', 'color:blue;']
    assert theme == before


@pytest.mark.parametrize('seed', range(300))
def test_repeated_conversions_do_not_share_notes_theme_mutations_or_preview_titles(seed):
    rng = random.Random(0xA15006 + seed)
    name = ('classic', 'minimal', 'ink')[seed % 3]
    original = get_theme(name)
    overrides = {'p': f'--seed:{seed}; color:purple;', 'body': 'font-size:17px;'}
    before = deepcopy(overrides)
    title = text_for(rng, 20)
    source = f'[one](https://example.test/{seed})\n\n正文'
    first = convert(source, theme=name, theme_overrides=overrides, footnotes=True, preview=True, title=title)
    unrelated = convert(f'[two](https://other.test/{seed})', theme='ink', footnotes=True)
    assert '[1]' in unrelated and '[2]' not in unrelated
    assert first == convert(source, theme=name, theme_overrides=overrides, footnotes=True, preview=True, title=title)
    assert '<title>' + escape(title) + '</title>' in first
    assert get_theme(name) == original and overrides == before
    assert 'color:purple' not in convert(source, theme=name)
