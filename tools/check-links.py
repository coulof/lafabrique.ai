#!/usr/bin/env python3
"""Internal link and anchor check for a built site (minified or not). Usage: check-links.py [public]"""
import re, sys
from html import unescape
from pathlib import Path
from urllib.parse import urlparse, unquote

root = Path(sys.argv[1] if len(sys.argv) > 1 else 'public')
redirects = []
rf = root / '_redirects'
if rf.exists():
    redirects = [l.split()[0] for l in rf.read_text().splitlines() if l.strip() and not l.startswith('#')]
ids_cache = {}

def target(path):
    p = root / path.lstrip('/')
    if p.is_dir(): p = p / 'index.html'
    return p if p.is_file() else None

def ids(f):
    if f not in ids_cache:
        txt = f.read_text(encoding='utf-8', errors='ignore')
        ids_cache[f] = {a or b for a, b in re.findall(r'\bid=(?:"([^"]+)"|([^\s>"\']+))', txt)}
    return ids_cache[f]

bad, n = [], 0
for page in root.rglob('*.html'):
    if 'pagefind' in page.parts: continue
    html = page.read_text(encoding='utf-8', errors='ignore')
    base = '/' + str(page.parent.relative_to(root)).replace('.', '') + '/'
    # hugo --minify drops the quotes around most attribute values, so accept all three forms
    for attr, v1, v2, v3 in re.findall(r'\b(href|src|poster)=(?:"([^"]*)"|\'([^\']*)\'|([^\s>"\']+))', html):
        val = unescape(v1 or v2 or v3)
        if not val or val.startswith(('http:', 'https:', 'mailto:', 'data:', 'javascript:', '//')): continue
        u = urlparse(val)
        path = u.path
        if path and not path.startswith('/'):
            path = base + path
        n += 1
        t = page if not path else target(unquote(path))
        if not t:
            bad.append(f'{page.relative_to(root)}: {attr}={val} (missing)')
        elif u.fragment and t.suffix == '.html' and u.fragment not in ids(t):
            bad.append(f'{page.relative_to(root)}: {attr}={val} (no such anchor)')
print(f'checked {n} internal references, {len(bad)} broken')
for b in bad[:60]: print(' ', b)
sys.exit(1 if bad else 0)
