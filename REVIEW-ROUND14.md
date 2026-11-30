# OSS trio review — round 14, backlog item 255

Resume #3. Surviving uncommitted round-13 work and partial round-14 artifacts
were inspected and retained. Earlier suite logs were not used as this resume's
final verification. Fresh fuzzing, Unicode, API, performance and dependency
review results follow.

## Findings and fixes

No new production defect was reproduced. Retained the inherited round-13
64 KiB bounded-read fix, which prevents full-budget temporary allocations for
tiny inputs while detecting growth after metadata inspection. Fresh review and
regression work covered incremental HTML parsing, entities, trusted raw HTML,
link numbering, fenced-code whitespace, exact escaped UTF-8 output limits and
growing files. The formatter continues to accept trusted author HTML; it is
not an HTML sanitizer. No production change was invented merely to create a
new finding.

## Test expansion and full-suite result

Round-13 baseline: **7,515**. Added **2,300** independently
parameterized regression cases (**+30.61%**).
Fresh full suite: **9,815 passed**, zero failures/errors/skips.
Measured pytest summary: `9815 passed in 193.31s (0:03:13)`.

| Round-14 coverage | Cases |
| --- | ---: |
| Incremental tag/entity chunk boundaries | 500 |
| Mixed external/local/image link graphs | 500 |
| Fenced code/prose whitespace and newline conventions | 400 |
| Exact escaped UTF-8 preview budgets | 300 |
| Files growing after fstat | 300 |
| Style/class/id cleanup, literal code and trusted raw scripts | 300 |

Run from the project root with the shared test environment:

```sh
mkdir -p "$PWD/.pytest-tmp-round14"
../.venv-tools/bin/pytest -q --basetemp="$PWD/.pytest-tmp-round14/resume3-full"
```

The 1,500-input malformed-HTML probe also produced no unexpected exceptions in
cnfont's text extractor or md2gzh's fragment transformer. Tests use generated
fixtures and fixed seeds rather than downloaded fonts or network services.

## API and dependency audit

The AST audit against the saved round-13 working source found **34
public classes, callables and annotated fields unchanged**; no removed or changed
signatures. The cnfont loader intentionally rejects malformed core tables earlier.
`pip check` passed. Installed versions: pytest 9.2.0, fontTools 4.69.1,
Brotli 1.2.1, Markdown 3.11.4 and OpenCC 0.1.7, unchanged from round 13.
Declared minimum versions were retained. Fresh PyPI and GitHub API reads failed
with `Operation not permitted`; upstream release/advisory freshness was not
verified. Prior round-13 online observations remain historical evidence.
Only Python 3.12 and the installed dependency set were exercised; minimum-version
matrices and isolated packaging were not run (shared venv lacks setuptools).
See [audit](tools/round14-audit.json) and [validation](tools/round14-validation.json).

## Performance review

Fresh warmup plus three unprofiled timing samples, a separate cProfile run and
a separate tracemalloc run are saved in [profiles](tools/round14-benchmark.json).
These descriptive measurements overlap suite execution and have no timing
threshold. Python peaks exclude native allocations; the synthetic font probe
does not establish worst-case loading cost for large CJK fonts.

| Workload | Size | Median seconds | Python peak MiB |
| --- | ---: | ---: | ---: |
| Markdown paragraphs | 250 | 0.2830 | 0.470 |
| deduplicated link endnotes | 250 | 0.5031 | 0.648 |
| Markdown paragraphs | 500 | 0.1304 | 0.957 |
| deduplicated link endnotes | 500 | 0.3847 | 0.928 |

## README and preservation checks

README usage examples and Python snippets were executed with local fixtures and
the shared interpreter; install commands were not executed. CLI help and default
behavior were checked against code. Counts and the review link now match this
round. cnfont documents core-table validation and raw-text entity semantics;
bisub documents whitespace separator tolerance and ASS Text ordering; md2gzh
installs its declared test extra. md2gzh's 144 corpus outputs have identical
manifests under `PYTHONHASHSEED=1` and `14`.

Inherited round-13 files outside README/BUILD-LOG remain byte-identical to the
saved pre-review hashes, including their source fixes and tests. Documentation
was extended rather than resetting that work.

## Secret scan and publication

The offline pattern scan covers complete candidate trees and all reachable Git
blobs, including inherited uncommitted changes. See the final
[redacted scan receipt](tools/round14-secret-scan.json). It records locations and
hashes, never matched secret values. Pattern scanning is not proof of every
possible secret's absence. `git diff --check` is required before each commit.

Push retry to the existing public origin `https://github.com/dengzy1998/md2gzh.git`: **failed**.
Exit code: 128. fatal: unable to access 'https://github.com/dengzy1998/md2gzh.git/': Failed to connect to hatch-egress-proxy port 3128 after 1 ms: Couldn't connect to server
No other repository or remote was created or targeted.
