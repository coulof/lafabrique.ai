#!/usr/bin/env python3
"""lfdiagram — la fabrique decision/flow diagrams from a small YAML spec.

Usage: lfdiagram.py diagram.yaml > diagram.svg

Spec:
  width: 960
  nodes:
    <id>: {text: "line 1\\nline 2", sub: "mono line", kind: question|outcome,
           color: eg|ovn|nat|..., at: [cx, cy], strong: true}
  edges:
    - {from: a, to: b, label: "yes", route: down|side, fx: 0, tx: 0}
      down: leave a's bottom, turn halfway, enter b's top
      side: leave a's bottom, turn at b's centre line, enter b's side
      fx / tx: horizontal offset of the start / end port

House rules: no borders, questions on the card grey, outcomes as solid
colour blocks, all text centred both ways, Geist + Geist Mono, 1.5 px lines.
Blocks of one kind share one size, computed from the longest text.
The SVG is plain and grouped by node and edge id so it stays hand-editable.
"""
import sys, html, yaml

COLORS = {'eg': ('#0b5f7a', '#ffffff'), 'ovn': ('#30ba78', '#0f1115'), 'nat': ('#2c46d1', '#ffffff'),
          'ai': ('#f2581d', '#0f1115'), 'sto': ('#d4f04c', '#0f1115'), 'tool': ('#c7b9f7', '#1f1446'),
          'k8s': ('#1c1f24', '#ffffff')}
FS_Q, FS_O, FS_SUB, FS_LAB = 15, 13, 11.5, 12
LH = 1.3
PADX, PADY = 22, 16

def esc(s): return html.escape(str(s), quote=False)

def text_w(line, fs, mono=False, track=0.0):
    return len(line) * fs * (0.6 + track if mono else 0.53)

def size(n):
    lines = n['text'].split('\n')
    if n.get('kind') == 'outcome':
        w = max(text_w(l, FS_O, True, 0.06) for l in lines)
        h = len(lines) * FS_O * LH
    else:
        w = max(text_w(l, FS_Q) for l in lines)
        h = len(lines) * FS_Q * LH
    if n.get('sub'):
        w = max(w, text_w(n['sub'], FS_SUB, True))
        h += FS_SUB * LH + 4
    return w + 2 * PADX, h + 2 * PADY

def main(path):
    spec = yaml.safe_load(open(path))
    nodes, edges = spec['nodes'], spec.get('edges', [])
    # uniform size per kind
    dims = {}
    for kind in ('question', 'outcome'):
        ids = [k for k, n in nodes.items() if n.get('kind', 'question') == kind]
        if not ids: continue
        W = max(size(nodes[k])[0] for k in ids); H = max(size(nodes[k])[1] for k in ids)
        W = max(W, spec.get('min_w', {}).get(kind, 0))
        for k in ids: dims[k] = (W, H)
    box = {k: (n['at'][0] - dims[k][0] / 2, n['at'][1] - dims[k][1] / 2, dims[k][0], dims[k][1]) for k, n in nodes.items()}

    xs = [b[0] for b in box.values()] + [b[0] + b[2] for b in box.values()]
    ys = [b[1] for b in box.values()] + [b[1] + b[3] for b in box.values()]
    pad = 8
    x0, y0, x1, y1 = min(xs) - pad, min(ys) - pad, max(xs) + pad, max(ys) + pad

    o = []
    A = o.append
    A(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{x0:.0f} {y0:.0f} {x1-x0:.0f} {y1-y0:.0f}" class="lf-diagram" role="img">')
    if spec.get('title'): A(f'  <title>{esc(spec["title"])}</title>')
    A('  <style>')
    A('    .lf-diagram{--ink:light-dark(#101214,#eef0f3);--mute:light-dark(#5f646c,#8d939b);--bg:light-dark(#ffffff,#101214);--card:light-dark(#f2f3f5,#1a1d21)}')
    A('    .lf-diagram text{font-family:Geist,"Helvetica Neue",Arial,sans-serif;fill:var(--ink,#101214)}')
    A('    .lf-diagram .m{font-family:"Geist Mono",ui-monospace,monospace}')
    A('    .lf-diagram .edge{fill:none;stroke:var(--ink,#101214);stroke-width:1.5}')
    A('    .lf-diagram .label rect{fill:var(--bg,#ffffff)} .lf-diagram .label text{fill:var(--mute,#5f646c)}')
    A('    .lf-diagram .q rect{fill:var(--card,#f2f3f5)}')
    A('  </style>')
    A('  <defs><marker id="lf-ah" viewBox="0 0 10 10" refX="10" refY="5" markerWidth="6" markerHeight="6" orient="auto"><path d="M0 0L10 5L0 10z" fill="var(--ink,#101214)"/></marker></defs>')

    # edges
    A('  <!-- edges: edit the d attribute to reroute; labels sit on the line -->')
    for e in edges:
        a, b = box[e['from']], box[e['to']]
        sx = a[0] + a[2] / 2 + e.get('fx', 0); sy = a[1] + a[3]
        tx = b[0] + b[2] / 2 + e.get('tx', 0)
        route = e.get('route', 'down')
        if route == 'down':
            ty = b[1]; my = e.get('my', (sy + ty) / 2)
            pts = [(sx, sy), (sx, my), (tx, my), (tx, ty)] if abs(sx - tx) > 0.5 else [(sx, sy), (tx, ty)]
            lx, ly = ((sx + tx) / 2, my) if abs(sx - tx) > 0.5 else (sx, (sy + ty) / 2)
        else:
            cy = b[1] + b[3] / 2
            ex = b[0] if sx < b[0] else b[0] + b[2]
            pts = [(sx, sy), (sx, cy), (ex, cy)]
            lx, ly = sx, (sy + cy) / 2
        if 'label_at' in e: lx, ly = e['label_at']
        d = 'M' + ' L'.join(f'{x:.1f} {y:.1f}' for x, y in pts)
        eid = f"{e['from']}-{e['to']}"
        A(f'  <g id="edge-{eid}">')
        A(f'    <path class="edge" d="{d}" marker-end="url(#lf-ah)"/>')
        if e.get('label'):
            w = text_w(e['label'], FS_LAB, True) + 12
            A(f'    <g class="label"><rect x="{lx-w/2:.1f}" y="{ly-10:.1f}" width="{w:.1f}" height="20"/>'
              f'<text class="m" x="{lx:.1f}" y="{ly:.1f}" font-size="{FS_LAB}" text-anchor="middle" dominant-baseline="central">{esc(e["label"])}</text></g>')
        A('  </g>')

    # nodes
    A('  <!-- nodes: move a block by changing its rect x/y and the text x/y together -->')
    for k, n in nodes.items():
        x, y, w, h = box[k]
        cx, cy = x + w / 2, y + h / 2
        outcome = n.get('kind') == 'outcome'
        lines = n['text'].split('\n')
        if outcome:
            fill, on = COLORS.get(n.get('color'), (n.get('color', '#101214'), '#ffffff'))
            fs, cls, extra = FS_O, ' class="m"', ' letter-spacing="0.06em"'
            A(f'  <g id="node-{k}" class="o">')
            A(f'    <rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="2" fill="{fill}"/>')
            col = f' style="fill:{on}"'
        else:
            fs, cls, extra = FS_Q, '', ' font-weight="500"' if n.get('strong') else ''
            A(f'  <g id="node-{k}" class="q">')
            A(f'    <rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="2"/>')
            col = ''
        block = [(l, fs, cls, extra, col) for l in lines]
        if n.get('sub'):
            subcol = f' style="fill:{on};opacity:.75"' if outcome else ' style="fill:var(--mute,#5f646c)"'
            block.append((n['sub'], FS_SUB, ' class="m"', '', subcol))
        total = sum(b[1] * LH for b in block) + (4 if n.get('sub') else 0)
        ty = cy - total / 2
        for i, (l, f, c, ex, cl) in enumerate(block):
            if n.get('sub') and i == len(block) - 1: ty += 4
            A(f'    <text{c} x="{cx:.1f}" y="{ty + f*LH/2:.1f}" font-size="{f}" text-anchor="middle" dominant-baseline="central"{ex}{cl}>{esc(l)}</text>')
            ty += f * LH
        A('  </g>')
    A('</svg>')
    print('\n'.join(o))

if __name__ == '__main__':
    main(sys.argv[1])
