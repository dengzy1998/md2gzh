"""Render the reliability corpus for byte comparisons across independent runs.

Run twice with different PYTHONHASHSEED values and compare output directories.
No network requests or image reads are performed by the converter.
"""

import argparse
import hashlib
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'src'))

from md2gzh.transform import convert  # noqa: E402


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output_dir', type=Path, help='directory for HTML and a SHA-256 manifest')
    args = parser.parse_args()
    args.output_dir.mkdir(parents=True, exist_ok=True)
    manifest = {}
    for path in sorted((ROOT / 'tests' / 'corpus').glob('*.md')):
        source = path.read_text(encoding='utf-8')
        for theme in ('classic', 'minimal', 'ink'):
            for footnotes in (False, True):
                for preview in (False, True):
                    name = f'{path.stem}.{theme}.notes-{int(footnotes)}.preview-{int(preview)}.html'
                    try:
                        output = convert(source, theme=theme, footnotes=footnotes,
                                         preview=preview, title=path.name).encode('utf-8')
                    except (ValueError, RuntimeError) as exc:
                        parser.exit(1, f'corpus conversion failed: {name}: {exc}\n')
                    (args.output_dir / name).write_bytes(output)
                    manifest[name] = {'bytes': len(output), 'sha256': hashlib.sha256(output).hexdigest()}
    if not manifest:
        parser.exit(1, 'no corpus Markdown files found\n')
    payload = json.dumps(manifest, indent=2, sort_keys=True) + '\n'
    (args.output_dir / 'manifest.json').write_text(payload, encoding='utf-8')
    print(f'{len(manifest)} outputs; manifest SHA-256 {hashlib.sha256(payload.encode()).hexdigest()}')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
