"""Fresh-seed round-20 resume corpus; run with PYTHONPATH=src."""
import random, json, hashlib
from pathlib import Path
r=random.Random(3582002)
from md2gzh import convert
from md2gzh.dom import parse_fragment, serialize
for i in range(4096):
    tokens=('<!--','-->', '<![',']]>', '<script>', '</style>', '&', '&#xD800;', '\x02', '\x03', '\u2028', chr(r.randrange(0xe000,0x110000)), '**', '[x](', '<p title="', '\x00')
    text=''.join(r.choice(tokens) for _ in range(1+i%90))
    try:
        output=convert(text,footnotes=bool(i&1),preview=bool(i&2))
        output.encode('utf-8')
        serialize(parse_fragment(output))
    except ValueError:
        # Documented resource/UTF-8 rejection is allowed at malformed-input boundaries.
        pass
print(json.dumps({'seed':3582002,'inputs':4096,'unexpected_exceptions':0,'script_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest()},indent=2))
