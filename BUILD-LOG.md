# Build log

## 2026-12-04 — round 21

- Added 14,356 deterministic malformed-Markdown, Unicode, DOM, theme, parser
  marker, and preview cases; full suite: **62,209 passed, 0 failed** (+30.00%) in 277.66s.
- No new production-code defect reproduced. The setuptools normalization
  advisory applies to manifest exclusion directives; `MANIFEST.in` here uses
  only positive includes and no `prune` or exclude rules.
- Full-suite and dependency evidence is in [REVIEW-ROUND21.md](REVIEW-ROUND21.md).
- Commit and push outcomes are gated on full-suite and secret-scan results.

## Round 14 — backlog 255, resume #3

- Full suite: **7,515 → 9,815 passed** (+30.61%), zero failures/errors/skips.
- Fresh review, fixes, test coverage, profiles, README checks and limitations:
  [REVIEW-ROUND14.md](REVIEW-ROUND14.md).
- Inherited round-13 source/tests/evidence retained; signatures unchanged and `pip check` clean.
- Publication: failed. Final secret scan covers candidate trees and reachable history.

## 2026-11-30 — backlog item 239, OSS trio round 13

- Fixed an oversized single-read allocation in `safeio.read_bytes`; reads are
  capped at 64 KiB and retain the post-stat growth/size guard.
- Added 2,100 generated regression cases (+38.78% over round 12); the full
  project-venv suite passed **7,515 tests**. Details are in
  [ROUND13_REVIEW.md](ROUND13_REVIEW.md).
- Public API signatures are unchanged; `pip check` passed. The installed
  Markdown release meets the reviewed advisory's fixed-version boundary;
  direct PyPI API access was blocked.
- Performance profiles, offline audit evidence, and the review are in
  `tools/round13-*` and [ROUND13_REVIEW.md](ROUND13_REVIEW.md).
- Offline candidate and reachable-history secret scans were clean.
- Work remains local; no push, publication, deployment, or submission.

## 2026-11-27 — backlog item 54, OSS trio round 5

Resumed and retained the previous session's partial work; reviewed the diffs,
README/API behavior, dependency evidence, profiles and large-input benchmarks.

- Full suite: **460 → 616 passed** (+33.9%), no skips/xfails.
- Command from repo root: `../.venv-tools/bin/python -m pytest -q`.
- Fixes: Convert nested external anchors consistently in footnote mode; expand theme, raw HTML, Markdown and fidelity integration coverage.
- Public function argument signatures match round 4. Local wheel build,
  packaged API smoke check and CLI help pass. bisub's wheel was rechecked after
  the resumed separator fix; the other saved packaging checks remain applicable.
- Current installed dependency metadata and `pip check` were rechecked offline;
  no dependency update or network install. Python 3.9/3.10 and minimum-version
  dependency installation remain unverified.
- Repeatable timings, profiles, Python peaks and guard probes are documented in
  [ROUND5_REVIEW.md](ROUND5_REVIEW.md) and
  [tools/round5-benchmark.json](tools/round5-benchmark.json).
- Publication gate: every full suite green and offline secret scan clean for
  candidates and all reachable historical Git blobs. Push attempts target only
  this project's already-public origin. Session summary records actual outcomes;
  this log does not assert a successful remote push. No submissions or deploys.


## 2026-12-01 — round 15, backlog 277, resume #2

- Verified and preserved surviving round-15 files; fresh full suite: **12,815 passed**
  (9,815 baseline, +3,000, +30.57%). Production source unchanged.
- Completed fresh malformed-input/Unicode probes, API and local dependency
  review, large-input profiles and README usage verification. No reproduced
  production defect; documentation and evidence corrections are described in
  [REVIEW-ROUND15.md](REVIEW-ROUND15.md).
- Commit gates: all three suites green, clean candidate-tree/history secret scan
  and whitespace checks. One push attempt per existing origin; actual outcomes
  recorded in the session handoff. No deployments, submissions or installs.

## 2026-12-03 — round 17, item 326, resume #3

- Reused the saved review, tests and successful prior runs; left item 299 untouched.
- Fixed silent loss of caller STX/ETX code points at the Python-Markdown boundary. Replace caller markers with unused Unicode scalars until conversion finishes, then restore them. Tests cover prose, inline/fenced code, links, forged parser sentinels, occupied private-use ranges and numeric entities, plus exact UTF-8 input budgets. No changes to the separately gated round-16 DOM proposal.
- Full suite: **12,815 → 21,715 passed (+69.45%)**; 8,900 new round-17 cases.
- The actual checkout baseline is 12,815, from round 15. The separately validated round-16 proposal (16,660 tests) remains under bisub/round16-handoff and is NOT applied here (item 299). Final coverage also exceeds that reported reference by 30.34%.
- README usage checks, public API comparison, installed RECORD verification and
  `pip check` pass. Final candidate/history credential scan is recorded in
  `tools/round17-secret-scan.json`; audit limits and validation provenance are in
  [REVIEW-ROUND17.md](REVIEW-ROUND17.md).
- No commits or public pushes; preserve bisub's separately gated round-16 prerequisites.

## 2026-12-03 — round 18, item 338

- Independent full suites: **21,715 → 28,315 passed (+30.39%)**,
  adding 6,600 deterministic composition/resource/fault cases.
- No new production defect reproduced; production and inherited test hashes
  match the initial working-tree snapshot. Round-16 gate/handoff untouched.
- Fresh API/dependency integrity checks, `pip check`, large-input profiles and
  offline README examples accompany [REVIEW-ROUND18.md](REVIEW-ROUND18.md).
- Exact run summaries and hashes: `tools/round18-validation.json`; full logs:
  `tools/round18-baseline.log` and `tools/round18-full.log`.
- Publication outcome is recorded in the review; nothing deployed/submitted.

## 2026-12-03 — round 19

- Seeded malformed Markdown/HTML, Unicode marker, theme, preview, and link
  probes reproduced no new runtime defect; 8,495 cases added.
- Full suite: **28,315 → 36,810 passed** (+30.00%), no failures/errors/skips.
- Raised the setuptools build floor with Python-version markers. Markdown's
  existing 3.8.1 floor covers the reviewed malformed-HTML advisory. The Python
  3.9/macOS setuptools release gap is disclosed in
  [REVIEW-ROUND19.md](REVIEW-ROUND19.md).
- README now documents the current full-suite count and project-local
  `.pytest-tmp/round19` basetemp.

## 2026-12-04 — round 20

- Fresh-lens review: Independent external-reference numbering, fenced-code whitespace, DOM escaping and attribute stability, captions and author CSS precedence, malformed Markdown/HTML, invalid UTF-8 surrogates and collision-free parser markers.
- No new production defect reproduced; added 11,043 cases, for a target full
  suite of **47,853** (+30.00%). Actual results are recorded in
  `tools/round20-validation.json` and [REVIEW-ROUND20.md](REVIEW-ROUND20.md).
- Rechecked installed package consistency/integrity and targeted official OSV
  advisories; direct OSV query-batch access was blocked. Existing Python 3.9
  build-backend advisory and lack of artifact pinning remain disclosed.
- Final scans, isolated bisub candidate checks and publication outcomes are
  recorded separately; item 299 remains untouched.
- Verified full working-tree result: **47853 passed in 262.20s (0:04:22)**, exit status 0.
