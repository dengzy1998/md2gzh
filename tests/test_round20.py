"""Round 20 independent DOM, fenced-code, reference and Unicode contracts."""
from html import escape
from html.parser import HTMLParser
import random
import pytest
from md2gzh import convert
from md2gzh.dom import parse_fragment, serialize, elements
from md2gzh.engine import render_markdown, _protect_parser_markers
from md2gzh.transform import transform_html
from md2gzh.themes import validate_theme


class Text(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.parts = []
    def handle_data(self, data):
        self.parts.append(data)


def text_of(source):
    p = Text(); p.feed(source); p.close()
    return ''.join(p.parts)


def payload(r, count):
    return ''.join(r.choice('中𠀀😀éＡ\u200d\u2067\u2028\ufdd0&<>"') for _ in range(count))


@pytest.mark.parametrize('seed', range(1800))
def test_external_reference_numbering_matches_first_seen_url_oracle(seed):
    r = random.Random(0x200201 + seed)
    urls = [f'https://example.test/{seed}/{i}?a=1&b=字' for i in range(1 + seed % 8)]
    chosen = [r.choice(urls) for _ in range(1 + seed % 20)]
    source = ''.join(f'<a href="{escape(url, quote=True)}">字{i}</a>' for i, url in enumerate(chosen))
    output = transform_html(source, {}, footnotes=True)
    tree = parse_fragment(output)
    supers = [text_of(serialize(n)) for n in elements(tree) if n.tag == 'sup']
    notes = [text_of(serialize(n)) for n in elements(tree) if n.tag == 'li']
    ordered = list(dict.fromkeys(chosen))
    assert notes == ordered
    assert supers == [f'[{ordered.index(url) + 1}]' for url in chosen]
    assert all(n.tag != 'a' for n in elements(tree))


@pytest.mark.parametrize('seed', range(1800))
def test_fenced_code_preserves_tabs_blank_lines_and_unicode(seed):
    r = random.Random(0x200202 + seed)
    body = '\t' + payload(r, 1 + seed % 80) + '\n\n\t尾  \n'
    fence = '~' * (3 + seed % 5)
    result = convert(fence + 'text\n' + body + fence)
    code = [n for n in elements(parse_fragment(result)) if n.tag == 'code']
    assert len(code) == 1
    assert text_of(serialize(code[0])) == body


@pytest.mark.parametrize('seed', range(1800))
def test_dom_text_and_attribute_escaping_is_stable(seed):
    r = random.Random(0x200203 + seed)
    value = payload(r, 1 + seed % 110)
    source = f'<p title="{escape(value, quote=True)}" class="gone" id="gone">{escape(value)}<br>{escape(value)}</p>'
    first = parse_fragment(source)
    serialized = serialize(first)
    second = parse_fragment(serialized)
    ps = [n for n in elements(second) if n.tag == 'p']
    assert len(ps) == 1 and ps[0].attrs == {'title': value}
    assert text_of(serialized) == value + value
    assert serialize(second) == serialized


@pytest.mark.parametrize('seed', range(1800))
def test_caption_and_author_css_contract_is_owned_per_conversion(seed):
    r = random.Random(0x200204 + seed)
    alt = payload(r, 1 + seed % 65)
    theme = {'p': 'color: red;', 'caption': 'font-size: 12px;'}
    source = f'<p style="color: blue"><img src="image.png" alt="{escape(alt, quote=True)}"></p>'
    output = transform_html(source, theme)
    nodes = list(elements(parse_fragment(output)))
    paragraph = next(n for n in nodes if n.tag == 'p')
    captions = [n for n in nodes if n.tag == 'span']
    assert paragraph.attrs['style'] == 'color: red; color: blue;'
    assert len(captions) == 1 and text_of(serialize(captions[0])) == alt
    assert theme == {'p': 'color: red;', 'caption': 'font-size: 12px;'}
    assert output == transform_html(source, theme)


@pytest.mark.parametrize('seed', range(1800))
def test_seeded_malformed_html_and_markdown_public_boundary(seed):
    r = random.Random(0x200205 + seed)
    tokens = ('<![', ']]>', '<!--', '-->', '<p', '</b>', 'style', 'script', '<', '>', '[', '](', '**', '`', '\n', '&;', '\x00', '中', '𠀀', '\u2028')
    source = ''.join(r.choice(tokens) for _ in range(1 + seed % 120))
    output = convert(source, footnotes=bool(seed & 1), preview=bool(seed & 2))
    assert isinstance(output, str) and output
    assert len(output.encode('utf-8')) < 100000


@pytest.mark.parametrize('seed', range(1800))
def test_surrogates_rejected_at_all_document_and_theme_boundaries(seed):
    r = random.Random(0x200206 + seed)
    bad = payload(r, seed % 60) + chr(0xD800 + r.randrange(0x800))
    for action in (lambda: render_markdown(bad), lambda: parse_fragment(bad), lambda: validate_theme({'p': bad})):
        with pytest.raises(ValueError, match='valid UTF-8'):
            action()
    valid = payload(r, 1 + seed % 60)
    theme = {'p': valid}
    result = validate_theme(theme)
    assert result == theme and result is not theme


@pytest.mark.parametrize('seed', range(243))
def test_marker_allocation_restores_both_controls_without_private_use_collision(seed):
    r = random.Random(0x200207 + seed)
    source = '\x02\x03' + ''.join(chr(0xF0000 + r.randrange(512)) for _ in range(1 + seed)) + payload(r, seed % 40)
    protected, replacements = _protect_parser_markers(source)
    assert len(replacements) == 2
    assert len(set(p for p, _ in replacements)) == 2
    for placeholder, marker in replacements:
        assert placeholder not in source
        protected = protected.replace(placeholder, marker)
    assert protected == source
