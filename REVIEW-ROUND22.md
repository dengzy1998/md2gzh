# Round 22 adversarial review

Reviewed 2026-12-04. Scope: malformed Markdown and HTML, DOM serialization,
Unicode marker allocation, conversion determinism, package metadata, and
dependency supply chain. `tests/test_round22.py` adds **18,664** cases (18,662 deterministic seeded
cases and two fixed complexity regressions), from **62,209 to 80,873** (+30.00%). Fixed seeds make the inputs
repeatable; they are not exhaustive proofs.

## Findings

- **HIGH — Python-Markdown had an unmatched-square-bracket denial-of-service.**
  Upstream Python-Markdown 3.11.4 fixes the repeated unclosed-square-bracket
  case tracked as CVE-2019-25781, but its published metadata requires Python
  3.11 or newer. Raised the dependency floor to 3.11.4 on Python 3.11+, while
  retaining compatible Python-Markdown 3.10.3+ and 3.9.x lines for Python 3.10
  and 3.9. Added a global limit of 512 square brackets per paragraph while
  keeping the existing 4096-marker limit for other inline syntax. Pathological
  bracket input is rejected before reaching an affected parser path; a
  regression covers this boundary. This is a bounded-input
  mitigation for older runtimes, not an upstream parser fix. Python-Markdown
  3.11.4 also includes the malformed-HTML
  exception fix. See the [3.11.4 release notes](https://python-markdown.github.io/changelog/),
  [3.11.4 metadata](https://pypi.org/project/Markdown/3.11.4/),
  [upstream complexity fix](https://github.com/Python-Markdown/markdown/pull/1664),
  [malformed HTML advisory](https://github.com/advisories/GHSA-5wmx-573v-2qwq),
  and [CVE-2019-25781 record](https://osv.dev/vulnerability/CVE-2019-25781).
- Dependency resolution remains unpinned: there are no lock, constraints, or
  hash files, direct URL dependencies, or runtime downloads. The installed
  Markdown version is 3.11.4. PyPI lists no provenance for its 3.11.4 release
  artifacts; local package metadata does not establish independent provenance.
- No additional reproducible parser or serializer defect was found in the
  seeded malformed-input and Unicode cases.

## Fixes applied

Added interpreter-specific Python-Markdown requirements, raised the Python 3.11+
floor to 3.11.4, added 512-bracket and 8-million estimated-scan-work limits,
and added regressions for rejection before the vulnerable parser path. Added further
seeded malformed markup, DOM, marker-collision, and deterministic conversion
cases.

## Validation

The full suite passed **80,873 passed, 0 failed** in 156.75s using this
project's `.venv` and
`--basetemp="$PWD/.pytest-tmp/round22/full-final4"`. The output is recorded in
`.pytest-tmp/round22/full-final4.log`. An offline scan of the five changed
round-22 files found no private-key, cloud-key, GitHub/service-token, JWT,
credential-assignment, bearer-token, or credentialed-URL patterns. It did not
scan repository history.
