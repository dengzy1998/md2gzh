Latest review: [round 11](ROUND11_REVIEW.md). The round-2 results below are historical.

# Adversarial review — round 2

Date: 2026-11-27. Scope: local file handling, malformed input, size and work
amplification, symbolic/hard links, and encoding edge cases.

## Confirmed findings and fixes

- Unbounded Markdown/theme reads and recursive HTML processing allowed oversized input, FIFOs, deeply nested JSON/HTML, and parser recursion failures. These now have bounded input, node, nesting, and error boundaries.
- Dense inline escape syntax caused excessive substitution work. A per-prose-block syntax-density budget rejects it before conversion, while fenced code remains verbatim.
- Large theme values multiplied across many elements could exhaust memory. Theme mappings, cumulative styling, and chunked HTML serialization now enforce independent budgets.
- Direct output writes followed symlinks, modified hardlink referents, and could truncate existing output on failure. Private staging and atomic replacement preserve existing files; UTF-8 BOMs are accepted.

## Verification

- Baseline: **183 passed**. Expanded full suite: **261 passed**, adding **78** tests (**42.6%** growth). No tests are skipped or expected to fail.
- Run from this repository: `../.venv-tools/bin/python -m pytest -q`. Tests use self-contained fixtures, including failure injection and hostile inputs.
- Local secret scan covers candidate Git files and historical blobs using credential patterns and entropy heuristics. No credential findings remained; the sole reviewed entropy match was cnfont documentation’s explicit 62-character ASCII alphabet. The scanner permits that exact SHA-256 only. No live credential validation was performed. An external scanner could not be installed because network access is blocked.
- See README for operational limits and trust boundaries. This review is not a security certification or a replacement for process isolation.

## Publication

Changes are retained locally. Publication is conditional on a passing full suite
and clean scan; GitHub access was unavailable in this environment.
