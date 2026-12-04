# Round 21 adversarial review

Reviewed 2026-12-04. Scope: Markdown parsing, parser-control marker handling,
the HTML fragment tree, themes, previews, project metadata and dependency
declarations. `tests/test_round21.py` adds **14,356** seeded cases, taking the
suite from **47,853 to 62,209** (+30.00%). The samples exercise malformed
Markdown/HTML tokens, Unicode DOM round trips, caller-supplied private-use
characters, theme ownership and escaped preview titles. Fixed seeds make the
fuzz samples repeatable; they are not exhaustive proofs of parser behavior.

## Findings

- **LOW — The previous setuptools note overstated exposure.** The setuptools
  advisory [GHSA-h35f-9h28-mq5c](https://github.com/advisories/GHSA-h35f-9h28-mq5c)
  fixes Unicode-normalization mismatches in `MANIFEST.in` exclusion rules at
  83.0.0. The Python 3.9-compatible build line is older, but this project's
  `MANIFEST.in` contains only positive `include` and `recursive-include`
  directives. It has no `exclude`, `global-exclude`, `recursive-exclude` or
  `prune` rule. Evidence: `pyproject.toml` and `MANIFEST.in`. **Resolved in
  documentation:** `BUILD-LOG.md` records that scope; Python 3.9 support is
  retained. No affected exclusion path was found.
- **INFO — Dependency resolution is not lock-pinned.** The runtime requirement
  is `markdown>=3.8.1`; no lock, constraints, or hash file fixes transitive
  resolution. This is expected for the distributable library, but leaves
  environment resolution variable. No VCS/direct URL dependency or dynamic
  download was found. No lockfile change was warranted.
- **No production defect reproduced.** The seeded malformed-input, Unicode,
  DOM, preview, and marker tests did not reveal a conversion defect or
  unexpected exception; no speculative code change was made.

## Dependency review

The local environment has Python-Markdown 3.11.4. The direct floor 3.8.1 is the
fixed version for [CVE-2025-69534](https://github.com/advisories/GHSA-5wmx-573v-2qwq).
The setuptools advisory above was reviewed against the actual manifest rules.
These are targeted checks, not a complete continuously refreshed advisory
inventory. `tools/round21-audit.json` records local RECORD and `pip check`
results; local RECORD consistency is not independent provenance verification.

## Fixes applied

No reproducible production defect was found, so round 21 required no runtime fix. Changes are regression cases, README/build instructions, and a documentation correction to the setuptools advisory scope.

## Validation

The added tests passed: **47,853 passed**. The full suite passed **62,209 passed, 0 failed** in 277.66s using
`./.venv/bin/python -m pytest -q --basetemp="$PWD/.pytest-tmp/round21-full-rerun"`; the complete output and exit marker are in `tools/round21-full.log`. An offline secret scan of changed worktree files found no matches; checked patterns and
file coverage are recorded in `tools/round21-secret-scan.json`. The scan does
not cover repository history. No dependency was installed.
