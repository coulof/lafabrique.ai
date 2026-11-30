#!/usr/bin/env python3
"""Convert MkDocs Material blog posts to Hugo content.

Re-runnable: reads docs/blog/posts/*.md (the original MkDocs files) and writes
content/blog/*.md. Mechanical syntax conversion only, no rewording.

Usage: tools/mkdocs2hugo.py [--src DIR] [--dst DIR]
"""
import argparse
import json
import re
import sys
import unicodedata
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

ALERTS = {
    "note": "NOTE", "info": "NOTE", "abstract": "NOTE", "example": "NOTE",
    "tip": "TIP", "hint": "TIP", "success": "TIP",
    "important": "IMPORTANT",
    "warning": "WARNING", "question": "WARNING",
    "caution": "CAUTION", "danger": "CAUTION", "failure": "CAUTION", "bug": "CAUTION",
}

ADMON = re.compile(r'^(!!!|\?\?\?\+?)\s+([\w-]+)(?:\s+"(.*)")?\s*$')
FENCE = re.compile(r'^\s*(```|~~~)')
ICON = re.compile(r'[ \t]*:(?:material|simple|fontawesome)-[\w-]+:')
TARGET = re.compile(r'\{target="_blank"\}')
MORE = re.compile(r'<!--\s*more\s*-->')
POSTLINK = re.compile(r'\]\((\d{4}-\d{2}-\d{2}-[\w.-]+?\.md)(#[^)]*)?\)')
IMG = '../../assets/images/'


def slugify(value):
    """Slug as Material for MkDocs produced it for post URLs on the live site.

    NFKD, drop non-ASCII and non-word characters, lowercase, then every
    whitespace character becomes one hyphen. Unlike Python-Markdown's
    toc.slugify it does not strip or collapse, so "LLMs : RTX" gives
    "llms--rtx" and a leading emoji leaves a leading hyphen. Verified
    against the live sitemap (tools/url-parity.txt)."""
    value = unicodedata.normalize('NFKD', value).encode('ascii', 'ignore').decode('ascii')
    value = re.sub(r'[^\w\s-]', '', value).lower()
    return re.sub(r'\s', '-', value)


def unquote(v):
    v = v.strip()
    if len(v) >= 2 and v[0] == v[-1] == '"':
        return json.loads(v)
    if len(v) >= 2 and v[0] == v[-1] == "'":
        return v[1:-1].replace("''", "'")
    return v


def parse_front_matter(text):
    """Minimal parser for the flat front matter used by these posts."""
    fm, key = {}, None
    for line in text.split('\n'):
        if not line.strip():
            continue
        m = re.match(r'^([A-Za-z_]+):\s*(.*)$', line)
        if m:
            key, val = m.group(1), m.group(2)
            if val.startswith(('>', '|')):
                raise ValueError(f'block scalar for {key} not supported')
            if val.startswith('[') and val.endswith(']'):
                fm[key] = [unquote(x) for x in val[1:-1].split(',') if x.strip()]
            else:
                fm[key] = unquote(val) if val else []
        elif line.lstrip().startswith('- ') and isinstance(fm.get(key), list):
            fm[key].append(unquote(line.lstrip()[2:]))
        else:
            raise ValueError(f'cannot parse front matter line: {line!r}')
    return fm


def dump_front_matter(fm):
    out = ['---']
    for k in ('date', 'title', 'slug', 'url', 'description', 'categories', 'authors', 'draft'):
        if k not in fm:
            continue
        v = fm[k]
        if isinstance(v, list):
            out.append(f'{k}:')
            out += [f'  - {json.dumps(x, ensure_ascii=False)}' for x in v]
        elif k in ('date', 'draft'):
            out.append(f'{k}: {v}')
        else:
            out.append(f'{k}: {json.dumps(v, ensure_ascii=False)}')
    out.append('---')
    return '\n'.join(out)


def convert_admonitions(lines, stats, issues):
    """!!! / ??? blocks -> GitHub alerts / details shortcode."""
    out, i, fence = [], 0, None
    while i < len(lines):
        line = lines[i]
        fm = FENCE.match(line)
        if fm and not line.startswith(' '):
            fence = None if fence == fm.group(1) else (fence or fm.group(1))
        m = None if fence else ADMON.match(line)
        if not m:
            out.append(line)
            i += 1
            continue
        kind, typ, title = m.group(1), m.group(2).lower(), m.group(3)
        j, body = i + 1, []
        while j < len(lines) and (not lines[j].strip() or lines[j].startswith(('    ', '\t'))):
            body.append(lines[j][4:] if lines[j].startswith('    ') else lines[j].lstrip('\t'))
            j += 1
        trailing = 0
        while body and not body[-1].strip():
            body.pop()
            trailing += 1
        while body and not body[0].strip():
            body.pop(0)
        if kind.startswith('???'):
            stats['details'] += 1
            t = (title or typ.capitalize()).replace('"', '\\"')
            out += [f'{{{{< details title="{t}" >}}}}', ''] + body + ['', '{{< /details >}}']
        else:
            if typ not in ALERTS:
                issues.append(f'unknown admonition type {typ!r}, mapped to NOTE')
            stats['admonition'] += 1
            head = f'> [!{ALERTS.get(typ, "NOTE")}]' + (f' {title}' if title else '')
            out.append(head)
            out += [('> ' + b).rstrip() for b in body]
        out += [''] * max(trailing, 1)
        i = j
    return out


def convert_inline(lines, stats, issues):
    out, fence = [], None
    for line in lines:
        probe = line[2:] if line.startswith('> ') else line
        fm = FENCE.match(probe)
        if fm:
            fence = None if fence == fm.group(1) else (fence or fm.group(1))
            out.append(line)
            continue
        if fence:
            out.append(line)
            continue
        if MORE.search(line):
            stats['more'] += 1
            line = MORE.sub('<!--more-->', line)
        n = len(ICON.findall(line))
        if n:
            stats['icon'] += n
            line = ICON.sub('', line)
        n = len(TARGET.findall(line))
        if n:
            stats['target'] += n
            line = TARGET.sub('', line)
        n = line.count(IMG)
        if n:
            stats['image_path'] += n
            line = line.replace(IMG, '/assets/images/')
        def rel(m):
            stats['postlink'] += 1
            return f']({{{{< relref "{m.group(1)}{m.group(2) or ""}" >}}}})'
        line = POSTLINK.sub(rel, line)
        if re.search(r'\{[:.#][^}]*\}', line) and '{{' not in line:
            issues.append(f'possible attr_list left: {line.strip()[:80]}')
        out.append(line)
    return out


def convert(path, dst):
    stats, issues = Counter(), []
    raw = path.read_text(encoding='utf-8')
    m = re.match(r'^---\n(.*?)\n---\n?(.*)$', raw, re.S)
    if not m:
        raise ValueError('no front matter')
    fm = parse_front_matter(m.group(1))
    body = m.group(2).lstrip('\n')

    h1 = re.match(r'^# (.+?)\s*\n', body)
    if h1:
        h1_text = h1.group(1).strip()
        if 'title' not in fm:
            fm['title'] = h1_text
            stats['title_from_h1'] += 1
        if h1_text == fm['title']:
            body = body[h1.end():].lstrip('\n')
            stats['h1_removed'] += 1
        else:
            issues.append(f'H1 differs from title, kept: {h1_text!r}')
    if 'title' not in fm:
        raise ValueError('no title in front matter or H1')
    fm['slug'] = slugify(fm['title'])
    if fm['slug'].startswith('-') or fm['slug'].endswith('-'):
        # Hugo trims edge hyphens from :slug; `url` keeps the live URL intact.
        fm['url'] = f"/blog/{fm['slug']}/"
        issues.append(f"slug has an edge hyphen (emoji in title), url pinned to {fm['url']}")

    lines = body.split('\n')
    lines = convert_admonitions(lines, stats, issues)
    lines = convert_inline(lines, stats, issues)
    body = '\n'.join(lines).rstrip('\n') + '\n'
    if '<!--more-->' not in body:
        issues.append('no <!--more--> summary marker')
    leftover = set(re.findall(r':(?:material|simple|fontawesome)-[\w-]+:', body))
    if leftover:
        issues.append(f'icons left: {sorted(leftover)}')

    dst.mkdir(parents=True, exist_ok=True)
    (dst / path.name).write_text(dump_front_matter(fm) + '\n\n' + body, encoding='utf-8')
    return fm, stats, issues


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--src', default=str(ROOT / 'docs/blog/posts'))
    ap.add_argument('--dst', default=str(ROOT / 'content/blog'))
    a = ap.parse_args()
    total, bad = Counter(), 0
    slugs = {}
    for p in sorted(Path(a.src).glob('*.md')):
        try:
            fm, stats, issues = convert(p, Path(a.dst))
        except Exception as e:  # report and continue
            print(f'{p.name}: ERROR {e}')
            bad += 1
            continue
        total.update(stats)
        if fm['slug'] in slugs:
            issues.append(f'duplicate slug with {slugs[fm["slug"]]}')
        slugs[fm['slug']] = p.name
        counts = ', '.join(f'{k}={v}' for k, v in sorted(stats.items())) or 'no changes'
        print(f'{p.name}: /blog/{fm["slug"]}/  [{counts}]')
        for i in issues:
            print(f'    ! {i}')
    print('\nTOTAL', dict(sorted(total.items())), f'errors={bad}')
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main())
