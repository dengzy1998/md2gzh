"""Round 9: short streams and generated article contract checks."""
from html import escape
import random
import pytest
from md2gzh import convert
from md2gzh.safeio import read_stream
from md2gzh.transform import transform_html
from md2gzh.dom import parse_fragment, elements

class ShortStream:
    """A legal blocking stream whose reads stop before the requested length."""
    def __init__(self, value, chunk):
        self.value, self.chunk, self.position = value, chunk, 0
        self.requests = []

    def read(self, size):
        assert size > 0
        self.requests.append(size)
        result = self.value[self.position:self.position + min(size, self.chunk)]
        self.position += len(result)
        return result


@pytest.mark.parametrize("seed", range(100))
def test_short_stream_reads_to_eof_and_preserves_type(seed):
    rng = random.Random(0x9000 + seed)
    text = "".join(rng.choice("中A😀\t\n\u0301\u200d") for _ in range(20 + seed))
    value = text.encode("utf-8") if seed % 2 else text
    stream = ShortStream(value, 1 + seed % 13)
    assert read_stream(stream, len(text.encode("utf-8"))) == value
    assert stream.position == len(value)
    assert all(n <= 65536 for n in stream.requests)


@pytest.mark.parametrize("seed", range(100))
def test_short_stream_cannot_bypass_utf8_byte_budget(seed):
    text = ("中😀A" * (10 + seed))
    value = text if seed % 2 else text.encode("utf-8")
    stream = ShortStream(value, 1 + seed % 11)
    with pytest.raises(ValueError, match="size limit"):
        read_stream(stream, len(text.encode("utf-8")) - 1)


@pytest.mark.parametrize("seed", range(120))
def test_multiple_fences_preserve_code_between_unicode_paragraphs(seed, inspect_html):
    rng = random.Random(0x9800 + seed)
    code = "\t" + "".join(rng.choice("中😀𠀀\u0301\u200d<>&[]!*_ ") for _ in range(40)) + "\n  \n\tend \n"
    source = f"开头{seed}\n\n~~~txt\n{code}~~~\n\n中间{seed}\n\n````\n{code}````\n\n结尾{seed}"
    doc = inspect_html(convert(source, preview=bool(seed % 2), theme=("classic", "minimal", "ink")[seed % 3]))
    assert [node.text for node in doc.all("pre")] == [code, code]
    assert [node.text for node in doc.all("p")] == [f"开头{seed}", f"中间{seed}", f"结尾{seed}"]


@pytest.mark.parametrize("seed", range(120))
def test_nested_raw_html_preserves_attributes_text_and_author_css(seed):
    rng = random.Random(0x9900 + seed)
    text = "".join(rng.choice("中A😀𠀀\u0301\u200d\u00a0<>&\"'") for _ in range(30))
    depth = 1 + seed % 12
    source = '<article class="drop" id="drop">' * depth + f'<p title="{escape(text, quote=True)}" style="color: blue">{escape(text)}</p>' + '</article>' * depth
    tree = parse_fragment(transform_html(source, {"body": "color: black", "p": "color: red"}))
    nodes = list(elements(tree))
    p = next(n for n in nodes if n.tag == "p")
    assert p.children == [text] and p.attrs["title"] == text
    assert p.attrs["style"] == "color: red; color: blue;"
    assert all("class" not in n.attrs and "id" not in n.attrs for n in nodes)
    assert sum(n.tag == "article" for n in nodes) == depth


@pytest.mark.parametrize("seed", range(40))
def test_unicode_urls_deduplicate_after_whitespace_normalization(seed, inspect_html):
    url = f"https://example.test/中😀/{seed}?x=1&y=2#片段"
    source = f'<p><a href=" {escape(url)} ">甲</a> <a href="{escape(url)}">乙</a> <a href="#local">丙</a></p>'
    doc = inspect_html(convert(source, footnotes=True))
    assert [n.text for n in doc.all("sup")] == ["[1]", "[1]"]
    assert [n.text for n in doc.all("li")] == [url]
    assert [n.attrs["href"] for n in doc.all("a")] == ["#local"]
