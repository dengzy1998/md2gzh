"""Test setup: exercise the src tree directly, without installing the project."""

from dataclasses import dataclass, field
from html.parser import HTMLParser
from pathlib import Path
import sys
from typing import Dict, List, Optional

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))


@dataclass
class HtmlNode:
    """Independent HTML inspection helper, intentionally not the production DOM."""

    tag: str
    attrs: Dict[str, Optional[str]] = field(default_factory=dict)
    children: List["HtmlNode"] = field(default_factory=list)
    data: str = ""

    @property
    def text(self):
        return self.data + "".join(child.text for child in self.children)

    def all(self, tag):
        matches = [self] if self.tag == tag else []
        for child in self.children:
            matches.extend(child.all(tag))
        return matches


class HtmlInspector(HTMLParser):
    def __init__(self, html):
        super().__init__(convert_charrefs=True)
        self.root = HtmlNode("root")
        self.stack = [self.root]
        self.feed(html)
        self.close()

    def handle_starttag(self, tag, attrs):
        node = HtmlNode(tag, dict(attrs))
        self.stack[-1].children.append(node)
        if tag not in {"img", "br", "hr", "meta", "link", "input", "wbr", "source", "col", "area", "base", "embed", "param", "track"}:
            self.stack.append(node)

    def handle_startendtag(self, tag, attrs):
        self.handle_starttag(tag, attrs)
        self.handle_endtag(tag)

    def handle_endtag(self, tag):
        for index in range(len(self.stack) - 1, 0, -1):
            if self.stack[index].tag == tag:
                del self.stack[index:]
                break

    def handle_data(self, data):
        self.stack[-1].children.append(HtmlNode("text", data=data))


@pytest.fixture
def inspect_html():
    return lambda html: HtmlInspector(html).root


@pytest.fixture
def rich_source():
    return """# 文章标题

## 二级标题

### 三级标题

#### 四级标题

一段 **强调**、*斜体* 和 `inline code`，附带 [链接](https://example.com)。

> 引用内容

- 无序列表
- 第二项

1. 有序列表
2. 第二项

---

![图片说明](https://example.com/image.png)

| 名称 | 值 |
| --- | --- |
| 甲 | 42 |

```html
<div class="example">你好 & hello</div>
```
"""
