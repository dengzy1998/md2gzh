# Adversarial review — round 5

Backlog item 54; 2026-11-27. Scope: large-input performance, API stability,
README accuracy and dependency updates.

## Findings fixed

Footnote conversion unwrapped an external anchor without processing its
children. Nested raw HTML anchors therefore survived footnote mode as live
external links and omitted their URL from the list. Descendants now pass through
the same conversion before unwrapping; numbers are allocated in source traversal
order. Nested anchors are malformed author HTML, but the formatter accepts raw
HTML and must apply its transformations consistently. This does not implement
browser DOM repair or sanitization. Valid linked images remain exempt.
New integration matrices cover themes, footnotes, Markdown extensions, raw
HTML cleanup, inline author styles and text/attribute fidelity.

## Validation and API stability

Round-4 baseline: **460**. Final full suite: **616 passed**
(**33.9% growth**), no skips or expected failures.
Run `../.venv-tools/bin/python -m pytest -q` in this workspace, or install
`.[test]` (also `.[zhconv]` for bisub) and run `python -m pytest -q`.
New defect cases were verified failing against the round-4 implementation:
12 failures before the fix.

Public top-level function argument signatures match round 4 by AST comparison.
Existing tests continue to exercise CLI exit codes and output contracts.
A wheel built from an isolated source copy passes CLI `--help` and a packaged
API smoke check outside the source tree; cnfont's smoke check includes bundled
preset data and real Noto CJK WOFF2 generation. README examples/options were
compared with the CLI and API; test counts and changed edge behavior now match.

## Dependency update audit

The saved round-5 review checked these primary release pages on 2026-11-27
before this session resumed:
[fontTools](https://pypi.org/project/fonttools/),
[Brotli](https://pypi.org/project/brotli/),
[Python-Markdown](https://pypi.org/project/Markdown/), and
[OpenCC reimplementation](https://pypi.org/project/opencc-python-reimplemented/).
Installed versions still match those recorded release files: fontTools 4.69.1,
Brotli 1.2.1, Markdown 3.11.4 and OpenCC 0.1.7. No runtime update was needed.
`pip check` passes in the Python 3.12 / pytest 9.2.0 test environment.

The saved review also checked maintainer advisory lists for
[fontTools](https://github.com/fonttools/fonttools/security/advisories),
[Markdown](https://github.com/Python-Markdown/markdown/security/advisories),
[Brotli](https://github.com/google/brotli/security/advisories) and
[OpenCC](https://github.com/yichen0831/opencc-python/security/advisories).
The fontTools list still contains the two issues discussed in round 4; the
existing >=4.60.2 floor excludes their affected releases. The other lists expose
no published advisories. Absence from those lists is not exhaustive advisory
coverage. Existing runtime ranges remain unchanged.

Current fontTools and Markdown require Python >=3.11; pip on the advertised
Python 3.9/3.10 floor must select older compatible versions from the declared
ranges. Only Python 3.12 was executable here. Minimum-version and multi-Python
installation testing remain unverified. Network package downloads and a full
online resolver/advisory scan were unavailable. Unbounded build/test ranges and
lack of a hash-locked release environment remain reproducibility limitations;
this review does not certify every historical version allowed by the manifests.
Wheel builds used the locally available system setuptools 68.1.2, without
network access or changing dependency floors.

## Performance evidence

Saved round-5 results on Python 3.12.3 are retained in
[tools/round5-benchmark.json](tools/round5-benchmark.json). The script warms up,
then times three unprofiled runs and reports their median. cProfile and
tracemalloc each run separately; inputs are constructed before measurement.
Python peaks exclude native codecs and are not total process memory. Concurrent
VM load affects timings; these are descriptive samples, not performance gates.

| Workload | Input size | Median seconds | Python peak MiB |
| --- | ---: | ---: | ---: |
| Markdown paragraphs | 2,000 | 0.9941 | 4.803 |
| deduplicated link endnotes | 2,000 | 0.7225 | 5.088 |
| Markdown paragraphs | 4,000 | 1.3930 | 9.634 |
| deduplicated link endnotes | 4,000 | 1.3122 | 10.043 |

Sizes count paragraphs, using mixed Chinese prose with emphasis or repeated
links to one URL. Markdown rendering and its inline processor dominate. Profile
calls grow from 1.27M to 2.53M for prose and 1.60M to 3.21M for link endnotes;
Python peaks grow approximately with input size. URL numbering stays deduplicated
in each conversion. The 20,000-paragraph probe raises the expected HTML node
budget error; the benchmark does not increase that limit. No additional
performance change was justified by these profiles.

## Resumed verification and publication gate

The saved source changes, regression cases, wheel smoke checks and benchmark
runs were retained. All suites were rerun with this workspace's `.venv-tools`
interpreter; no network packages were installed. Public function signatures were
compared with round 4 again, and `pip check` passed. Only bisub needed another
source fix; its final wheel smoke check also covers literal text separators.

Before publication, candidate files and every reachable historical Git blob are
scanned with the existing offline credential-pattern and entropy scanner. Only
its previously reviewed exact nonsecret exceptions are allowed. A clean scan
and every full suite passing are required before pushing to the existing public
`origin` repositories. Push results are recorded separately; these checks do not
imply that a remote accepted a push. No submissions or deployments were made.
