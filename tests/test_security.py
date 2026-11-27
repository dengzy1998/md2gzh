"""Bounded parser work, malformed encodings and safe file replacement."""
import io
import json
import os
from pathlib import Path

import pytest

from md2gzh import convert
from md2gzh.cli import main
from md2gzh.dom import MAX_NESTING, parse_fragment
from md2gzh.safeio import MAX_INPUT_BYTES, atomic_write, read_bytes, read_stream
from md2gzh.transform import transform_html
from md2gzh.themes import get_theme


@pytest.mark.parametrize('tag', ['div', 'span', 'section', 'blockquote', 'ul', 'li', 'a', 'b'])
@pytest.mark.parametrize('footnotes', [False, True])
def test_nested_html_rejected_with_a_clear_error(tag, footnotes):
    source = ('<' + tag + '>') * (MAX_NESTING + 1) + 'x' + ('</' + tag + '>') * (MAX_NESTING + 1)
    with pytest.raises(ValueError, match='nesting'):
        transform_html(source, get_theme(), footnotes=footnotes)


@pytest.mark.parametrize('tag', ['div', 'span', 'section', 'blockquote'])
def test_reasonable_nesting_preserves_content(tag):
    source = ('<' + tag + '>') * 50 + '中文' + ('</' + tag + '>') * 50
    assert '中文' in convert(source, footnotes=True)


@pytest.mark.parametrize('source', ['x' * (MAX_INPUT_BYTES + 1), '中' * (MAX_INPUT_BYTES // 3 + 1)])
def test_api_rejects_large_markdown_by_encoded_size(source):
    with pytest.raises(ValueError, match='size limit'):
        convert(source)


def test_html_node_count_is_bounded(monkeypatch):
    monkeypatch.setattr('md2gzh.dom.MAX_NODES', 10)
    with pytest.raises(ValueError, match='node count'):
        parse_fragment('<br>' * 11)


def test_html_size_is_bounded_before_parsing(monkeypatch):
    monkeypatch.setattr('md2gzh.dom.MAX_INPUT_BYTES', 10)
    with pytest.raises(ValueError, match='size limit'):
        parse_fragment('中' * 14)


@pytest.mark.parametrize('body', ['\ud800', '\udfff', 'text\udc00'])
def test_surrogates_fail_before_touching_output(tmp_path, monkeypatch, body, capsys):
    output = tmp_path / 'out.html'
    output.write_text('original')
    monkeypatch.setattr('sys.stdin', io.StringIO(body))
    assert main(['-', '-o', str(output)]) == 1
    assert output.read_text() == 'original'
    assert 'Traceback' not in capsys.readouterr().err


@pytest.mark.parametrize('data', [b'\xff', b'\xc0\xaf', b'\xed\xa0\x80', b'\xf0\x80\x80\xaf', b'\xe4\xb8', b'\xff\xfeA\x00'])
def test_invalid_utf8_never_publishes_output(tmp_path, data, capsys):
    path = tmp_path / 'bad.md'
    output = tmp_path / 'out.html'
    path.write_bytes(data)
    output.write_text('original')
    assert main([str(path), '-o', str(output)]) == 1
    assert output.read_text() == 'original'
    assert 'Traceback' not in capsys.readouterr().err


@pytest.mark.parametrize('kind', ['file', 'dangling', 'loop'])
def test_output_links_are_not_followed(tmp_path, kind):
    source = tmp_path / 'in.md'
    source.write_text('# good')
    victim = tmp_path / 'victim'
    output = tmp_path / 'out.html'
    if kind == 'file':
        victim.write_text('original')
    output.symlink_to(output if kind == 'loop' else victim)
    assert main([str(source), '-o', str(output)]) == 1
    assert output.is_symlink()
    if kind == 'file':
        assert victim.read_text() == 'original'
    else:
        assert not victim.exists()


def test_hardlink_output_does_not_truncate_input(tmp_path):
    source, output = tmp_path / 'in.md', tmp_path / 'out.html'
    source.write_text('# original')
    os.link(source, output)
    assert main([str(source), '-o', str(output)]) == 0
    assert source.read_text() == '# original'
    assert '<h1' in output.read_text()


def test_atomic_replace_failure_preserves_existing_output(tmp_path, monkeypatch):
    output = tmp_path / 'out.html'
    output.write_text('original')
    def fail(*args):
        raise OSError('disk failure')
    monkeypatch.setattr('md2gzh.safeio.os.replace', fail)
    with pytest.raises(OSError, match='disk failure'):
        atomic_write(output, 'new')
    assert output.read_text() == 'original'
    assert list(tmp_path.iterdir()) == [output]


@pytest.mark.parametrize('direction', ['input', 'output', 'theme'])
def test_fifos_are_rejected_without_blocking(tmp_path, direction):
    pipe = tmp_path / 'pipe.md'
    os.mkfifo(pipe)
    source = tmp_path / 'good.md'
    source.write_text('good')
    args = {'input': [str(pipe)], 'output': [str(source), '-o', str(pipe)], 'theme': [str(source), '--theme-file', str(pipe)]}[direction]
    assert main(args) == 1
    assert not source.with_suffix('.html').exists()


@pytest.mark.parametrize('value', ['[', 'null', '42', 'true', '"text"', '[]', '{"p": []}', '{"p": false}', '{"p": {}}', '{"p": 1e9999}'])
def test_hostile_theme_json_fails_without_touching_output(tmp_path, value):
    source = tmp_path / 'in.md'
    source.write_text('good')
    output = tmp_path / 'out.html'
    output.write_text('original')
    theme = tmp_path / 'theme.json'
    theme.write_text(value)
    assert main([str(source), '-o', str(output), '--theme-file', str(theme)]) == 1
    assert output.read_text() == 'original'


def test_deep_json_is_reported_without_traceback(tmp_path, capsys):
    source, theme = tmp_path / 'in.md', tmp_path / 'theme.json'
    source.write_text('good')
    theme.write_text('[' * 2000 + '0' + ']' * 2000)
    assert main([str(source), '--theme-file', str(theme)]) == 1
    assert 'Traceback' not in capsys.readouterr().err


def test_theme_file_size_is_bounded(tmp_path):
    source, theme = tmp_path / 'in.md', tmp_path / 'theme.json'
    source.write_text('good')
    theme.write_bytes(b' ' * (256 * 1024 + 1))
    assert main([str(source), '--theme-file', str(theme)]) == 1
    assert not source.with_suffix('.html').exists()


@pytest.mark.parametrize('data', [b'abcd', 'abcd', '中文'])
def test_stream_limit_counts_encoded_bytes(data):
    stream = io.BytesIO(data) if isinstance(data, bytes) else io.StringIO(data)
    with pytest.raises(ValueError, match='size limit'):
        read_stream(stream, limit=3)


def test_sparse_huge_input_rejected_before_reading(tmp_path):
    path = tmp_path / 'large.md'
    with path.open('wb') as stream:
        stream.truncate(MAX_INPUT_BYTES + 1)
    assert main([str(path)]) == 1
    assert not path.with_suffix('.html').exists()


@pytest.mark.parametrize('source', ['<div><b>x</div></b>', '<div><br/><img src="x" alt="中"></div>', '<!-- open', '<p title="&quot;&lt;">x</p>', '<style>unclosed', '</div>' * 1000, '<div a="1" a="2">x</div>'])
def test_malformed_fragments_have_deterministic_output(source):
    assert convert(source) == convert(source)


def test_bom_is_not_rendered_as_article_text(tmp_path):
    source = tmp_path / 'bom.md'
    source.write_text('# 标题', encoding='utf-8-sig')
    assert main([str(source)]) == 0
    html = source.with_suffix('.html').read_text()
    assert '<h1' in html
    assert '\ufeff' not in html
    assert '\ufeff' not in convert('\ufeff# 标题')


@pytest.mark.parametrize('marker', ['\\', '*', '[', '![', '`', '<'])
def test_dense_inline_syntax_is_rejected_before_expensive_substitutions(marker):
    with pytest.raises(ValueError, match='complexity'):
        convert(marker * 10000)


def test_dense_fenced_code_is_preserved():
    body = '\\' * 10000 + '\n'
    assert '\\' * 10000 in convert('```\n' + body + '```')


def test_inline_complexity_limit_is_per_paragraph():
    html = convert(('\\' * 200 + '\n\n') * 40)
    assert html.count('<p') == 40


def test_theme_amplification_stops_during_styling(monkeypatch):
    monkeypatch.setattr('md2gzh.transform.MAX_OUTPUT_BYTES', 1000)
    with pytest.raises(ValueError, match='output size limit'):
        convert(('text\n\n') * 20, theme_overrides={'p': 'x' * 400})


def test_serialized_output_has_an_independent_budget(monkeypatch):
    monkeypatch.setattr('md2gzh.dom.MAX_OUTPUT_BYTES', 100)
    with pytest.raises(ValueError, match='output size limit'):
        convert('a' * 200, theme={'body': '', 'p': ''})


@pytest.mark.parametrize('content', ['<!--x-->', 'text<br>'])
def test_comments_and_text_count_toward_node_budget(monkeypatch, content):
    monkeypatch.setattr('md2gzh.dom.MAX_NODES', 5)
    with pytest.raises(ValueError, match='node count'):
        parse_fragment(content * 6)


def test_large_api_theme_is_rejected():
    with pytest.raises(ValueError, match='theme exceeds size limit'):
        convert('text', theme={'p': 'x' * (256 * 1024 + 1)})


@pytest.mark.parametrize('seed', range(79))
def test_seeded_malformed_html_unicode_fragments_serialize_deterministically(seed):
    import random
    alphabet = '<>/!="\'&;#x0123中𠀀😀\u0301\u200d\n\t'
    rng = random.Random(seed)
    source = ''.join(rng.choice(alphabet) for _ in range(rng.randrange(0, 700)))
    def render():
        try:
            return ('html', convert(source, footnotes=bool(seed & 1)))
        except ValueError as exc:
            return ('error', str(exc))

    first, second = render(), render()
    assert first == second
    if first[0] == 'html':
        first[1].encode('utf-8')
    else:
        assert first[1] == 'HTML nesting exceeds limit'
