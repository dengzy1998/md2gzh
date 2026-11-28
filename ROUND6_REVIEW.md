# Adversarial review — round 6

Backlog item 78; 2026-11-28. Scope: fuzz and Unicode edge cases, API stability,
and large-input performance.

## Findings fixed

Footnote mode copied surrounding whitespace from external-link `href`
attributes into endnote URLs and used those untrimmed values for deduplication.
It now trims the value before external-link classification and URL numbering.

Theme validation measured encoded UTF-8 size directly, allowing a lone
surrogate in a key or CSS value to leak `UnicodeEncodeError` from the public
API. Invalid UTF-8 theme text now raises the documented `ValueError`. Seeded
malformed-Markdown/Unicode and edge-text tests cover deterministic output and
explicit rejection before output.

## Validation and API stability

Round-5 baseline: **616**. Round-6 full suite: **809 passed** (**31.3%**
growth), using the shared `.venv-tools` pytest environment. Public callable
signatures were compared and remain unchanged. The wheel build and packaged
import/CLI help smoke checks passed. The worker-reported secret scan found no
findings.

## Performance evidence

Two successful benchmark batches are recorded in the session log. Each median
is from three unprofiled timings after warmup; cProfile and tracemalloc were run
separately. VM load caused timing variation, so both batches are shown. Python
peaks are tracemalloc results, not total process memory.

| Workload | Input size | Batch A median (s) | Batch B median (s) | Python peak (MiB) |
| --- | ---: | ---: | ---: | ---: |
| Markdown paragraphs | 2,000 | 0.9288 | 2.2968 | 4.804 / 4.825 |
| deduplicated link endnotes | 2,000 | 0.6667 | 1.3817 | 5.081 / 5.082 |
| Markdown paragraphs | 4,000 | 1.8905 | 2.8764 | 9.621 / 9.615 |
| deduplicated link endnotes | 4,000 | 2.0181 | 2.3982 | 10.042 / 10.040 |

Peak pairs are Batch A / Batch B. The captured log reports medians and peaks but
does not include function-level cProfile summaries; no call-count or hotspot
conclusion is claimed here.
