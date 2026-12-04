# Round 19 fresh-lens review — 2026-12-03

## Findings

Seeded malformed Markdown/HTML, Unicode parser markers, custom themes,
preview titles, and external links exposed no new production defect. Tests
check output through an independent HTML parser and include supplementary
ideographs, combining marks, bidi controls, and malformed tag nesting.
`tests/test_round19.py` adds 8,495 deterministic cases.

## Dependency review

The build backend floor previously allowed setuptools releases with known
security issues. It now requires `setuptools>=84.1.0` on Python 3.10+ and
`setuptools>=82.0.1` on Python 3.9 to preserve the declared Python 3.9
support. Setuptools 83.0+ requires Python 3.10, so Python 3.9 builds on
macOS remain subject to upstream sdist Unicode-normalization issue
[GHSA-h35f-9h28-mq5c](https://github.com/pypa/setuptools/security/advisories/GHSA-h35f-9h28-mq5c).

The Python 3.10+ build floor includes the fixes for setuptools
[CVE-2025-47273](https://osv.dev/vulnerability/CVE-2025-47273),
[CVE-2026-59890](https://osv.dev/vulnerability/CVE-2026-59890), and
[GHSA-xmj3-9gf7-h52w](https://github.com/pypa/setuptools/security/advisories/GHSA-xmj3-9gf7-h52w).
The runtime minimum markdown>=3.8.1 includes the fix for
[CVE-2025-69534](https://osv.dev/vulnerability/CVE-2025-69534); the
installed environment uses Markdown 3.11.4. There is no dependency lockfile
or artifact hash pinning. Advisory results are time-bound; no isolated build
or minimum-version matrix was run.

## Validation

The round-18 baseline was 28,315 passing cases. The full suite passed
**36,810 cases** after adding 8,495 cases (+30.00%).

```sh
mkdir -p .pytest-tmp/round19
./.venv/bin/python -m pytest -q --basetemp="$PWD/.pytest-tmp/round19/full"
```

The basetemp stays inside this project. pip check, README usage checks, and
the candidate/history secret scan are recorded with the round-19 validation
log. The scan is pattern-based and cannot establish that all possible secrets
are absent.
