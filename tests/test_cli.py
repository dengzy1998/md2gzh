"""CLI file handling, options, UTF-8, subprocess entry point, and friendly errors."""

import io
import json
import os
from pathlib import Path
import subprocess
import sys

import pytest

from md2gzh import __version__
from md2gzh.cli import main


@pytest.fixture
def article(tmp_path):
    path = tmp_path / "文章.md"
    path.write_text("# 你好，世界！\n\n[链接](https://example.com)", encoding="utf-8")
    return path


def test_file_to_file_default_naming(article, capsys):
    assert main([str(article)]) == 0
    output = article.with_suffix(".html").read_text(encoding="utf-8")
    assert "你好，世界！" in output
    assert output.startswith("<section")
    assert capsys.readouterr().out == ""


def test_default_output_next_to_input_not_working_directory(article, monkeypatch, tmp_path):
    elsewhere = tmp_path / "elsewhere"
    elsewhere.mkdir()
    monkeypatch.chdir(elsewhere)
    assert main([str(article)]) == 0
    assert article.with_suffix(".html").exists()
    assert not (elsewhere / "文章.html").exists()


def test_explicit_output_path(article, tmp_path):
    output = tmp_path / "custom.html"
    assert main([str(article), "-o", str(output)]) == 0
    assert "你好，世界！" in output.read_text(encoding="utf-8")
    assert not article.with_suffix(".html").exists()


def test_long_output_flag(article, tmp_path):
    output = tmp_path / "custom.html"
    assert main([str(article), "--output", str(output)]) == 0
    assert output.exists()


def test_stdout_does_not_create_output_file(article, capsys):
    assert main([str(article), "--stdout"]) == 0
    captured = capsys.readouterr()
    assert "你好，世界！" in captured.out
    assert captured.err == ""
    assert not article.with_suffix(".html").exists()


def test_stdin_defaults_to_stdout(monkeypatch, capsys):
    monkeypatch.setattr(sys, "stdin", io.StringIO("# 标题\n\n来自标准输入。"))
    assert main(["-"]) == 0
    assert "来自标准输入。" in capsys.readouterr().out


def test_stdin_with_stdout_flag(monkeypatch, capsys):
    monkeypatch.setattr(sys, "stdin", io.StringIO("stdin text"))
    assert main(["-", "--stdout"]) == 0
    assert "stdin text" in capsys.readouterr().out


def test_stdin_with_output_file(monkeypatch, tmp_path, capsys):
    monkeypatch.setattr(sys, "stdin", io.StringIO("来自标准输入。"))
    output = tmp_path / "stdin.html"
    assert main(["-", "-o", str(output)]) == 0
    assert "来自标准输入。" in output.read_text(encoding="utf-8")
    assert not capsys.readouterr().out


def test_missing_input_file_friendly_error(tmp_path, capsys):
    assert main([str(tmp_path / "absent.md")]) == 1
    captured = capsys.readouterr()
    assert captured.err.startswith("md2gzh: ")
    assert "absent.md" in captured.err
    assert "Traceback" not in captured.err
    assert not captured.out


def test_directory_as_input_friendly_error(tmp_path, capsys):
    assert main([str(tmp_path)]) == 1
    assert capsys.readouterr().err.startswith("md2gzh: ")


def test_invalid_utf8_file_friendly_error(tmp_path, capsys):
    path = tmp_path / "invalid.md"
    path.write_bytes(b"\xff\xfe\x80")
    assert main([str(path)]) == 1
    assert capsys.readouterr().err.startswith("md2gzh: ")


def test_output_write_failure_friendly_error(article, tmp_path, capsys):
    assert main([str(article), "-o", str(tmp_path / "absent" / "out.html")]) == 1
    assert capsys.readouterr().err.startswith("md2gzh: ")


def test_input_is_never_overwritten(article, capsys):
    before = article.read_bytes()
    assert main([str(article), "-o", str(article)]) == 1
    assert "output path must differ" in capsys.readouterr().err
    assert article.read_bytes() == before


def test_invalid_theme_is_friendly_and_lists_names(article, capsys):
    assert main([str(article), "--theme", "nope"]) == 1
    err = capsys.readouterr().err
    assert err.startswith("md2gzh: ")
    assert "classic, minimal, ink" in err
    assert "Traceback" not in err


def test_invalid_theme_validated_before_reading_stdin(monkeypatch, capsys):
    class NoRead:
        def read(self):
            raise AssertionError("should validate theme before reading stdin")
    monkeypatch.setattr(sys, "stdin", NoRead())
    assert main(["-", "--theme", "missing"]) == 1
    assert capsys.readouterr().err.startswith("md2gzh: ")


def test_cli_theme_selection(article, capsys):
    assert main([str(article), "--stdout", "--theme", "minimal"]) == 0
    assert "font-size: 14px" in capsys.readouterr().out


def test_theme_file_overrides_one_key_keeps_selected_theme(article, tmp_path, capsys, inspect_html):
    path = tmp_path / "theme.json"
    path.write_text(json.dumps({"h1": "color: purple;"}), encoding="utf-8")
    assert main([str(article), "--stdout", "--theme", "ink", "--theme-file", str(path)]) == 0
    doc = inspect_html(capsys.readouterr().out)
    assert doc.all("h1")[0].attrs["style"] == "color: purple;"
    assert "line-height: 2" in doc.all("p")[0].attrs["style"]
    assert "#b03a2e" in doc.all("a")[0].attrs["style"]


@pytest.mark.parametrize("content", ["{invalid", "[]", "null", '"text"', '{"p": 123}', '{"p": null}'])
def test_invalid_theme_json_is_friendly(article, tmp_path, content, capsys):
    path = tmp_path / "invalid.json"
    path.write_text(content, encoding="utf-8")
    assert main([str(article), "--theme-file", str(path)]) == 1
    err = capsys.readouterr().err
    assert err.startswith("md2gzh: cannot load theme file")
    assert "Traceback" not in err
    assert not article.with_suffix(".html").exists()


def test_missing_theme_file_is_friendly(article, tmp_path, capsys):
    assert main([str(article), "--theme-file", str(tmp_path / "missing.json")]) == 1
    assert "cannot load theme file" in capsys.readouterr().err


def test_invalid_theme_file_encoding_is_friendly(article, tmp_path, capsys):
    path = tmp_path / "invalid.json"
    path.write_bytes(b"\xff")
    assert main([str(article), "--theme-file", str(path)]) == 1
    assert "cannot load theme file" in capsys.readouterr().err


def test_cli_footnotes(article, capsys, inspect_html):
    assert main([str(article), "--stdout", "--footnotes"]) == 0
    doc = inspect_html(capsys.readouterr().out)
    assert doc.all("sup")[0].text == "[1]"
    assert doc.all("li")[0].text == "https://example.com"


def test_cli_preview(article, capsys):
    assert main([str(article), "--stdout", "--preview"]) == 0
    html = capsys.readouterr().out
    assert html.startswith("<!doctype html>")
    assert "max-width: 375px" in html
    assert "<style" not in html
    assert " class=" not in html
    assert " id=" not in html


@pytest.mark.parametrize("argv", [[], ["--unknown"], ["-", "--stdout", "-o", "out.html"]])
def test_argparse_usage_errors_exit_two(argv, capsys):
    with pytest.raises(SystemExit) as exc:
        main(argv)
    assert exc.value.code == 2
    assert "usage: md2gzh" in capsys.readouterr().err


def test_help_lists_options(capsys):
    with pytest.raises(SystemExit) as exc:
        main(["--help"])
    assert exc.value.code == 0
    help_text = capsys.readouterr().out
    for flag in ("--theme", "--theme-file", "--footnotes", "--preview", "--stdout"):
        assert flag in help_text


def test_version(capsys):
    with pytest.raises(SystemExit) as exc:
        main(["--version"])
    assert exc.value.code == 0
    assert capsys.readouterr().out.strip() == f"md2gzh {__version__}"


def test_python_module_entrypoint_subprocess():
    env = os.environ.copy()
    env["PYTHONPATH"] = str(Path(__file__).resolve().parents[1] / "src")
    result = subprocess.run([sys.executable, "-m", "md2gzh", "-", "--footnotes"], input="你好 [站点](https://example.com)", text=True, encoding="utf-8", capture_output=True, env=env, check=False)
    assert result.returncode == 0
    assert "你好" in result.stdout
    assert "链接 / Links" in result.stdout
    assert result.stderr == ""


def test_subprocess_missing_file_exits_one(tmp_path):
    env = os.environ.copy()
    env["PYTHONPATH"] = str(Path(__file__).resolve().parents[1] / "src")
    result = subprocess.run([sys.executable, "-m", "md2gzh", str(tmp_path / "missing.md")], text=True, capture_output=True, env=env, check=False)
    assert result.returncode == 1
    assert result.stderr.startswith("md2gzh: ")
    assert "Traceback" not in result.stderr
