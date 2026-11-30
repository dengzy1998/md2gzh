"""Round 13: bounded input reads, theme copying and preview escaping."""
import random

import pytest

from md2gzh.dom import MAX_OUTPUT_BYTES
from md2gzh.safeio import read_bytes
from md2gzh.themes import validate_theme
from md2gzh.transform import wrap_preview


class ReadProbe:
    def __init__(self, stream):
        self.stream = stream
        self.sizes = []

    def fileno(self):
        return self.stream.fileno()

    def read(self, size):
        self.sizes.append(size)
        return self.stream.read(size)

    def __enter__(self):
        return self

    def __exit__(self, *args):
        return self.stream.__exit__(*args)


@pytest.mark.parametrize("seed", range(600))
def test_regular_file_reads_use_small_chunks_and_return_exact_bytes(seed, tmp_path, monkeypatch):
    rng = random.Random(0xA130 + seed)
    data = rng.randbytes(rng.randrange(0, 150_000))
    path = tmp_path / "input.md"
    path.write_bytes(data)
    original_fdopen = __import__("os").fdopen
    probes = []

    def tracked(fd, mode):
        probe = ReadProbe(original_fdopen(fd, mode))
        probes.append(probe)
        return probe

    monkeypatch.setattr("md2gzh.safeio.os.fdopen", tracked)
    assert read_bytes(path, limit=160_000) == data
    assert probes and probes[0].sizes
    assert max(probes[0].sizes) <= 64 * 1024


@pytest.mark.parametrize("seed", range(600))
def test_theme_validation_copies_valid_unicode_mappings(seed):
    rng = random.Random(0xA230 + seed)
    alphabet = "abc中文😀\u0301"
    theme = {
        "p" + "".join(rng.choice(alphabet) for _ in range(seed % 12)):
            "".join(rng.choice(alphabet) for _ in range(seed % 80))
        for _ in range(1 + seed % 6)
    }
    validated = validate_theme(theme)
    assert validated == theme
    assert validated is not theme
    validated["new"] = "changed"
    assert "new" not in theme


@pytest.mark.parametrize("seed", range(600))
def test_preview_escapes_generated_titles_and_accounts_utf8_bytes(seed):
    rng = random.Random(0xA330 + seed)
    alphabet = "A中😀&<>\"'\u0301"
    title = "".join(rng.choice(alphabet) for _ in range(rng.randrange(0, 80)))
    fragment = "<p>" + "中😀" * (seed % 11) + "</p>"
    result = wrap_preview(fragment, title)
    assert "<title>" + __import__("html").escape(title) + "</title>" in result
    assert fragment in result
    assert len(result.encode("utf-8")) <= MAX_OUTPUT_BYTES


@pytest.mark.parametrize("seed", range(300))
def test_preview_rejects_isolated_surrogates_in_both_fields(seed):
    marker = chr(0xD800 + seed % 0x800)
    if seed % 2:
        title, fragment = "valid", "<p>" + marker + "</p>"
    else:
        title, fragment = marker, "<p>valid</p>"
    with pytest.raises(ValueError, match="valid UTF-8"):
        wrap_preview(fragment, title)
