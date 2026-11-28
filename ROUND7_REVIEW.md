# Adversarial review — round 7

Scope: fresh seeded fuzzing, Unicode boundaries, public API stability,
performance profiling, and a dependency update audit.

## Checkpoint

Starting suite: **809 passed** using the shared `.venv-tools` pytest.

The public preview wrapper accepted a title large enough to push final HTML
past the 32 MiB output budget and returned strings containing unpaired
surrogates. It now checks the complete wrapped document against the byte budget
and rejects invalid UTF-8 content before assembling the output.

## Coverage, API stability, and dependency review

Added **295** generated and boundary tests for deterministic Markdown output,
theme-copy isolation, external-link whitespace, raw-HTML cleanup, and preview
title/fragment constraints. The full suite passes: **1,104 passed**, a **36.5%**
increase over round 6. All **27** Python function and method argument
signatures match the round-6 tree.

The installed Python-Markdown **3.11.4** is current on PyPI. The declared
minimum now rises from 3.4 to **3.8.1**: the advisory identifies versions below
3.8.1 as vulnerable to an uncaught parser exception, and 3.8.1 remains
compatible with Python 3.9 ([advisory](https://github.com/advisories/GHSA-5wmx-573v-2qwq),
[patched release](https://pypi.org/project/Markdown/3.8.1/)). Tests pass and
`pip check` reports no broken requirements. Latest PyPI package pages were
checked on 2026-11-28.

## Performance profile

`tools/round7-benchmark.json` records warmup, three timing samples, separate
cProfile summaries, and tracemalloc peaks on Python 3.12.3. Results are
descriptive; Python peaks exclude native allocations.

| Workload | Input size | Median seconds | Python peak MiB |
| --- | ---: | ---: | ---: |
| Markdown paragraphs | 2,000 | 0.6816 | 4.799 |
| deduplicated link endnotes | 2,000 | 0.7874 | 5.103 |
| Markdown paragraphs | 4,000 | 1.3041 | 9.638 |
| deduplicated link endnotes | 4,000 | 2.0614 | 10.040 |

Python-Markdown inline/tree processing dominates both workloads. Time and
Python allocation peaks increase roughly with input size; no performance
rewrite was justified. The existing 20,000-paragraph node-limit probe still
raises its expected error.

## Final checks

The offline scanner found no credential-pattern or entropy candidates in the
working tree or locally stored Git objects for this repository. The full suite
was rerun after edits. A wheel built with host setuptools 68.1.2 installed into
an isolated target and passed packaged import and CLI-help smoke checks. The
shared pytest environment has no setuptools; no dependency downloads were
needed. `pip check` passed in `.venv-tools`.

All three projects passed the final suites, offline secret scan, wheel build,
and packaged CLI smoke check before the push retry.
