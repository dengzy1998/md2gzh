"""Round 14: incremental HTML, link graphs, code and exact resource budgets."""

from html import escape
import random

import pytest

from md2gzh import convert
from md2gzh.dom import FragmentParser, parse_fragment, serialize
from md2gzh.safeio import read_bytes
from md2gzh.transform import transform_html, wrap_preview


@pytest.mark.parametrize("seed", range(500))
def test_fragment_serialization_is_independent_of_entity_and_tag_chunk_boundaries(seed):
    rng = random.Random(0xA140 + seed)
    value = "".join(rng.choice("中𠀀😀e\u0301\u200d&<>\"' ") for _ in range(40))
    source = f'<p id="gone" data-text="{escape(value, quote=True)}">{escape(value)}</p><!-- comment -->'
    parser = FragmentParser()
    position = 0
    while position < len(source):
        size = rng.randrange(1, 12)
        parser.feed(source[position:position + size])
        position += size
    parser.close()
    assert serialize(parser.root) == serialize(parse_fragment(source))
    assert ' id=' not in serialize(parser.root)


@pytest.mark.parametrize("seed", range(500))
def test_mixed_link_graph_numbers_only_external_non_image_links(seed, inspect_html):
    rng = random.Random(0xA240 + seed)
    urls = [f"https://例え.test/{seed}?q=a&b=字", "mailto:user@example.test", "//example.test/x", "#local", "../relative"]
    chosen = [rng.choice(urls) for _ in range(15)]
    numbers, expected_sup, notes, source = {}, [], [], []
    for index, url in enumerate(chosen):
        image = index % 4 == 0
        label = f"label-{index}-字😀"
        content = f'<img src="image.png" alt="{label}">' if image else label
        source.append(f'<a href=" {escape(url, quote=True)} ">{content}</a>')
        if not image and url in urls[:3]:
            if url not in numbers:
                numbers[url] = len(numbers) + 1
                notes.append(url)
            expected_sup.append(f"[{numbers[url]}]")
    doc = inspect_html(transform_html(" ".join(source), {}, footnotes=True))
    assert [n.text for n in doc.all("sup")] == expected_sup
    assert [n.text for n in doc.all("li")] == notes
    assert len(doc.all("img")) == 4
    assert len(doc.all("a")) == sum(index % 4 == 0 or url not in urls[:3] for index, url in enumerate(chosen))


@pytest.mark.parametrize("seed", range(400))
def test_fenced_code_and_prose_normalization_keep_separate_whitespace_contracts(seed, inspect_html):
    rng = random.Random(0xA340 + seed)
    fence = ("`", "~")[seed % 2] * (3 + seed % 5)
    body = "\t" + "".join(rng.choice("中𠀀😀e\u0301\u200d<>& \t") for _ in range(50)) + "\n   \n\tend\n"
    newline = ("\n", "\r\n", "\r")[seed % 3]
    source = (f"before {seed}\n\n{fence}text\n{body}{fence}\n\nafter {seed}").replace("\n", newline)
    doc = inspect_html(convert(source, theme=("classic", "minimal", "ink")[seed % 3]))
    assert [n.text for n in doc.all("code")] == [body]
    assert [n.text for n in doc.all("p")] == [f"before {seed}", f"after {seed}"]


@pytest.mark.parametrize("seed", range(300))
def test_preview_budget_accepts_exact_escaped_utf8_size_and_rejects_one_byte_less(seed, monkeypatch):
    import md2gzh.transform as module
    rng = random.Random(0xA440 + seed)
    title = "".join(rng.choice("中😀&<>\"'e\u0301") for _ in range(1 + seed % 40))
    fragment = "<section>" + "字😀" * (seed % 30) + "</section>"
    expected = wrap_preview(fragment, title)
    size = len(expected.encode("utf-8"))
    monkeypatch.setattr(module, "MAX_OUTPUT_BYTES", size)
    assert wrap_preview(fragment, title) == expected
    monkeypatch.setattr(module, "MAX_OUTPUT_BYTES", size - 1)
    with pytest.raises(ValueError, match="size limit"):
        wrap_preview(fragment, title)


@pytest.mark.parametrize("seed", range(300))
def test_file_growth_after_stat_cannot_bypass_input_budget(seed, tmp_path, monkeypatch):
    import md2gzh.safeio as module
    path = tmp_path / "growing.md"
    path.write_bytes(b"tiny")
    original = module.os.fstat
    limit = 5 + seed % 60
    def grow(fd):
        info = original(fd)
        path.write_bytes(b"x" * (limit + 1))
        return info
    monkeypatch.setattr(module.os, "fstat", grow)
    with pytest.raises(ValueError, match="size limit"):
        read_bytes(path, limit=limit)


@pytest.mark.parametrize("seed", range(300))
def test_style_cleanup_preserves_rawtext_and_escaped_code_content(seed, inspect_html):
    value = f'字😀-{seed}-<style>literal</style> class="kept in text" id="text" & e\u0301'
    script = f'window.value = "{seed}&<>";'
    source = (f'<style>.gone{{color:red}}</style><div class="gone" id="gone">'
              f'<pre><code>{escape(value)}</code></pre><script>{script}</script>'
              '<span style="color:blue" data-kept="yes">tail</span></div>')
    output = transform_html(source, {"code": "color:red", "span": "font-weight:bold"})
    doc = inspect_html(output)
    assert not doc.all("style")
    assert [n.text for n in doc.all("code")] == [value]
    assert script in output
    assert doc.all("span")[0].attrs["style"] == "font-weight:bold; color:blue;"
    assert doc.all("span")[0].attrs["data-kept"] == "yes"
    assert ' class="gone"' not in output and ' id="gone"' not in output
