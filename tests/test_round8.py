"""Round-8 semantic HTML, link graph and verbatim fenced-code fuzzing."""

from html import escape
import random

import pytest

from md2gzh import convert
from md2gzh.dom import parse_fragment, serialize
from md2gzh.transform import transform_html


@pytest.mark.parametrize("seed", range(100))
def test_escaped_unicode_text_and_attributes_round_trip_semantically(seed):
    rng = random.Random(0x8700 + seed)
    text = "".join(rng.choice("中A😀𠀀\U000323b0<>&\"'\u0301\u200d\u00a0\u2028") for _ in range(80))
    tree = parse_fragment(f'<p title="{escape(text, quote=True)}">{escape(text)}</p>')
    node = tree.children[0]
    assert node.attrs["title"] == text
    assert "".join(node.children) == text
    reparsed = parse_fragment(serialize(tree))
    assert reparsed == tree


@pytest.mark.parametrize("seed", range(100))
def test_generated_link_graph_matches_first_occurrence_numbering(seed, inspect_html):
    rng = random.Random(0x8800 + seed)
    urls = [f"https://example.test/{i}?q=中&n={seed}" for i in range(6)]
    expected, references, parts = [], [], []
    for i in range(20):
        url = rng.choice(urls)
        kind = rng.choice(["text", "image", "local"])
        if kind == "image":
            parts.append(f'<a href="{escape(url)}"><img src="p.png" alt="图{i}"></a>')
        elif kind == "local":
            parts.append(f'<a href="#n{i}">local</a>')
        else:
            if url not in expected:
                expected.append(url)
            references.append(f"[{expected.index(url) + 1}]")
            parts.append(f'<a href=" {escape(url)} "><strong>字{i}</strong></a>')
    doc = inspect_html(convert("\n\n".join(parts), footnotes=True))
    assert [node.text for node in doc.all("sup")] == references
    assert [node.text for node in doc.all("li")] == expected
    assert len(doc.all("a")) == 20 - len(references)
    assert len(doc.all("span")) == sum("<img" in p for p in parts)


@pytest.mark.parametrize("seed", range(100))
def test_fenced_code_whitespace_and_markup_are_verbatim(seed, inspect_html):
    rng = random.Random(0x8900 + seed)
    lines = ["\t" + "".join(rng.choice("中A😀 <>&\"'\\*_[]!\t") for _ in range(30)),
             "  ", "", "\tend  "]
    code = "\n".join(lines) + "\n"
    fence = "~~~" if seed % 2 else "````"
    source = f"Before\n\n{fence}txt\n{code}{fence}\n\nAfter"
    doc = inspect_html(convert(source, theme=("classic", "minimal", "ink")[seed % 3]))
    assert [node.text for node in doc.all("pre")] == [code]
    assert [node.text for node in doc.all("p")] == ["Before", "After"]
    assert not doc.all("img") and not doc.all("a")


@pytest.mark.parametrize("seed", range(50))
def test_style_cleanup_does_not_change_neighboring_raw_text(seed):
    text = f"中😀{seed}&<>"
    source = f'<article class="gone" id="gone"><style>.x{{color:red}}</style><p data-n="{seed}">{escape(text)}</p></article>'
    rendered = transform_html(source, {"body": "color: black;", "p": "color: red;"})
    tree = parse_fragment(rendered)
    root = tree.children[0]
    article = root.children[0]
    assert article.attrs == {}
    paragraph = article.children[0]
    assert paragraph.tag == "p" and paragraph.attrs["data-n"] == str(seed)
    assert "".join(paragraph.children) == text
    assert paragraph.attrs["style"] == "color: red;"
