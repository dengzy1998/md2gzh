# Adversarial review — round 11 (backlog 150)

Reviewed 2026-11-28 UTC, resume #2. Fuzzing round 8, Unicode edge cases
round 7, API stability round 7, performance profiling round 7, dependency
updates audit round 6. Work and scratch writes were performed inside this project.

## Findings and review chains

The saved session left explicit UTF-8 error normalization for Markdown/HTML.
Keep the clearer UTF-8 diagnostics for isolated Python surrogates, but restore
the original character-count guard before encoding: the partial change had
removed this short circuit and allocated an encoded copy even for obviously
oversized input. **96** focused guard-order cases failed against that partial
implementation; after correction, all 1,148 then-current round-11 cases passed.
Both Markdown and HTML retain independent UTF-8 byte limits for multibyte text.

Fresh review found the same allocation flaw in the round-10 theme validator:
it encoded every key/value and summed the full mapping before checking its
256 KiB budget. The validator now checks each entry's minimum byte size before
encoding, counts exact UTF-8 bytes, and stops immediately when the aggregate
budget is exceeded. **60** new regressions failed before that fix and now pass.
The intermediate focused run passed all **1,208** cases. The first full run
then found **two compatibility failures / 3,780 passes**: the saved plain
ValueError wrapper broke callers catching UnicodeError. Preserve the original
UnicodeEncodeError subclass (also a ValueError), including encoding, original
input and start/end metadata, while improving its reason text. All existing
round-6 tests were retained. Another 32 regressions now cover eight high/low
surrogates across convert, render_markdown, parse_fragment and transform_html.
The original failed full log is preserved as exception-compatibility-red.log.
The strengthened compatibility/focused run passed before the final full rerun.
`tools/round11-budget-probe.json` compares the round-10 and current validator on
a preallocated 1 MiB plain-string theme: traced peak temporary allocations fell
from 1,049,612 bytes to 504 bytes. This is descriptive Python allocation evidence,
not a native-memory measurement or timing threshold.

The new generated HTML cases verify stable canonical recovery and independently
inspect removed class/id/style data. Unicode endnote cases check exact URL text,
number reuse and preservation of local anchors. The documented trusted-author
HTML contract is retained, including event/script attributes; no sanitizer
behavior was invented. README resource/error semantics and the security-review
pointer were polished. No additional URL, raw-HTML, code-whitespace or CLI
production defect was reproduced.

## Tests and reproduction

Round-10 baseline: **2,574 passed**. Final full suite: **3,814 passed in
42.13s**; **1,240 added (+48.17%)**, no failures,
errors or skips. The 1,240 added cases comprise 788 saved URL/theme/preview/DOM/code/API/error
checks, 96 early Markdown/HTML allocation guards, 96 independent multibyte byte
limits, 120 seeded malformed-HTML canonicalization probes, 48 exact Unicode URL
endnote/deduplication checks, 60 theme allocation/aggregate-budget regressions,
and 32 exception-class/encoding/position compatibility checks.

```sh
mkdir -p "$PWD/.pytest-tmp-round11"
../.venv-tools/bin/python -m pytest -q --basetemp="$PWD/.pytest-tmp-round11/final"
```

The parent directory must exist. Full and focused logs, including reproduced
failures, are retained under the ignored project-local `.pytest-tmp-round11/`.
`tools/round11-validation.json` records counts and gates; tests use deterministic
seeds and structural/independent oracles rather than wall-time assertions.

## API stability and dependency audit

AST comparison against `e131f61` confirmed
**26 unchanged public signatures and annotated fields**,
including defaults and return annotations. Existing public exports, fresh
wheel imports outside the source tree and CLI help passed. No required
dependency or public signature was changed. See `tools/round11-audit.json`
and `tools/round11-package.json`.

The installed shared environment has fontTools 4.69.1,
Brotli 1.2.1, Markdown 3.11.4,
OpenCC 0.1.7 and pytest 9.2.0.
`pip check` passed. Declared requirements/floors and the earlier local advisory
evidence were reviewed; no update was justified by available local evidence.
Fresh official PyPI release/vulnerability and GitHub advisory requests were
attempted and blocked (`Operation not permitted`). **Current upstream release
and advisory status remains unverified.** This is a local compatibility audit,
not a completed online vulnerability audit.

## Performance profiling

Fresh evidence: `tools/round11-benchmark.json`. Each workload has one warmup,
three unprofiled samples, a separate cProfile run and a separate tracemalloc run.
Python peaks exclude native allocations. Shared-host timings are descriptive.

| Workload | Size | Median seconds | Python peak MiB |
| --- | ---: | ---: | ---: |
| Markdown paragraphs | 2,000 | 0.9591 | 4.827 |
| deduplicated link endnotes | 2,000 | 0.8375 | 5.098 |
| Markdown paragraphs | 4,000 | 1.4726 | 9.613 |
| deduplicated link endnotes | 4,000 | 1.6661 | 10.058 |

Paragraph rendering and repeated-link endnotes were profiled at 2,000 and
4,000 blocks. Profiles remain concentrated in Python-Markdown processing and
DOM transformation, with allocation growth tracked separately from wall time.
The benchmark's larger node-count-budget assertion passed. The separate theme
allocation probe provides direct before/after evidence for the new budget fix;
no speculative parser rewrite or timing assertion was added.

## Publication gates

The final full suite, offline wheel build/import/CLI smoke tests, `pip check`,
API comparison and `git diff --check` passed. Candidate files and all reachable
Git blobs are scanned with the existing reviewed credential-pattern and entropy
rules before committing, then scanned again after the commit. Gate/push evidence
is stored in `.pytest-tmp-round11/secret-scan-*.json` and
`.pytest-tmp-round11/result.json` (local ignored files).

Only the existing `https://github.com/dengzy1998/md2gzh.git` origin on `main`
is eligible, using the user's already-public repository authorization. Live
visibility lookup was attempted but blocked. No repository creation or visibility
change occurs. A normal push is attempted only after every local gate passes;
network failure leaves the verified commit local. No force push or proxy bypass.
