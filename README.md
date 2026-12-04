# md2gzh

写完粘贴，不再排版一小时。把 Markdown 一键转为适合微信公众号粘贴的 HTML：本地、免费、无插件、无需登录。

Markdown in, 公众号-ready HTML out — local, free, no plugin, no login. 写完粘贴，不再排版一小时。

## 为什么做这个工具 / Why

文章写好了，粘贴进公众号却丢了标题、代码和引用格式；为了基础排版，又要考虑壹伴式工具的付费功能。浏览器插件还可能带来账号和权限方面的顾虑。

md2gzh 只做一件事：在你的电脑上，把 Markdown 转成带行内样式的 HTML。文件自己保存，内容自己粘贴，发布由你操作。没有账号、插件、上传或自动发布流程。

Pasting often breaks formatting, basic features in plugin-based editors can sit behind paywalls, and browser extensions raise account-access concerns. md2gzh generates a local HTML file with inline styles; you control the paste and publishing steps.

## 安装 / Install

需要 Python 3.9 或更新版本。唯一运行时依赖是 [Python-Markdown](https://python-markdown.github.io/)。Python 3.11+ 使用 3.11.4+；Python 3.10 使用 3.10.3+，Python 3.9 使用 3.9.x。单段落超过 512 个方括号，或方括号扫描估算超过预算时，会在转换前拒绝。

```sh
pip install md2gzh
```

从源码安装 / Install from a source checkout:

```sh
python -m pip install .
```

安装后可使用 `md2gzh`，也可以使用 `python -m md2gzh`。

## 快速开始 / Quickstart

```sh
md2gzh article.md
```

1. 用 Markdown 写文章，运行上面的命令；同目录会生成 `article.html`。
2. 用浏览器打开 `article.html`，选中并复制**渲染后的文章内容**。
3. 粘贴到微信公众号编辑器，检查图片、代码和版面，再自行发布。

Write Markdown, run the command, then open the HTML in a browser and copy the rendered article into the 公众号 editor. Copy rendered content, rather than the HTML source. Always review the paste in your editor before publishing.

```sh
# 自定义输出文件 / Choose an output file
md2gzh article.md -o ready.html

# 纯标准输出，方便管道处理 / Standard output
md2gzh article.md --stdout

# 标准输入默认输出到 stdout，也可以用 -o 保存
cat article.md | md2gzh - --footnotes
cat article.md | md2gzh - -o ready.html

# 手机宽度预览；默认输出则是可粘贴的 HTML 片段
md2gzh article.md --preview -o preview.html

# 组合主题与链接尾注 / Combine a theme and endnotes
md2gzh article.md --theme ink --footnotes

md2gzh --help
```

`--preview` 生成完整页面，含 doctype、UTF-8 声明、viewport 和最大宽度 375px 的容器。它仅用于本地预览，不会启动浏览器或服务器。默认生成带一个外层 `<section>` 的 HTML 片段。

Input and output files use UTF-8. `--stdout` and `-o` are mutually exclusive. Operational errors print `md2gzh: <message>` to stderr and exit 1; invalid command syntax exits 2. The input file cannot be used as its own output. Python 3.11+ uses Markdown 3.11.4+; Python 3.10 and 3.9 use their compatible upstream lines. On all runtimes, paragraphs exceeding 512 square brackets or the bracket-scan work budget are rejected before conversion to bound malformed-input parsing work.

## 主题 / Themes

| 主题 | 风格 | 正文与强调 |
| --- | --- | --- |
| `classic`（默认） | 衬线友好、克制的绿色 | 15px，1.8 行高，`#1a7f37` 强调色 |
| `minimal` | 无衬线、中性灰、更紧凑 | 14px，1.65 行高，深灰标题 |
| `ink` | 水墨、暖纸色、舒展留白 | 16px，2 倍行高，`#b03a2e` 红色强调 |

Theme dictionaries live in `src/md2gzh/themes.py`. Every value is a CSS declaration string applied inline.

创建 `theme.json`，只写要修改的键 / Create a JSON object with the keys you want to replace:

```json
{
  "body": "font-family: sans-serif; font-size: 16px; line-height: 1.9; color: #333333;",
  "h2": "font-size: 22px; color: #285b8f; margin: 1.2em 0 0.6em;",
  "caption": "display: block; font-size: 12px; text-align: center; color: #777777;"
}
```

```sh
md2gzh article.md --theme classic --theme-file theme.json
```

未指定的键沿用选定的内置主题。指定的键会**替换该键的整个 CSS 字符串**，而不是逐个属性合并。

Keys are element names such as `p`, `h1`, `a`, `table`, `th`, `td`, and `pre`. Special keys are `body` for the outer article section, `caption` for generated image captions, and `pre code` for code inside fenced or indented blocks. Extra element names, such as `aside`, can style raw HTML. Arbitrary CSS selectors are not supported. Values must be strings; the JSON root must be an object.

## 链接尾注 / Footnotes

公众号文章中外部链接的使用受到限制，所以常见做法是把链接转换为编号，并在文末列出网址。启用 `--footnotes`：

```markdown
看看 [项目介绍](https://example.com) 和 [文档](https://example.org/docs)。
```

转换后，正文保留链接文字，后面出现上标 `[1]`、`[2]`，文末追加 **链接 / Links** 有序列表和两个完整网址。同一网址重复引用时复用编号，每次转换从 1 开始。

External links become superscript references and a numbered URL list. Anchor links (`#section`), relative links, and linked images remain links. Absolute URLs (including `mailto:`) and protocol-relative URLs (`//example.com`) are treated as external. Images themselves never become references. Without `--footnotes`, links retain their `href` and inline styling. Endnote URLs are plain text, ready for readers to copy. Nested raw HTML
anchors also receive references, with numbers assigned in source traversal
order; this does not repair malformed HTML to match a browser DOM.

## 输出保证 / Guarantees

- **行内样式 / Inline-only styling:** 内置主题的表现属性全部写入 `style` 属性，不依赖样式表。
- **无样式块或样式标识 / No style blocks, classes, or IDs:** 输出片段没有 `<style>` 元素，也没有 `class` 或 `id` 属性，包括原始 HTML 和代码语言标识中的这些属性。
- **图片说明 / Image captions:** 保留 `src` 和 `alt`；非空 `alt` 还会成为图片下方的说明行。图片使用响应式宽度。
- **代码 / Code:** 围栏代码和缩进代码保留空白并转义 HTML；`<pre>` 和行内代码使用各自的行内样式。
- **常用排版 / Article elements:** 标题、段落、强调、引用、列表、分隔线和表格都带行内样式；表格包含边框和单元格内边距。
- **本地处理 / Local processing:** 转换不联网、不下载图片、不登录，也不自动发布。

原始 HTML 会保留，但移除 `<style>` 块和所有元素上的 `class` / `id` 属性。**已有的行内 `style` 会保留并放在主题默认声明之后，让作者设置优先。** 这也意味着原始 HTML 可以改变主题外观。代码示例中的 `class=`、`<style>` 等文字仍会作为转义后的代码内容保留；保证针对的是实际 HTML 元素和属性。

Raw HTML passes through with those formatting cleanups. Existing inline styles are preserved after theme defaults. This is a formatter, not a sanitizer for untrusted HTML: scripts, event handlers, URLs, and other author HTML are not security-filtered. Only convert source you trust. Images must already have usable paths or URLs; local image upload is outside this tool's scope. The destination editor may still alter styles during paste.

Literal STX/ETX control characters in source text remain caller content,
including in fenced code; they are kept separate from Python-Markdown internals.

The Markdown extensions are `fenced_code`, `tables`, and `sane_lists`. `nl2br` and `attr_list` are disabled: soft line breaks stay within paragraphs, and attribute-list syntax does not create attributes. Explicit Markdown hard breaks still work.

## Python API

```python
from md2gzh import convert

html = convert("# 你好\n\n写完粘贴。", theme="classic", footnotes=True)
preview = convert("**预览**", theme="ink", preview=True)
custom = convert("正文", theme_overrides={"p": "line-height: 2; margin: 1em 0;"})
```

`convert()` returns an HTML string. `theme` accepts a built-in name or a mapping extending `classic`; `theme_overrides` replaces individual keys of that resolved theme. A `title` argument sets the escaped preview page title. Each conversion has its own theme copy and footnote numbering.

`theme=None` is invalid: omit `theme` to select `classic`. Invalid theme values
raise `ValueError`; theme dictionaries must map string keys to CSS strings.

## 示例 / Examples

`examples/article.md` 包含中文文章、图片、表格、代码和外链；`examples/theme.json` 展示局部覆盖。

```sh
md2gzh examples/article.md --theme ink --footnotes --preview -o preview.html
```

## 测试 / Testing

<!-- TESTS: 80873 cases -->

Round 22: **80,873 tests**, adding 18,662 seeded malformed markup, Unicode
DOM, parser-marker, and deterministic conversion cases plus two fixed
complexity regressions to round 21 (**+30.00%**). See [REVIEW-ROUND22.md](REVIEW-ROUND22.md) for adversarial
findings and dependency review.

Round 21: **62,209 tests**, adding 14,356 seeded malformed Markdown, DOM,
Unicode, theme-ownership, parser-marker, and preview-title cases to round 20
(**+30.00%**). See [REVIEW-ROUND21.md](REVIEW-ROUND21.md) for findings,
dependency review, and validation scope.

Round 20: **47,853 tests**, adding 11,043 deterministic malformed-input,
Unicode and contract cases to the 36,810-case round-19 baseline
(**+30.00%**). See [REVIEW-ROUND20.md](REVIEW-ROUND20.md) for the
coverage, supply-chain review and validation limits.


Round 19: **36,810 tests**, adding 8,495 seeded malformed Markdown/HTML,
Unicode marker, theme, preview, and link cases to round 18 (**+30.00%**).
The review also raises the build-system floor to patched setuptools releases;
see [REVIEW-ROUND19.md](REVIEW-ROUND19.md) for advisory scope and limitations.

```sh
python -m venv .venv
.venv/bin/python -m pip install -e '.[test]'
mkdir -p .pytest-tmp/round22
.venv/bin/python -m pytest -q --basetemp="$PWD/.pytest-tmp/round22/full"
```

Tests run from the repository root without installing md2gzh; `tests/conftest.py` adds `src` to the Python path. The suite checks every required element in all three themes, fragment guarantees, raw HTML, URL numbering and deduplication, image captions, escaped code and whitespace, Unicode, previews, theme validation, file errors, the CLI entry point, and seeded malformed HTML/Unicode inputs. Round-6 cases add trimmed endnote URLs and clear `ValueError` handling for invalid UTF-8 theme text. Round-7 cases add seeded Markdown/HTML edge inputs and preview title UTF-8/output-size regressions. Python-Markdown is the only runtime dependency. Python 3.11+ uses 3.11.4+, which fixes the repeated unclosed-square-bracket case tracked as CVE-2019-25781; supported Python 3.9 and 3.10 use compatible older lines; all runtimes reject paragraphs exceeding 512 square brackets or the bracket-scan work budget before parsing.

## 路线图 / Roadmap

- 小红书图片卡片：先验证创作者需求 / Xiaohongshu image cards — needs validation.
- 更多主题 / More themes.
- 自定义 CSS 片段 / Custom CSS snippets.

## 许可证 / License

MIT，详见 [LICENSE](LICENSE)。

## Resource limits and safe file output

Markdown files, stdin, and the conversion API accept up to 4 MiB of UTF-8 text.
Invalid UTF-8 Markdown and HTML raise a clear `UnicodeEncodeError` (also a
`UnicodeError` and `ValueError`), including isolated Python surrogates. Character-count guards reject obviously oversized input
before allocating UTF-8 copies. Theme validation also stops as soon as its
aggregate byte budget is exceeded.
Theme files and API theme mappings are limited to 256 KiB. Generated HTML input
to the fragment transformer is limited to 16 MiB, the parser stack to 100
entries, and the tree to 100,000 nodes including text and comments. Each prose
block may contain up to 4,096 inline syntax markers (backslash, backtick,
asterisk, underscore, brackets, exclamation mark, and less-than sign); fenced
code is excluded from this complexity check. Excessive Markdown nesting is
reported as an operational error.

Styling and serialization enforce a 32 MiB article-fragment budget to prevent
large theme rules from multiplying into enormous output. Preview framing and
its escaped title are included in the same 32 MiB final-document budget; preview
titles must be valid UTF-8 text. These limits bound common amplification cases,
not total process memory or execution time.

File inputs and themes must be regular files; file reads reject FIFOs and
devices without blocking. UTF-8 BOMs are accepted. Output is staged beside the
destination and atomically replaced, preserving an existing file on encoding
or write failure. Output symlinks and nonregular files are rejected; replacing
a hardlink leaves the other name unchanged. Existing regular files retain their
ordinary read/write/execute permissions, with special privilege bits cleared.
Use trusted output directories and parent paths. Raw author HTML remains trusted
content as described above; these resource checks do not make the formatter an
HTML sanitizer.

## Round 4 review

See [ROUND4_REVIEW.md](ROUND4_REVIEW.md) for API findings, dependency audit
limits, large-input profiling, and verification evidence.

## Round 5 review and benchmarks

See [ROUND5_REVIEW.md](ROUND5_REVIEW.md) for fixes, API compatibility, dependency
review and performance results. Run `python tools/benchmark.py` from a checkout
to emit JSON with three timing samples, their median, a separate cProfile run,
and a separate tracemalloc peak. Timing is descriptive, with no machine-specific
pass/fail threshold. Python allocation peaks exclude native codec memory.
Round-7 measurements and profile summaries are saved in
[tools/round7-benchmark.json](tools/round7-benchmark.json).

## Round 7 review

See [ROUND7_REVIEW.md](ROUND7_REVIEW.md) for preview-boundary findings,
generated Unicode/HTML probes, API compatibility, performance profiling,
dependency review and final test results.

## Round 8 review

See [ROUND8_REVIEW.md](ROUND8_REVIEW.md) for generated HTML/link-graph checks,
fenced-code preservation, API stability, profiling and dependency review.
The recorded round-8 profiles are in
[tools/round8-benchmark.json](tools/round8-benchmark.json).

## Round 9 review

See [ROUND9_REVIEW.md](ROUND9_REVIEW.md) for fresh parser/stream and Unicode
probes, API stability, performance profiles, dependency-audit limits and
final test results. Run tests with `--basetemp="$PWD/.pytest-tmp-round9/full"`
from this project root. Fresh profiles are in
[tools/round9-benchmark.json](tools/round9-benchmark.json).

## Round 10 review

See [ROUND10_REVIEW.md](ROUND10_REVIEW.md) for the review/fix/re-review chains,
Unicode and generated regression coverage, final suite count, API/dependency
audit limits, and fresh [performance profiles](tools/round10-benchmark.json).


## Round 11 review

See [ROUND11_REVIEW.md](ROUND11_REVIEW.md) for UTF-8 and allocation-order
findings, generated HTML/Unicode/URL regressions, final suite counts, API and
dependency audit limits, and fresh [performance profiles](tools/round11-benchmark.json).

## Round 12 review

See [ROUND12_REVIEW.md](ROUND12_REVIEW.md) for atomic-output permission
preservation, exhaustive mode coverage, final test counts, and publication
gates.

## Round 13 review

See [ROUND13_REVIEW.md](ROUND13_REVIEW.md) for bounded regular-file reads,
Unicode theme and preview probes, API compatibility, fresh performance profiles
and dependency-audit limits.

## Round 14 review

See [REVIEW-ROUND14.md](REVIEW-ROUND14.md) for incremental HTML/entity probes,
mixed link graphs, fenced-code
whitespace checks, exact output budgets, API compatibility, local dependency
review and fresh performance profiles.

## Round 15 review

See [REVIEW-ROUND15.md](REVIEW-ROUND15.md) for fresh seeded malformed-input
and Unicode checks, independent expected-result tests, API stability, large-input
profiles, local dependency audit limits, and final verification results.

For malformed author HTML, cleanup follows the standard-library parser’s
fragment rules rather than a browser’s DOM repair algorithm. Unicode combining
marks, bidi controls, variation sequences and private-use text are not normalized.
Inline styles remain author-controlled; inspect pasted output in your editor.
