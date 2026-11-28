# Adversarial review — round 9 (item 126)

Reviewed 2026-11-28 UTC. This advances fuzzing to round 6, Unicode edge-case
review to round 5, API-stability review to round 5, performance profiling to
round 5, and dependency-update auditing to round 4.

## Findings

Bounded stdin used one read and silently truncated legal short reads. The
reader now continues through EOF in at most 64 KiB chunks and enforces the
cumulative encoded UTF-8 byte limit for both text and binary streams. This
also prevents a short first read from bypassing the total input limit.

## Test expansion

Starting suite: **1,454 passed**. Added **480** collected tests
(**33.01%** growth). Final full suite: **1,934 passed in
50.81s**, with no failures, errors or skips.

480 deterministic cases cover short binary/text stream completion and byte
budget enforcement, multiple fenced code blocks across Unicode prose and all
three themes, nested raw HTML and author CSS precedence, and Unicode URL
normalization/deduplication. Tests inspect semantic text, attributes, code
whitespace and endnote order rather than snapshotting whole output strings.

All pytest runs explicitly used an absolute workspace-local basetemp inside
this project; the read-only xingchi-burn temporary mount and the system default
were never used. Reproduce from the project root:

```sh
../.venv-tools/bin/python -m pytest -q --basetemp="$PWD/.pytest-tmp-round9/full"
```

## API stability

AST comparisons against the round-8 commit found **26 unchanged public
function/method signatures and annotated fields**, including defaults and
return annotations. No required dependency or public signature was changed.
The shared workspace evidence is `build-notes/oss-round9-api-dependency-audit.json`.

## Dependency-update audit

Installed fontTools 4.69.1, Brotli 1.2.1, Markdown 3.11.4, OpenCC 0.1.7 and
pytest 9.2.0 remain compatible with the declared floors. `pip check` passed.
Existing minimum-version decisions and prior advisory findings were inspected.
Fresh official PyPI release/vulnerability and GitHub upstream-advisory API
requests were attempted but blocked by the sandbox (`Operation not permitted`).
No update was justified by available local evidence. **Current release and
advisory status could not be independently refreshed**; this is not a new
successful online vulnerability audit.

## Performance profiling

Fresh results are recorded in [tools/round9-benchmark.json](tools/round9-benchmark.json).
Each workload has a warmup, three unprofiled timings, a separate cProfile
summary and a separate tracemalloc run. Python peaks exclude native memory.
Timing varies with shared host load; no wall-time assertions are imposed.

| Workload | Size | Median seconds | Python peak MiB |
| --- | ---: | ---: | ---: |
| Markdown paragraphs | 2,000 | 2.4084 | 4.808 |
| deduplicated link endnotes | 2,000 | 2.9170 | 5.084 |
| Markdown paragraphs | 4,000 | 2.8112 | 9.609 |
| deduplicated link endnotes | 4,000 | 4.0243 | 10.055 |

Markdown inline/tree processing dominates conversion. Allocation peaks roughly double with workload size. Timing samples are descriptive under shared host load, without a regression claim from noisy ratios.

## Packaging and publication gates

Fresh offline wheels and out-of-source packaged imports/module CLI help were
checked. Offline credential-pattern and entropy scanning covers candidate files
and all reachable local Git blobs, including commits waiting for publication.
A clean scoped scan is required alongside all three green suites before a push.

Only the exact existing `dengzy1998/md2gzh` origin on main is eligible. These
are the already-public repositories identified by the task; the sandbox also
blocked independent GitHub visibility refresh. No repository creation or
visibility change is part of this review. One push attempt per project is
reserved and recorded before execution; failure leaves commits local with no
retry. Exact output and final hashes are retained in the shared workspace's
`build-notes/oss-round9-summary.json` and per-project push records.
