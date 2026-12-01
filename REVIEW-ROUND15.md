# Round 15 review — backlog 277, resume #2

## Verified state and findings

Verified round-14 baseline `06083ed` and retained all
surviving tests, README edits and evidence. Fresh full-suite execution included
both existing tests and `tests/test_round15.py` before this resume's changes.

No production defect was reproduced. Malformed author HTML follows the
standard-library fragment parser, rather than browser DOM repair. Source styles
remain author-controlled. The README now states these limits and Unicode
non-normalization. Corrected the corpus receipt to record the actual fresh
hash seeds 1 and 15 (the surviving receipt incorrectly said 1 and 14).

The earlier README review links targeted a missing file; this report completes
those links. Receipt invocation labels now identify the project venv actually
used. Production source, dependency declarations and public exports are byte
identical to round 14. No dependency installation or update was made.

## Tests and fresh fuzzing

**9,815 → 12,815 tests**, **+3,000 (30.57%)**.
Fresh result: `12815 passed in 98.71s (0:01:38)`. Zero failures, errors or skips. The surviving
round-15 cases count toward this expansion; no duplicate test file was created.

| Independent round-15 coverage | Cases |
| --- | ---: |
| Malformed HTML/Markdown determinism and bounds | 600 |
| Nested anchors, numbering and image links | 400 |
| Balanced tree text and attribute round trips | 500 |
| Unicode code, captions and links | 500 |
| Exact HTML node and depth budgets | 300 |
| Author styles, captions and mapping ownership | 400 |
| Independent repeated conversions and previews | 300 |

Fresh resume probes: malformed_html_and_markdown: 2,500.
No unexpected exceptions or invariant failures. Fixed seed base `0x152277`;
font cases use generated local fixtures with byte replacement and truncation.
Unicode cases include supplementary/new CJK, combining marks, emoji, bidi and
joiner controls, private use, noncharacters and Unicode separators. Allowed
resource-limit rejections are distinguished from unexpected exceptions.
Results: [fresh probes](tools/round15-resume-probes.json).
The workspace harness is `.round15-evidence/resume_review.py`.

Run from this repository root with its own installed test environment:

```sh
./.venv/bin/python -m pytest -q
```

No source or test edits followed the green suite, so that run remains the final
code/test verification. See [validation](tools/round15-validation.json) for the
measured summary, baseline, source and test hashes.

## API and local dependency review

The AST comparison against round 14 retained **34
public classes, callables and annotated fields**, including signatures and
defaults. No additions, removals or signature changes. Byte identity of the
production tree additionally covers constants and exports. `pip check` passed
in the project venv. Installed runtime dependency versions satisfy declarations:
fontTools 4.69.1, Brotli 1.2.1, Markdown 3.11.4 and optional OpenCC 0.1.7 where
applicable. Retained the declared dependency floors: no reproduced local conflict
or dependency defect justified an update. Network installs and upstream freshness
checks were outside the local-only scope; this is not a current advisory audit.
Only Python 3.12.3 and installed dependencies were exercised; Python 3.9/minimum
version matrices and isolated package builds were not run. The pip version
difference from round 14 reflects project versus shared venv metadata.
See [audit](tools/round15-audit.json).

## Performance review

Fresh benchmark execution uses warmup, three unprofiled samples, a separate
cProfile run and a separate tracemalloc run. No machine-specific time assertions.
Measurements are not CPU-isolated and Python peaks exclude native allocations.
Reproduce with `./.venv/bin/python tools/benchmark.py`.

| Workload | Size | Median seconds | Python peak MiB |
| --- | ---: | ---: | ---: |
| Markdown paragraphs | 2,000 | 0.6269 | 4.804 |
| deduplicated link endnotes | 2,000 | 0.3264 | 5.102 |
| Markdown paragraphs | 4,000 | 1.3936 | 9.612 |
| deduplicated link endnotes | 4,000 | 1.1229 | 10.041 |

Python-Markdown inline/block processing and HTML parsing/styling dominate these workloads. Paragraph and link output sizes and Python allocation peaks scale approximately with input count. The HTML node-budget rejection also passed. No reproducible performance defect was established.
See [profiles](tools/round15-benchmark.json).

## README, secret scan and commit gates

Executed 10 shell usage examples and
1 Python example(s) with local generated fixtures and
the project venv. Installation and pytest blocks were excluded from the usage
helper; the complete suite was run separately. Counts, defaults, limits and API
descriptions were checked against source. See [README checks](tools/round15-readme.json).

Final secret-scan scope is every tracked and unignored candidate file plus all
reachable historical Git blobs, using offline credential/key patterns with
redacted locations only. See [scan receipt](tools/round15-secret-scan.json).
Pattern scanning cannot prove absence of every possible secret. Commits require
all three green suites, a clean scan and `git diff --check`. One push attempt
per existing origin follows the local commit. Actual commit hashes and push
outcomes are recorded in the workspace handoff, without repeated egress retries.
No deploys, submissions or network installs.

All 144 corpus outputs matched across independent processes with
`PYTHONHASHSEED=1` and `15`; see [corpus receipt](tools/round15-corpus.json).
