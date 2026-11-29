# Document conversion reliability — backlog 162

Reviewed locally on 2026-11-29 UTC. The checkout starts at `c488185`
(round 11), with 3,814 existing tests; the request's round-10 count of 2,574
predates that work. Existing round-11 changes and tests are preserved.

## Changes and regression evidence

Added 12 UTF-8 Markdown documents in `tests/corpus/`, with hand-authored
structural expectations in `contracts.json`. They cover all six ATX heading
levels and setext headings, fenced and indented code, aligned tables, reference
links, image references, unresolved references, BOM/Unicode text, nested lists,
trusted author HTML, line breaks, and a mixed article.

`tests/test_reliability.py` adds **61 regression cases**:

- 12 semantic contracts checked with the independent test HTML parser.
- 24 CRLF/CR equivalence cases, including fenced-code whitespace.
- 12 CLI/library parity cases with preview and link endnotes enabled.
- Six targeted cases for reference-link number reuse, linked images, table
  alignment, literal Markdown inside code, unclosed fences, and missing local
  images without filesystem reads.
- Seven diagnostic cases spanning missing files, invalid UTF-8, conversion
  complexity limits, invalid theme files/options, output failures, and stdin.

CLI operational errors now retain the underlying reason and append the input
identity and operation (option validation, theme loading, Markdown reading or
conversion, stdout writing, or destination writing). Exit codes remain 0 for
success, 1 for operational failures, and 2 for argparse usage errors. The seven
new diagnostic cases fail against the original CLI and pass with this change;
the baseline reproduction loads the original module without editing production
files. Library exception types and signatures are unchanged.

No additional rendering defect was reproduced by this corpus. The production
change improves CLI failure context; it does not change successful HTML.

## Supported behavior

- Headings retain their levels and text; setext headings work. Inline styles
  replace class/id styling in the resulting article.
- Top-level fenced code preserves tabs, trailing spaces and blank code lines;
  HTML metacharacters and Markdown-looking content remain literal. Indented
  code and inline code follow Python-Markdown normalization rules.
- Tables support left/right/center alignment, escaped pipes and inline content,
  including links and images. Alignment survives theme styling.
- Inline/reference links preserve decoded URL text and titles. Optional endnotes
  reuse numbers for equal trimmed external URLs in encounter order; local
  fragments and relative links remain anchors. Links containing images remain
  clickable instead of becoming endnotes.
- Inline/reference images preserve source, alt and title attributes. Nonempty
  alt text gets an escaped caption. Empty alt text produces no caption. Relative,
  Unicode and nonexistent image paths remain references without reads or uploads.
- BOM, Unicode and normal Markdown line endings are supported. Unresolved
  references and an unclosed fence follow the underlying Markdown parser's
  literal-text behavior rather than producing a conversion failure.

## Known limitations

The supported extensions are Python-Markdown's `fenced_code`, `tables` and
`sane_lists`, not every GitHub Markdown feature. Fenced blocks do not receive
syntax highlighting; nested fences and language metadata follow Python-Markdown
semantics. There is no generated heading slug/ID, so a preserved `#fragment`
link is not guaranteed to have a matching target. The DOM removes source IDs.

Images are not downloaded, checked, embedded or uploaded; a successful conversion
does not establish that references resolve in WeChat. Captions may repeat text
already supplied by an author. Raw author HTML remains trusted content: class/id
attributes and style elements are removed, but this is **not a sanitizer**;
scripts, event attributes and URL schemes are not security-filtered.

Input/HTML nesting, node count, inline complexity and output-size budgets can
reject large or unusually dense documents. Diagnostics identify the operation
and source but do not map generated-HTML errors back to Markdown line/column
positions. Byte determinism here applies to the installed dependency versions
(Markdown 3.11.4, pytest 9.2.0); future parser releases may change serialization.
No browser or live WeChat rendering was performed.

## Validation and reproduction

All temporary directories used for pytest are inside this project.

```sh
mkdir -p "$PWD/.pytest-tmp-reliability"
../.venv-tools/bin/python -m pytest -q \
  --basetemp="$PWD/.pytest-tmp-reliability/full"
PYTHONHASHSEED=17 ../.venv-tools/bin/python tools/check_corpus.py \
  .pytest-tmp-reliability/run-a
PYTHONHASHSEED=829 ../.venv-tools/bin/python tools/check_corpus.py \
  .pytest-tmp-reliability/run-b
diff -qr .pytest-tmp-reliability/run-a .pytest-tmp-reliability/run-b
```

Full suite: **3,875 passed in 30.13 seconds**, no skips or failures, an increase
of 61 over the actual checkout baseline. Focused new suite: **61 passed**.
Baseline diagnostic reproduction: **seven expected failures**, 54 deselected.
Logs are retained in the ignored `.pytest-tmp-reliability/` directory.

Two independent processes rendered all 12 fixtures with three themes, endnotes
on/off and preview on/off: **144 HTML files per run**. The recursive byte
comparison passed. Both SHA-256 manifests have digest
`4cf59d6c6ba485eadb8c4cbed520a6dd13405fc4aa490251ac96602e316912e3`.
`tools/check_corpus.py` retains the repeatable renderer and per-output checksums.

Secret scan covers all tracked and nonignored candidate files plus all reachable
historical Git blobs, using offline credential patterns and high-entropy token
review. No credential findings remain. Two exact public GitHub advisory URL
paths in the existing round-4 report are reviewed entropy exceptions; the
scanner permits only their exact SHA-256 values. Hexadecimal checksums are
excluded from the entropy heuristic. This is a local heuristic scan, not live
credential validation. The scanner and JSON evidence remain under
`.pytest-tmp-reliability/`. `git diff --check` also passes.

## Publication

Only a normal commit/push to the existing public origin is authorized after
local gates pass. No submissions or deployments are part of this work.
Publication outcome is recorded below after the Git operation is attempted.

Git staging failed with `Unable to create .../.git/index.lock: Read-only file
system`. The sandbox's read-only `.git` mount prevents committing. All verified
changes remain in the working tree; no commit was created and no push attempted.
No retry or sandbox workaround was performed.
