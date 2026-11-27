"""Repeatable round-5 workload benchmark; run from any directory.

Timing: median of three unprofiled runs after a warmup. Profile and Python
allocation peak are separate runs. No wall-time assertions or network calls.
"""
import cProfile
import io
import json
import platform
import pstats
import statistics
import sys
import time
import tracemalloc
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))


def measure(name, size, operation):
    operation()
    samples = []
    for _ in range(3):
        start = time.perf_counter()
        result = operation()
        samples.append(time.perf_counter() - start)
    profile = cProfile.Profile()
    profile.runcall(operation)
    summary = io.StringIO()
    pstats.Stats(profile, stream=summary).strip_dirs().sort_stats("cumulative").print_stats(8)
    tracemalloc.start()
    operation()
    _, peak = tracemalloc.get_traced_memory()
    tracemalloc.stop()
    return {"workload": name, "size": size, "seconds": samples,
            "median_seconds": statistics.median(samples), "python_peak_bytes": peak,
            "result_size": len(result), "profile": summary.getvalue()}


from md2gzh import convert


def main():
    rows = []
    for count in (2000, 4000):
        source = "正文与 **强调** & 标点。\n\n" * count
        rows.append(measure("Markdown paragraphs", count, lambda: convert(source)))
        links = "[链接](https://example.org/docs)\n\n" * count
        rows.append(measure("deduplicated link endnotes", count, lambda: convert(links, footnotes=True)))
    try:
        convert("正文与 **强调** & 标点。\n\n" * 20000)
    except ValueError as exc:
        assert "node count" in str(exc)
    else:
        raise AssertionError("HTML node budget did not fire")
    return rows


if __name__ == "__main__":
    print(json.dumps({"python": platform.python_version(), "results": main()}, indent=2))
