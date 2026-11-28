# Adversarial review — round 8

Scope: generated HTML tree and link-graph checks, fenced-code preservation,
API stability, performance, and dependency review.

## Coverage and compatibility

Starting suite: **1,104 passed**. Added **350** tests (31.7% growth); final suite:
**1,454 passed**. Generated Unicode text and attributes round-trip through the
HTML parser and serializer. Link graph cases check first-seen URL numbering,
image-link exclusion, local links and captions. Fenced-code inputs verify
verbatim tabs, blank lines, markup and ordering across themes.

AST comparisons against round 7 found no public function/method signature or
annotated model field changes (31 functions, 5 fields).

## Dependency review

Installed pytest 9.2.0 and Python-Markdown 3.11.4 satisfy declared requirements;
`pip check` is clean. Release and advisory pages were reviewed on 2026-11-28.
The Markdown floor remains 3.8.1, which includes the fix for GHSA-5wmx-573v-2qwq.
No dependency change was indicated.

## Performance

`tools/round8-benchmark.json` records three timings after warmup, separate
cProfile summaries and tracemalloc peaks. Results are descriptive and host
load varies; Python allocation peaks exclude native memory.

| Workload | Size | Median seconds | Python peak MiB |
| --- | ---: | ---: | ---: |
| Markdown paragraphs | 2,000 | 1.4763 | 4.808 |
| deduplicated link endnotes | 2,000 | 0.9866 | 5.075 |
| Markdown paragraphs | 4,000 | 2.8215 | 9.627 |
| deduplicated link endnotes | 4,000 | 3.3958 | 10.042 |

Python-Markdown inline/tree processing dominates both workloads. Timings
varied with host load; allocation peaks scaled close to input size. No
performance rewrite was indicated.

## Final checks

The full suite, API comparison, offline credential scan, packaging smoke checks
and final working-tree verification are recorded by the round-8 build session.
Publication status is reported separately and is not implied here.
