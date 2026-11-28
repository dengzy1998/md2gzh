# Adversarial review — round 10 (backlog 141)

Reviewed 2026-11-28 UTC. Fuzzing round 7, Unicode edge cases round 6,
API stability round 6, performance profiling round 6, dependency audit round 5.

## Findings and review chains

No new production defect reproduced in the Markdown, DOM, URL, theme, resource-limit or CLI paths. The inherited round-10 tests contained 500 failures caused by incorrect oracles: nested list text was counted repeatedly, two-space indentation and unsupported strikethrough were treated as supported list/inline syntax, arbitrary unescaped prose was assumed to be literal, a nonexistent fixture attribute was referenced, and raw event handlers were assumed to be sanitized. Those expectations now follow the documented API: trusted author HTML, including event handlers, is preserved; style blocks and class/id attributes are removed. No production behavior was changed merely to make invalid expectations pass.

After correcting the inherited cases, the focused suite passed 640 cases and the first full suite passed 2,574 cases in 23.41s. Re-review strengthened the same cases with exact nested-list structure and inline text, exact fenced-code content including the trailing newline, an independent standard-library HTML inspector for raw attributes, and original Unicode link targets with footnotes disabled as well as enabled. The strengthened focused suite passed all 640 cases in 4.71s, followed by the final full suite below. The interrupted zero-byte profiling file was regenerated and JSON-validated before inclusion.

## Tests and reproduction

Baseline: **1,934 passed**. Added **640** collected cases
(**33.09%** growth). Final full suite: **2,574 passed in
22.59s**, with no failures, errors or skips.

640 added cases cover 160 nested-list/Unicode inline-markup inputs, 140 escaped raw-HTML attribute and CSS-precedence inputs, 140 Unicode URL link/endnote checks, 120 variable-length code-fence/preview/theme checks, and 80 trusted raw-HTML/theme/Unicode checks. Seeded payloads include supplementary CJK, emoji, combining marks, joiners, NBSP, quotes, ampersands and angle brackets. Oracles compare generated source values, exact structure and semantic text rather than snapshots of the implementation output.

From the project root, using the shared tools environment:

```sh
mkdir -p "$PWD/.pytest-tmp-round10"
../.venv-tools/bin/python -m pytest -q --basetemp="$PWD/.pytest-tmp-round10/full"
```

The parent directory must exist before pytest creates its basetemp. All test
scratch data and packaging scratch files stay inside this project. Logs,
including any earlier red/infrastructure runs, remain in workspace `build-notes`.

## API stability and dependency audit

An AST comparison against `df5a769` confirms
**26 unchanged public function/method signatures and annotated fields**,
including argument defaults and return annotations. Public imports and module
CLI help were also checked from a freshly built offline wheel outside the source
tree. No public signature or required dependency was changed.

Installed fontTools 4.69.1, Brotli 1.2.1, Markdown 3.11.4, OpenCC 0.1.7 and
pytest 9.2.0 were inventoried; `pip check` passed. Declared floors and the prior
local advisory evidence were reviewed. Fresh official PyPI release/vulnerability
and GitHub upstream-advisory API requests were attempted but denied by the
sandbox (`Operation not permitted`). No dependency update was justified by local
evidence. **Current upstream releases and advisories could not be refreshed.**
This is a local compatibility audit, not a successful online vulnerability scan.

## Performance profiling

Fresh measurements: [tools/round10-benchmark.json](tools/round10-benchmark.json).
Every workload has a warmup, three unprofiled timings, a separate cProfile run
and a separate tracemalloc run. Python allocation peaks exclude native memory;
shared-host timings are descriptive and carry no wall-time pass threshold.

| Workload | Size | Median seconds | Python peak MiB |
| --- | ---: | ---: | ---: |
| Markdown paragraphs | 2,000 | 0.5986 | 4.820 |
| deduplicated link endnotes | 2,000 | 0.8128 | 5.079 |
| Markdown paragraphs | 4,000 | 1.1733 | 9.621 |
| deduplicated link endnotes | 4,000 | 1.4015 | 10.053 |

Markdown inline/tree processing remains the main conversion cost. Python allocation peaks increase from 4.82 to 9.62 MiB for paragraphs and from 5.08 to 10.05 MiB for repeated-link endnotes when workload size doubles. The benchmark also verifies the existing node-count limit on a larger document. Timings are descriptive under shared host load and give no evidence requiring a performance rewrite.

## Publication gates and evidence

`git diff --check`, offline wheel creation/import/CLI checks, and the full suite
passed. Before publication, scan candidate files and all reachable Git blobs
with the reviewed credential-pattern and entropy rules, then scan the final
commit. Only the existing `https://github.com/dengzy1998/md2gzh.git` origin on
`main` is eligible. No repository visibility change is requested.

One ordinary push is attempted after the green suite and clean secret scan.
An unreachable egress proxy leaves commits local without retry or force push.
The actual result and final commit are recorded in workspace
`build-notes/md2gzh-round10-push.json` and `oss-round10-summary.json`.
