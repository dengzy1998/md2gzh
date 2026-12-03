# Round 18 adversarial review — 2026-12-03, item 338

## Findings and scope

No new production defect reproduced; no production code changed in this round.
Reviewed placeholder lifetime across Markdown/HTML attributes, preview titles, endnotes, theme-copy ownership, parser budgets and CLI read/write ordering. Added real composition checks across block types and injected output failures. No additional production defect reproduced. The round-17 marker fix is unchanged; the separately gated round-16 DOM proposal remains unapplied.

Reviewed implementation boundaries: `src/md2gzh/engine.py:17; src/md2gzh/cli.py:46; src/md2gzh/safeio.py:67`. These are reviewed locations,
not claims of new fixes. Regression cases live in `tests/test_round18.py`.

Read round-17 review, BUILD-LOG and README in full, inspected Git status/diffs and
source, and independently re-ran the actual working-tree baseline. The initial
HEAD/status and SHA-256 hashes are in `tools/round18-initial-state.json`.
Round-16 handoff files were not edited. Validation concerns the current checkout,
which includes uncommitted prerequisites, rather than a clean HEAD checkout.

## Added coverage

| Contract | Added cases |
| --- | ---: |
| Invalid options rejected before stdin is read | 1,200 |
| STX/ETX in URL, title, image alt, captions and endnotes | 1,400 |
| Invalid UTF-8 rejected before output staging | 1,200 |
| CLI chmod/replace failure diagnostics and hardlink preservation | 1,400 |
| Shuffled Markdown headings/quotes/lists/tables/code/notes | 1,400 |

All 6,600 added cases use bounded deterministic inputs. Expected outcomes
include exact payloads, externally observable file contents/permissions/inodes,
reopened font cmap coverage, exit statuses and independently parsed HTML.
Unlike round 17's predominantly isolated fuzz probes, these exercise compositions,
resource rejection and fault propagation through real entry points.

The first test draft incorrectly reopened files after removing read permissions.
The fault probes were corrected to assert retained modes before restoring read
access for content inspection; targeted reproductions pass. This was a test
oracle error, not a production fix. `.round18-tmp/new-draft.log` records that obsolete
diagnostic draft and is not validation evidence for the final source.

## Validation

Baseline: **21,715 passed**; exact independent run is in
`tools/round18-baseline.log`. Final full-suite result: **28315 passed in 296.47s (0:04:56)** (+30.39%; 6,600 added).

From the project root, after creating the basetemp parent:

```sh
mkdir -p .round18-tmp
.venv/bin/python -m pytest -q --basetemp="$PWD/.round18-tmp/full" > tools/round18-full.log 2>&1
```

Final run logs, source/test hashes and verification details are recorded in
`tools/round18-validation.json`. Temporary test data stays in `.round18-tmp/`.

## API and dependency review

`tools/round18-audit.json` records unchanged public signatures/annotated fields
relative to HEAD, satisfied installed runtime requirements, a successful
`pip check`, and matching hashes for every installed hashed RECORD entry examined.
Production source hashes also match the initial working-tree snapshot.

No dependency declarations or runtime loading paths changed. Requirements and
setuptools build floors remain unpinned. Installed RECORD checks are relative to
local metadata; no independent provenance, live advisory freshness, minimum-version
matrix, dependency installation, lockfile or isolated build was verified.

## Fresh large-input profiles

`tools/round18-benchmark.json` includes three unprofiled timing samples, their
median, a separate cProfile run and a separate tracemalloc peak for each workload.
Timing reflects shared-host load and is descriptive; there are no speed assertions.
Peak figures cover Python allocations, excluding native codec memory. cnfont's
benchmark covers collection; real font round trips run in the new CLI tests.

| Workload | Input size | Median seconds | Python peak bytes |
| --- | ---: | ---: | ---: |
| Markdown paragraphs | 2,000 | 0.690 | 5,039,163 |
| deduplicated link endnotes | 2,000 | 0.936 | 5,350,174 |
| Markdown paragraphs | 4,000 | 2.588 | 10,080,309 |
| deduplicated link endnotes | 4,000 | 2.700 | 10,522,163 |

## Documentation and publication

README testing counts and BUILD-LOG are updated from successful final logs.
Offline README usage checks use synthetic assets and source-checkout CLI wrappers;
no installation or external service is involved. The final candidate-file and
reachable-history credential scan uses inherited redacted patterns. Pattern
scanning cannot prove the absence of every secret.

Commit scope: the current reviewed tree, including the inherited round-17
marker fix/tests and round-18 coverage. The round-16 DOM proposal is excluded.
Actual commit/push outcomes are recorded in `../ROUND18-COMPLETION.md`. Nothing deployed or submitted.
