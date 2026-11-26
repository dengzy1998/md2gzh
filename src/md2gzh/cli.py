"""Command-line interface for local Markdown-to-公众号 conversion."""

import argparse
import json
from pathlib import Path
import sys
from typing import Dict, Optional, Sequence

from . import __version__
from .themes import get_theme, validate_theme
from .transform import convert


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="md2gzh",
        description="Markdown in, 公众号-ready HTML out — local, free, no plugin, no login.",
    )
    parser.add_argument("input", help="Markdown file, or - to read stdin")
    output = parser.add_mutually_exclusive_group()
    output.add_argument("-o", "--output", type=Path, help="write HTML to this path")
    output.add_argument("--stdout", action="store_true", help="write HTML to stdout")
    parser.add_argument("--theme", default="classic", help="classic (default), minimal, or ink")
    parser.add_argument("--theme-file", type=Path, help="JSON object overriding the selected theme")
    parser.add_argument("--footnotes", action="store_true", help="replace external links with numbered endnotes")
    parser.add_argument("--preview", action="store_true", help="wrap HTML in a standalone phone-width preview")
    parser.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    return parser


def _load_theme_file(path: Path) -> Dict[str, str]:
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
        return validate_theme(data)
    except (OSError, UnicodeError, ValueError) as exc:
        raise ValueError(f"cannot load theme file '{path}': {exc}") from exc


def main(argv: Optional[Sequence[str]] = None) -> int:
    """Run the CLI, returning 1 for friendly operational errors (2 for usage)."""
    args = _parser().parse_args(argv)
    try:
        # Validate options before reading stdin, which could otherwise block.
        theme = get_theme(args.theme)
        if args.theme_file is not None:
            theme.update(_load_theme_file(args.theme_file))
        if args.input == "-":
            source = sys.stdin.read()
        else:
            source = Path(args.input).read_text(encoding="utf-8")
        html = convert(
            source, theme=theme, footnotes=args.footnotes, preview=args.preview,
            title="md2gzh preview" if args.input == "-" else Path(args.input).name,
        )
        if args.stdout or (args.input == "-" and args.output is None):
            sys.stdout.write(html)
            if not html.endswith("\n"):
                sys.stdout.write("\n")
        else:
            destination = args.output if args.output is not None else Path(args.input).with_suffix(".html")
            if args.input != "-" and destination.resolve() == Path(args.input).resolve():
                raise ValueError("output path must differ from the input file")
            destination.write_text(html, encoding="utf-8")
    except (OSError, UnicodeError, ValueError) as exc:
        print(f"md2gzh: {exc}", file=sys.stderr)
        return 1
    return 0
