"""Representative document contracts and actionable conversion diagnostics."""

import json
from pathlib import Path

import pytest

from md2gzh.cli import main
from md2gzh.transform import convert

CORPUS = Path(__file__).parent / 'corpus'
CONTRACTS = json.loads((CORPUS / 'contracts.json').read_text(encoding='utf-8'))


@pytest.mark.parametrize('name', sorted(CONTRACTS))
def test_corpus_semantic_contract(name, inspect_html):
    """Expectations are hand-authored, inspected independently of the converter DOM."""
    output = convert((CORPUS / name).read_text(encoding='utf-8'))
    root = inspect_html(output)
    contract = CONTRACTS[name]
    for tag, texts in contract.get('tags', {}).items():
        assert [node.text for node in root.all(tag)] == texts, (name, tag)
    for tag, expected in contract.get('attributes', {}).items():
        nodes = root.all(tag)
        assert len(nodes) == len(expected), (name, tag)
        for node, attrs in zip(nodes, expected):
            assert {key: node.attrs.get(key) for key in attrs} == attrs
    for tag in ('p', 'h1', 'h2', 'code', 'img', 'a'):
        assert all('class' not in node.attrs and 'id' not in node.attrs for node in root.all(tag))


@pytest.mark.parametrize('name', sorted(CONTRACTS))
@pytest.mark.parametrize('ending', ['\r\n', '\r'], ids=['CRLF', 'CR'])
def test_corpus_line_endings_are_canonical(name, ending):
    source = (CORPUS / name).read_text(encoding='utf-8')
    assert convert(source.replace('\n', ending)) == convert(source)


@pytest.mark.parametrize('name', sorted(CONTRACTS))
def test_corpus_cli_matches_library(name, capsys):
    path = CORPUS / name
    assert main([str(path), '--stdout', '--footnotes', '--preview']) == 0
    captured = capsys.readouterr()
    expected = convert(path.read_text(encoding='utf-8'), footnotes=True, preview=True, title=name)
    assert captured.out == expected
    assert captured.err == ''


def test_reference_link_notes_reuse_number_and_preserve_local_links(inspect_html):
    root = inspect_html(convert((CORPUS / 'reference-links.md').read_text(), footnotes=True))
    assert [node.text for node in root.all('sup')] == ['[1]', '[1]']
    assert [node.text for node in root.all('li')] == ['https://example.test/a?x=1&y=2']
    assert [node.attrs['href'] for node in root.all('a')] == ['#part', 'guide.md']


def test_linked_image_is_not_replaced_by_endnote(inspect_html):
    root = inspect_html(convert((CORPUS / 'image-references.md').read_text(encoding='utf-8'), footnotes=True))
    assert not root.all('sup')
    link = root.all('a')[0]
    assert link.attrs['href'] == 'https://example.test/full'
    assert link.all('img')[0].attrs['src'] == 'assets/click.png'
    assert [node.text for node in root.all('span')] == ['A & B', 'click']


def test_table_alignment_survives_inline_styling(inspect_html):
    root = inspect_html(convert((CORPUS / 'aligned-table.md').read_text(encoding='utf-8')))
    for tag in ('th', 'td'):
        for index, node in enumerate(root.all(tag)):
            assert f'text-align: {("left", "right", "center")[index % 3]}' in node.attrs['style']


def test_code_content_does_not_become_links_images_or_headings(inspect_html):
    source = '```md\n# fake\n![alt](missing.png)\n[link](https://example.test)\n| a | b |\n```'
    root = inspect_html(convert(source, footnotes=True))
    assert root.all('code')[0].text == source.split('\n', 1)[1].rsplit('```', 1)[0]
    for tag in ('h1', 'img', 'a', 'table', 'sup'):
        assert root.all(tag) == []


def test_unclosed_fence_is_literal_prose(inspect_html):
    root = inspect_html(convert('```python\nno closing fence'))
    assert not root.all('pre')
    assert root.all('p')[0].text == '```python\nno closing fence'


def test_relative_image_is_not_read_from_disk(tmp_path, monkeypatch, inspect_html):
    monkeypatch.chdir(tmp_path)
    root = inspect_html(convert('![missing](never-created.png)'))
    assert root.all('img')[0].attrs['src'] == 'never-created.png'
    assert list(tmp_path.iterdir()) == []


@pytest.mark.parametrize('failure, stage, reason', [
    ('missing', 'reading Markdown', 'No such file'),
    ('encoding', 'reading Markdown', 'utf-8'),
    ('complexity', 'converting Markdown', 'inline complexity'),
    ('theme', 'loading theme', 'cannot load theme file'),
    ('options', 'validating options', 'unknown theme'),
    ('output', 'writing output', 'No such file'),
])
def test_cli_diagnostics_identify_source_and_operation(failure, stage, reason, tmp_path, capsys):
    source = tmp_path / 'article 中.md'
    source.write_text('# Good\n', encoding='utf-8')
    argv = [str(source), '--stdout']
    if failure == 'missing':
        source.unlink()
    elif failure == 'encoding':
        source.write_bytes(b'\xff')
    elif failure == 'complexity':
        source.write_text('*' * 4097)
    elif failure == 'theme':
        theme = tmp_path / 'theme.json'
        theme.write_text('{broken')
        argv += ['--theme-file', str(theme)]
    elif failure == 'options':
        argv += ['--theme', 'nonexistent']
    elif failure == 'output':
        argv = [str(source), '-o', str(tmp_path / 'absent' / 'output.html')]
    assert main(argv) == 1
    captured = capsys.readouterr()
    assert captured.out == ''
    assert captured.err.startswith('md2gzh: ')
    assert reason in captured.err
    assert f'while {stage}' in captured.err
    assert f'input={str(source)!r}' in captured.err
    assert 'Traceback' not in captured.err
    assert not source.with_suffix('.html').exists()


def test_stdin_conversion_failure_identifies_stream(monkeypatch, capsys):
    import io
    import sys
    monkeypatch.setattr(sys, 'stdin', io.StringIO('*' * 4097))
    assert main(['-']) == 1
    captured = capsys.readouterr()
    assert captured.out == ''
    assert "while converting Markdown; input='-'" in captured.err
