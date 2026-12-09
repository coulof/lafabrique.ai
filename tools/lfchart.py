#!/usr/bin/env python3
"""lfchart — la fabrique charts from a small YAML spec.

Usage: lfchart.py chart.chart.yaml > chart.svg

Spec:
  title: "..."            # accessible name, never drawn
  max: 100                # full length of the value axis
  unit: "%"
  animate: true           # rows light up one by one; hover shows all
  groups:
    - label: "optional group heading"
      rows:
        - {label: "Run 1", value: 4.5, note: "3/67", style: muted|solid|hatched, display: "optional text"}
  source: [...]           # provenance, not drawn

type: climb | grid | dots | timeline | waffle draw the story figures (see the functions below).
Their SVG is complete without JavaScript; assets/js/main.js adds class "armed"
then "play" so the .st parts appear in order of --i, and counts [data-count] up.

Without a type: horizontal bars so labels stay readable. Every bar carries its value, so
nothing depends on colour or hover; the note is also the hover tooltip.
"""
import sys, os, html, yaml

W, LABEL_W, VALUE_W = 720, 230, 130
ROW, BAR, HEAD = 32, 18, 34
FIELD = '#f2581d'

def esc(s): return html.escape(str(s), quote=False)

def bar(x, y, w, h, r=4):
    """rounded at the data end only"""
    r = min(r, w, h / 2)
    return f'M{x} {y}h{w-r:.1f}q{r} 0 {r} {r}v{h-2*r}q0 {r} {-r} {r}h{-(w-r):.1f}z'

def story(c, title, height, body, step=0.28):
    """Wrap a story figure: shared tokens, fonts and the reveal animation."""
    css = [f'.{c}{{--ink:light-dark(#101214,#eef0f3);--mute:light-dark(#5f646c,#8d939b);--hair:light-dark(#dfe1e5,#2a2e33)}}',
           f'.{c} text{{font-family:Geist,"Helvetica Neue",Arial,sans-serif;fill:var(--ink,#101214);font-size:14px}}',
           f'.{c} .m{{font-family:"Geist Mono",ui-monospace,monospace}}',
           f'.{c} .mu{{fill:var(--mute,#5f646c)}}',
           f'.{c} .sm{{font-size:12px}}',
           f'.{c} .big{{font-size:28px;font-weight:500}}',
           f'.{c} .hair{{stroke:var(--hair,#dfe1e5);stroke-width:1;fill:none}}',
           f'.{c} .ink{{stroke:var(--ink,#101214);stroke-width:1.5;fill:none}}',
           f'.{c}.armed .st{{opacity:0}}',
           f'.{c}.armed.play .st{{animation:{c}-in .4s ease-out both;animation-delay:calc(var(--i)*{step}s)}}',
           f'.{c}.armed.play .grow{{animation:{c}-grow {step}s linear both;animation-delay:calc(var(--i)*{step}s)}}',
           f'@keyframes {c}-in{{from{{opacity:0}}to{{opacity:1}}}}',
           f'@keyframes {c}-grow{{from{{opacity:1;transform:scale(0)}}to{{opacity:1;transform:scale(1)}}}}',
           f'@media print,(prefers-reduced-motion:reduce){{.{c} *{{opacity:1!important;animation:none!important}}}}']
    print(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 720 {height}" class="lf-diagram lf-play {c}" role="img">')
    print(f'  <title>{esc(title)}</title>')
    print('  <style>\n    ' + '\n    '.join(css) + '\n  </style>')
    print(f'  <defs><pattern id="{c}-h" width="5" height="5" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">'
          f'<line x1="0" y1="0" x2="0" y2="5" stroke="{FIELD}" stroke-width="3"/></pattern></defs>')
    print('\n'.join(body))
    print('</svg>')

def text(x, y, s, cls='', anchor='start', extra=''):
    return f'<text x="{x:.1f}" y="{y:.1f}" class="{cls}" text-anchor="{anchor}"{extra}>{esc(s)}</text>'

def climb(spec, c):
    """A line that climbs run after run. Dashed and hollow: scored on tasks seen in training."""
    points, top = spec['points'], spec['top']
    left, right, base, height = 46, 700, 290, 240
    gap = (right - left) / len(points)
    xs = [left + gap * (i + 0.5) for i in range(len(points))]
    ys = [base - height * p['value'] / top for p in points]
    body = []
    for v in range(0, top + 1, 20):
        y = base - height * v / top
        body.append(f'  <path class="hair" d="M{left} {y:.1f}H{right}"/>' + text(left - 8, y + 4, f'{v}%', 'm mu sm', 'end'))
    for i, (p, x, y) in enumerate(zip(points, xs, ys)):
        if i:
            body.append(f'  <line class="grow" x1="{xs[i-1]:.1f}" y1="{ys[i-1]:.1f}" x2="{x:.1f}" y2="{y:.1f}" stroke="{FIELD}" '
                        f'stroke-width="2.5" stroke-dasharray="6 4" style="--i:{2*i-1};transform-origin:{xs[i-1]:.1f}px {ys[i-1]:.1f}px"/>')
        seen = p.get('seen', True)
        dot = (f'fill="url(#{c}-h)" stroke="{FIELD}" stroke-width="2"' if seen else 'fill="var(--mute,#5f646c)"')
        if spec.get('plain'):
            dot = f'fill="{FIELD}"'
        body.append(f'  <g class="st" style="--i:{2*i}"><title>{esc(p["label"])}: {p["value"]}% ({esc(p["note"])})</title>'
                    f'<circle cx="{x:.1f}" cy="{y:.1f}" r="7" {dot}/>'
                    + text(x, y - 14 if p.get('above', True) else y + 24, f'{p["value"]}%', 'm', 'middle',
                           f' data-count="{p["value"]}" data-decimals="1" data-suffix="%"')
                    + text(x, base + 38, p['label'], 'sm', 'middle') + text(x, base + 54, p['time'], 'm mu sm', 'middle') + '</g>')
    for d in spec.get('days', []):
        a, b = xs[d['from']] - gap / 2 + 4, xs[d['to']] + gap / 2 - 4
        body.append(f'  <path class="hair" d="M{a:.1f} {base+64}H{b:.1f}"/>' + text((a + b) / 2, base + 80, d['label'], 'mu sm', 'middle'))
    if m := spec.get('marker'):
        x = (xs[m['after']] + xs[m['after'] + 1]) / 2
        body.append(f'  <g class="st" style="--i:{2*len(points)}"><path class="ink" stroke-dasharray="2 3" d="M{x:.1f} 30V{base}"/>'
                    + text(x - 8, 40, m['label'], 'sm', 'end') + '</g>')
    if not spec.get('plain'):
        body.append(f'  <circle cx="{left+6}" cy="16" r="6" fill="url(#{c}-h)" stroke="{FIELD}" stroke-width="1.5"/>'
                    + text(left + 18, 20, 'tasks the training had seen', 'sm mu')
                    + f'<circle cx="{left+216}" cy="16" r="6" fill="var(--mute,#5f646c)"/>' + text(left + 228, 20, 'untouched model', 'sm mu'))
    story(c, spec['title'], base + 88, body, step=0.22)

def grid(spec, c):
    """One square per task; filled squares count passes (their position means nothing)."""
    body, i = [], 0
    cell, size = 21, 17
    for p in spec['panels']:
        x0, cols = p['x'], p['cols']
        body.append('  ' + text(x0, 18, p['group'], 'sm mu') + text(x0, 38, p['label']))
        for n in range(p['total']):
            x, y = x0 + cell * (n % cols), 52 + cell * (n // cols)
            body.append(f'  <rect x="{x}" y="{y}" width="{size}" height="{size}" rx="2" class="hair"/>')
            if n < p['passed']:
                fill = {'hatched': f'url(#{c}-h)', 'muted': 'var(--mute,#5f646c)', 'solid': FIELD}[p['style']]
                edge = f' stroke="{FIELD}"' if p['style'] == 'hatched' else ''
                body.append(f'  <rect x="{x}" y="{y}" width="{size}" height="{size}" rx="2" fill="{fill}"{edge} class="st" style="--i:{i}"/>')
                i += 1
        pct = f'{100 * p["passed"] / p["total"]:.1f}%'
        body.append('  ' + text(x0, 236, pct, 'm big', extra=f' data-count="{100 * p["passed"] / p["total"]:.1f}" data-decimals="1" data-suffix="%"')
                    + text(x0, 256, f'{p["passed"]} of {p["total"]} tasks', 'm mu sm'))
        i += 8
    body.append(f'  <path class="ink" d="M{spec["divider"]} 4V262"/>')
    body.append(f'  <g class="st" style="--i:{i}"><path class="hair" d="M0 278H720"/>' + text(0, 300, spec['footnote'], 'sm') + '</g>')
    story(c, spec['title'], 310, body, step=0.05)

def dots(spec, c):
    """One dot per run on a shared percentage axis: shows spread, not just a mean.
    A row may add mean (black tick) and band: [low, high] (shaded interval)."""
    lo, hi = spec['min'], spec['max']
    left, right = 230, 690
    at = lambda v: left + (right - left) * (v - lo) / (hi - lo)
    head = 30 if spec.get('key') else 0
    body, y, i = [], 26 + head, 0
    if spec.get('key'):
        body.append('  ' + text(0, 16, spec['key']))
    rows = sum(len(g['rows']) for g in spec['groups'])
    step = spec.get('row', 58)
    height = 26 + head + step * rows + 30 * sum(1 for g in spec['groups'] if g.get('label'))
    for v in range(lo, hi + 1, spec.get('tick', 10)):
        body.append(f'  <path class="hair" d="M{at(v):.1f} {14 + head}V{height}"/>' + text(at(v), height + 18, f'{v}%', 'm mu sm', 'middle'))
    for g in spec['groups']:
        if g.get('label'):
            body.append('  ' + text(0, y + (14 if step < 58 else 4), g['label'], 'sm mu'))
            y += 30
        for r in g['rows']:
            cy = y + 20
            parts = [text(left - 28, cy + 5, r['label'], '', 'end')]
            values = r['values']
            if 'band' in r:
                a, b = r['band']
                parts.append(f'<rect x="{at(a):.1f}" y="{cy-10}" width="{at(b)-at(a):.1f}" height="20" rx="2" fill="{FIELD}" opacity=".18"/>')
            elif len(values) > 1:
                parts.append(f'<path d="M{at(min(values)):.1f} {cy}H{at(max(values)):.1f}" stroke="{FIELD}" stroke-width="2" opacity=".45"/>')
            fill = 'var(--mute,#5f646c)' if r.get('style') == 'muted' else FIELD
            tips = []
            for n, v in enumerate(values):
                name = r['tips'][n] if 'tips' in r else r['label']
                label = f'{name}: {v}%'
                dot = f'<circle class="st" style="--i:{i}" cx="{at(v):.1f}" cy="{cy}" r="{5 if "mean" in r else 7}" fill="{fill}" fill-opacity=".85"/>'
                # shown at once on hover or keyboard focus; drawn after all dots of the row
                parts.append(f'<g class="pt p{n}" tabindex="0" aria-label="{esc(label)}">{dot}</g>')
                tips.append(text(at(v), cy + 25, label, f'tip t{n}', 'middle'))
                i += 1
            if 'mean' in r:
                x = at(r['mean'])
                parts.append(f'<path d="M{x:.1f} {cy-13}V{cy+13}" stroke="var(--ink,#101214)" stroke-width="3" pointer-events="none"/>')
            parts += tips
            lowest, highest = min(values + r.get('band', [])), max(values + r.get('band', []))
            shown = f'{lowest}%' if lowest == highest else f'{lowest} to {highest}%'
            if 'mean' in r:
                shown = f'{r["mean"]}%'
            parts.append(text(at(highest) + 14 if highest < hi - 14 else at(lowest) - 14, cy - 9, shown, 'm sm',
                              'start' if highest < hi - 14 else 'end'))
            body.append('  <g class="row">' + ''.join(parts) + '</g>')
            y += step
    most = max(len(r['values']) for g in spec['groups'] for r in g['rows'])
    style = [f'.{c} .tip{{visibility:hidden;font-size:13px;font-weight:500;pointer-events:none}}', f'.{c} .pt{{cursor:pointer}}']
    style += [f'.{c} .row:has(.p{n}:hover,.p{n}:focus) .t{n}{{visibility:visible}}' for n in range(most)]
    body.insert(0, '  <style>' + ''.join(style) + '</style>')
    story(c, spec['title'], height + 28, body, step=0.14)

def timeline(spec, c):
    """Vertical, so it reads on a phone; a broken line marks a long pause."""
    body, y = [], 20
    for i, e in enumerate(spec['events']):
        if e.get('pause'):
            body.append(f'  <g class="st" style="--i:{i}"><path class="ink" stroke-dasharray="2 5" d="M190 {y-30}V{y+18}"/>'
                        + text(208, y - 4, e['pause'], 'mu sm') + '</g>')
            y += 40
        elif i:
            body.append(f'  <line class="grow ink" x1="190" y1="{y-39}" x2="190" y2="{y-7}" style="--i:{i};transform-origin:190px {y-39}px"/>')
        fill = FIELD if e.get('mark') else 'var(--ink,#101214)'
        body.append(f'  <g class="st" style="--i:{i}">' + text(170, y + 5, e['when'], 'm', 'end')
                    + f'<circle cx="190" cy="{y}" r="7" fill="{fill}"/>' + text(208, y + 5, e['what'])
                    + (text(720, y + 5, e['elapsed'], 'm mu sm', 'end') if e.get('elapsed') else '') + '</g>')
        y += 46
    story(c, spec['title'], y - 20, body, step=0.45)

def waffle(spec, c):
    """One square per item, coloured by part: shows the make-up of a whole."""
    cols, cell, size = 36, 20, 16
    fills = [f'fill="{FIELD}"', 'fill="var(--ink,#101214)"', 'fill="var(--mute,#5f646c)"',
             f'fill="url(#{c}-h)" stroke="{FIELD}"', f'fill="none" stroke="{FIELD}" stroke-width="2"']
    body, n = [], 0
    for i, (p, fill) in enumerate(zip(spec['parts'], fills)):
        x, y = 240 * (i % 3), 4 + 26 * (i // 3)
        name = f'{p["label"]}: {p["value"]}'
        body.append(f'  <rect x="{x + 1}" y="{y + 1}" width="14" height="14" rx="2" {fill}/>' + text(x + 22, y + 13, name, 'sm'))
        squares = ''.join(f'<rect x="{cell * (k % cols) + 1}" y="{64 + cell * (k // cols)}" width="{size}" height="{size}" rx="2" {fill}/>'
                          for k in range(n, n + p['value']))
        body.append(f'  <g class="st" style="--i:{i}"><title>{esc(name)}</title>{squares}</g>')
        n += p['value']
    story(c, spec['title'], 64 + cell * ((n + cols - 1) // cols), body, step=0.45)

def main(path):
    spec = yaml.safe_load(open(path))
    c = 'lfc-' + os.path.basename(path).split('.')[0]
    if spec.get('type'):
        return {'climb': climb, 'grid': grid, 'dots': dots, 'timeline': timeline, 'waffle': waffle}[spec['type']](spec, c)
    top, unit = spec.get('max', 100), spec.get('unit', '')
    span = W - LABEL_W - VALUE_W
    body, y, n = [], 4, 0
    for g in spec['groups']:
        if g.get('label'):
            body.append(f'  <text class="m mu" x="0" y="{y+HEAD/2:.0f}" font-size="14" dominant-baseline="central">{esc(g["label"])}</text>'
                        f'<path class="hair" d="M0 {y+HEAD-6}H{W}"/>')
            y += HEAD
        for r in g['rows']:
            w = span * r['value'] / top
            cy, by = y + ROW / 2, y + (ROW - BAR) / 2
            style = r.get('style', 'solid')
            shown = r.get('display', f'{r["value"]:.1f}{unit}')
            tip = f'{r["label"]}: {shown}' + (f' ({r["note"]})' if r.get('note') else '')
            parts = [f'<title>{esc(tip)}</title>',
                     f'<rect x="0" y="{y}" width="{W}" height="{ROW}" fill="transparent"/>',
                     f'<text x="{LABEL_W-10}" y="{cy}" font-size="15" text-anchor="end" dominant-baseline="central">{esc(r["label"])}</text>']
            if w > 0.5:
                fill = {'muted': 'var(--mute,#5f646c)', 'solid': FIELD, 'hatched': f'url(#{c}-h)'}[style]
                edge = f' stroke="{FIELD}" stroke-width="1.5"' if style == 'hatched' else ''
                parts.append(f'<path d="{bar(LABEL_W, by, w, BAR)}" fill="{fill}"{edge}/>')
            note = f'<tspan class="mu" dx="8" font-size="12">{esc(r["note"])}</tspan>' if r.get('note') else ''
            parts.append(f'<text class="m" x="{LABEL_W+w+8:.1f}" y="{cy}" font-size="14" dominant-baseline="central">{esc(shown)}{note}</text>')
            body.append(f'  <g class="row r{n}">' + ''.join(parts) + '</g>')
            y += ROW
            n += 1
    css = [f'.{c}{{--ink:light-dark(#101214,#eef0f3);--mute:light-dark(#5f646c,#8d939b);--hair:light-dark(#dfe1e5,#2a2e33)}}',
           f'.{c} text{{font-family:Geist,"Helvetica Neue",Arial,sans-serif;fill:var(--ink,#101214)}}',
           f'.{c} .m{{font-family:"Geist Mono",ui-monospace,monospace}}',
           f'.{c} .mu{{fill:var(--mute,#5f646c)}}',
           f'.{c} .hair{{stroke:var(--hair,#dfe1e5);stroke-width:1}}']
    if spec.get('animate'):
        T, step = n * 1.2, 100 / n
        for i in range(n):
            a, b = i * step, (i + 1) * step
            # first cycle reveals nothing: rows are always visible, only emphasis moves
            kf = (f'0%,{max(a-1,0):.2f}%{{opacity:.35}}{a+0.01:.2f}%,{b-1:.2f}%{{opacity:1}}{min(b,100):.2f}%,100%{{opacity:.35}}')
            css.append(f'@keyframes {c}-{i}{{{kf}}}')
            css.append(f'.{c} .r{i}{{animation:{c}-{i} {T:.1f}s linear infinite}}')
        css.append(f'.{c}:hover *{{animation:none!important}}')
        css.append(f'@media (prefers-reduced-motion:reduce){{.{c} *{{animation:none!important}}}}')
    print(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {y+4}" class="lf-diagram {c}" role="img">')
    print(f'  <title>{esc(spec["title"])}</title>')
    print('  <style>\n    ' + '\n    '.join(css) + '\n  </style>')
    print(f'  <defs><pattern id="{c}-h" width="7" height="7" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">'
          f'<line x1="0" y1="0" x2="0" y2="7" stroke="{FIELD}" stroke-width="3"/></pattern></defs>')
    print('\n'.join(body))
    print('</svg>')

if __name__ == '__main__':
    main(sys.argv[1])
