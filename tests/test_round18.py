"""Round 18: end-to-end option, author-content and output-error contracts."""
from html import escape
import os
import random

import pytest

from md2gzh import convert
from md2gzh.cli import main
from md2gzh.safeio import atomic_write


def text(seed):
    rng = random.Random(0x180201 + seed)
    return "文字" + "".join(rng.choice("中😀e\u0301\u2067\u2028Ａxyz&<>\"'") for _ in range(1 + seed % 70))


@pytest.mark.parametrize("seed", range(1200))
def test_cli_option_errors_precede_stdin_and_preserve_destination(seed, tmp_path, monkeypatch, capsys):
    class Unreadable:
        def read(self, *args):
            pytest.fail("invalid options must be rejected before reading stdin")
    monkeypatch.setattr("sys.stdin", Unreadable())
    out = tmp_path / "existing.html"
    original = text(seed).encode("utf-8")
    out.write_bytes(original)
    options = ["--theme", f"missing-{seed}"]
    if seed & 1:
        theme = tmp_path / "theme.json"
        theme.write_text('{"p": ' + str(seed) + '}', encoding="utf-8")
        options = ["--theme-file", str(theme)]
    assert main(["-", "-o", str(out)] + options) == 1
    captured = capsys.readouterr()
    assert captured.err.startswith("md2gzh:")
    assert not captured.out
    assert "Traceback" not in captured.err
    assert out.read_bytes() == original


@pytest.mark.parametrize("seed", range(1400))
def test_control_markers_survive_link_targets_titles_alt_and_endnotes(seed, inspect_html):
    value = "\x02" + text(seed) + "\x03"
    url = f"https://example.test/{seed}?q=" + value
    source = (f'<a href="{escape(url, quote=True)}" title="{escape(value, quote=True)}">label</a>\n\n'
              f'<img src="image-{seed}.png" alt="{escape(value, quote=True)}" title="{escape(value, quote=True)}">')
    document = inspect_html(convert(source, footnotes=bool(seed & 1), preview=bool(seed & 2)))
    assert document.all("img")[0].attrs["alt"] == value
    assert document.all("img")[0].attrs["title"] == value
    assert [node.text for node in document.all("span")] == [value]
    if seed & 1:
        assert [node.text for node in document.all("li")] == [url]
        assert [node.text for node in document.all("sup")] == ["[1]"]
    else:
        assert document.all("a")[0].attrs["href"] == url
        assert document.all("a")[0].attrs["title"] == value


@pytest.mark.parametrize("seed", range(1200))
def test_utf8_validation_happens_before_any_staging_or_output_change(seed, tmp_path):
    target = tmp_path / "out.html"
    alias = tmp_path / "alias.html"
    exists = bool(seed & 1)
    original = text(seed).encode("utf-8")
    if exists:
        target.write_bytes(original)
        os.link(target, alias)
    value = text(seed)
    position = seed % (len(value) + 1)
    malformed = value[:position] + chr(0xD800 + seed % 0x800) + value[position:]
    with pytest.raises(UnicodeError):
        atomic_write(target, malformed)
    assert target.exists() == exists
    if exists:
        assert target.read_bytes() == alias.read_bytes() == original
        assert target.stat().st_ino == alias.stat().st_ino
    assert not list(tmp_path.glob(".md2gzh-*"))


@pytest.mark.parametrize("seed", range(1400))
def test_cli_publication_fault_preserves_original_and_reports_operation(seed, tmp_path, monkeypatch, capsys):
    import md2gzh.safeio as module
    real_chmod = os.chmod
    source = tmp_path / "article.md"
    source.write_text("# title\n\n" + escape(text(seed)), encoding="utf-8")
    target = tmp_path / "out.html"
    alias = tmp_path / "alias.html"
    exists = seed % 3 != 0
    original = text(seed + 1).encode("utf-8")
    mode = seed % 512
    if exists:
        target.write_bytes(original)
        target.chmod(mode)
        os.link(target, alias)
    def fail(*args, **kwargs):
        raise OSError("injected publication fault")
    monkeypatch.setattr(module.os, "chmod" if exists and seed & 1 else "replace", fail)
    assert main([str(source), "-o", str(target)]) == 1
    captured = capsys.readouterr()
    assert "injected publication fault" in captured.err
    assert "while writing output" in captured.err
    assert "Traceback" not in captured.err
    assert not captured.out
    assert target.exists() == exists
    if exists:
        assert target.stat().st_mode & 0o777 == mode
        real_chmod(target, 0o600)
        assert target.read_bytes() == alias.read_bytes() == original
        assert target.stat().st_ino == alias.stat().st_ino
    assert not list(tmp_path.glob(".md2gzh-*"))


@pytest.mark.parametrize("seed", range(1400))
def test_markdown_blocks_compose_with_code_tables_lists_and_notes(seed, inspect_html):
    rng = random.Random(0x180205 + seed)
    value = "内容" + "".join(rng.choice("中😀e\u0301xyz") for _ in range(1 + seed % 60))
    url = f"https://example.test/{seed}"
    blocks = [f"# {value}", f"> {value}", f"- {value}\n- {value}",
              f"| left | right |\n| --- | --- |\n| {value} | {value} |",
              f"~~~text\n{value}\t <style>literal</style>\n~~~",
              f"[one]({url}) and [two]({url})"]
    rng.shuffle(blocks)
    document = inspect_html(convert("\n\n".join(blocks), theme=("classic", "minimal", "ink")[seed % 3], footnotes=True))
    assert [n.text for n in document.all("h1")] == [value]
    assert [n.text for n in document.all("td")] == [value, value]
    assert [n.text for n in document.all("code")] == [value + "\t <style>literal</style>\n"]
    assert [n.text for n in document.all("sup")] == ["[1]", "[1]"]
    assert [n.text for n in document.all("li")] == [value, value, url]
    assert not document.all("style")
    assert [n.text for n in document.all("th")] == ["left", "right"]
