#!/usr/bin/env python3
"""Check that design/tokens.json matches assets/css/main.css and data/families.yaml."""
import json, re, sys
from pathlib import Path

root = Path(__file__).resolve().parent.parent
tok = json.loads((root / 'design/tokens.json').read_text())
css = (root / 'assets/css/main.css').read_text().lower()
fam = (root / 'data/families.yaml').read_text().lower()
bad = []

for name, v in tok['color']['neutral'].items():
    m = re.search(rf'--{name}:light-dark\((#[0-9a-f]+),(#[0-9a-f]+)\)', css)
    if not m or (m.group(1), m.group(2)) != (v['light'], v['dark']):
        bad.append(f'css --{name}: expected {v["light"]},{v["dark"]}, found {m.groups() if m else "nothing"}')

for key, v in tok['color']['family'].items():
    m = re.search(rf'- key: {key}\n(?:.*\n)*?\s+field: "(#[0-9a-f]+)"\n\s+on: "(#[0-9a-f]+)"', fam)
    if not m or (m.group(1), m.group(2)) != (v['field'], v['on']):
        bad.append(f'families.yaml {key}: expected {v["field"]},{v["on"]}, found {m.groups() if m else "nothing"}')

status = {v['field'] for v in tok['color']['status'].values()}
for p, hexes in (('tools/lfscene.py', ['#d92d20']), ('tools/lfagent.py', ['#f5b83d'])):
    txt = (root / p).read_text().lower()
    for h in hexes:
        if h not in txt or h not in status:
            bad.append(f'{p}: status colour {h} missing or not in tokens.json')

print('\n'.join(bad) if bad else 'tokens OK')
sys.exit(1 if bad else 0)
