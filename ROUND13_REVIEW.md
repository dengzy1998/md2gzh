# Adversarial review — round 13

Reviewed 2026-11-30 from the round-12 checkout. The fresh pass concentrated on
bounded file reads, Unicode theme values, preview escaping and public API
compatibility.

## Finding and fix

`read_bytes` passed the full 4 MiB allowance to `read()` even for tiny input
files. It now reads in chunks no larger than 64 KiB, preserving the input-size
check if a file grows after the initial metadata check. The accepted limit and
returned bytes are unchanged. A real-file wrapper verifies exact content and
bounded read requests across 600 generated files.

The remaining generated checks cover independent theme copies, Unicode
validation, preview title escaping/UTF-8 sizing, and rejection of isolated
surrogates in either preview field.

## Tests and compatibility

Round-12 baseline: **5,415 passed**. Round 13 adds **2,100 cases**; final suite
passed: **7,515 tests (+38.78%)**, with no failures, errors or skips.

```sh
mkdir -p "$PWD/.pytest-tmp-round13/full"
.venv/bin/python -m pytest -q --basetemp="$PWD/.pytest-tmp-round13/full"
```

The AST compatibility check against `13c71c2` found all **26** public
signatures and annotated fields unchanged. `pip check` passed in the project
venv. The installed Markdown version matches the observed current PyPI release
and exceeds the fixed version in the reviewed advisory. Evidence and the direct
PyPI API network limitation are recorded in
[tools/round13-audit.json](tools/round13-audit.json).

## Performance and local gates

Fresh profiles and descriptive timings are saved in
[tools/round13-benchmark.json](tools/round13-benchmark.json). Timings have no
machine-specific pass threshold; Python peaks exclude native allocations.

| Workload | Size | Median seconds | Python peak MiB |
| --- | ---: | ---: | ---: |
| Markdown paragraphs | 2,000 | 1.0198 | 4.809 |
| deduplicated link endnotes | 2,000 | 1.1166 | 5.074 |
| Markdown paragraphs | 4,000 | 2.6379 | 9.633 |
| deduplicated link endnotes | 4,000 | 2.2335 | 10.033 |

Full suite, `git diff --check`, and offline secret scans of candidates and
reachable history passed. No push, publication, deployment or submission was
performed.
