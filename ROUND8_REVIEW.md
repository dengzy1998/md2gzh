# Adversarial review — round 8

Scope: generated HTML tree and link-graph checks, fenced-code preservation,
API stability, performance, and dependency review.

## Coverage and compatibility

Starting suite: **1,104 passed**. Added **350** tests (31.7% growth); final suite:
**1,454 passed**. Generated Unicode text and attributes round-trip through the
HTML parser and serializer. Link graph cases check first-seen URL numbering,
image-link exclusion, local links and captions. Fenced-code inputs verify
verbatim tabs, blank lines, markup and ordering across themes.

Fresh AST comparisons against round 7 found no public function/method signature
or annotated model field changes (21 public functions/methods, 5 fields).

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

## Final checks — resume 3 (2026-11-28 UTC)

Verified the existing round-8 commit and clean working tree before making this
documentation follow-up. A fresh full suite passed: **1,454 passed in
58.41s**, with no failures, errors or skips. The existing round-8 commit contains the
test expansion reported above.

Fresh-lens checks of the generated fuzz cases, Unicode boundaries, public API
contracts and saved performance profiles found no further correctness fix.
Dependency versions still match the audit above; `pip check` passed. The saved
round-8 profiles were inspected rather than rerun; the advisory review above
was not a new online vulnerability scan during this resumption.

Verification used an explicit `--basetemp` on the workspace disk, never the
system `/tmp`. The preferred `~/workspace/xingchi-burn/tmp` is outside this
session's writable sandbox, so the permitted sibling workspace path was used:

```sh
../.venv-tools/bin/python -m pytest -q \
  --basetemp=/home/hatch/workspace/opensource-prebuild/build-notes/round8-resume3-tmp/md2gzh
```

The parent directory must exist before pytest starts. Initial fixture setup
errors from a missing parent were corrected before the successful full run.

A fresh wheel built offline using host setuptools 68.1.2 and wheel 0.42.0;
packaged imports and `python -m md2gzh --help` passed outside the source tree.
The shared test environment has no setuptools, so the build exposed the host
build packages without downloading dependencies. Offline credential-pattern
and entropy scans cover candidate source files and reachable local Git blobs;
no candidates were found. This is a scoped offline scan, not a guarantee that
all possible secrets or vulnerabilities are detectable.

The shared workspace `build-notes/oss-round8-resume3-summary.json` records
final commit hashes, scan evidence, and exact publication outcomes. Publication
is gated on green suites and a clean final scan; a failed push leaves the local
commits intact and receives no further retry in this resumption.
