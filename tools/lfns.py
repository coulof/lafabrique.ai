#!/usr/bin/env python3
"""lfns — la fabrique "north/south flow" diagrams from YAML.

One template, many figures: a central column of blocks (client, gateway, router, switch, VM...),
an ingress line on the left, an egress line on the right, stations where packets are rewritten
or rerouted, and packet headers before/after. Every figure gets the same light animation:
one flow at a time, the packet is hollow until it is rewritten, then filled; hover or
reduced motion shows the complete static diagram.

Usage: tools/lfns.py spec.yaml [more.yaml ...]   -> writes <id>.svg next to each spec (or to --out DIR)
"""
import sys, os, html, yaml

XI, XO, CX = 200, 760, 480          # ingress x, egress x, centre column x
TOP_Y = 75                          # where flows meet the client block

def esc(s): return html.escape(str(s), quote=False)

def style(c):
    return f'''  <style>
    .{c}{{--ink:light-dark(#101214,#eef0f3);--mute:light-dark(#5f646c,#8d939b);--bg:light-dark(#ffffff,#101214);--card:light-dark(#f2f3f5,#1a1d21);--blk:light-dark(#ffffff,#22262c)}}
    .{c} text{{font-family:Geist,"Helvetica Neue",Arial,sans-serif;fill:var(--ink,#101214)}}
    .{c} .lf-m{{font-family:"Geist Mono",ui-monospace,monospace}}
    .{c} .lf-mu{{fill:var(--mute,#5f646c)}}
    .{c} .lf-n{{font-size:15px;font-weight:500;letter-spacing:-0.01em}}
    .{c} .lf-d{{font-size:12px}}
    .{c} .lf-card{{fill:var(--card,#f2f3f5)}}
    .{c} .lf-blk{{fill:var(--blk,#ffffff)}}
    .{c} .lf-link{{stroke:var(--ink,#101214);stroke-width:1.5;fill:none}}
    .{c} .lf-dash{{stroke:var(--mute,#5f646c);stroke-width:1.5;stroke-dasharray:4 4;fill:none}}
    .{c} .lf-pk{{opacity:0;fill:var(--bg,#ffffff);offset-rotate:0deg}}
    .{c} .lf-step{{transform-box:fill-box;transform-origin:center}}
'''

def block(b):
    x, w = b.get('x', 300), b.get('w', 360)
    y, h = b['y'], b['h']
    fill = b.get('fill', 'blk')
    rect = (f'<rect class="lf-{fill}" x="{x}" y="{y}" width="{w}" height="{h}" rx="2"/>' if fill in ('card', 'blk')
            else f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="2" fill="{fill}"/>')
    on = b.get('on', b.get(True))  # YAML 1.1 reads a bare 'on' key as True
    lh = {'n': 21, 'm': 18}
    lines = b['lines']
    cy = y + h / 2 - sum(lh[k] for _, k in lines) / 2
    out = [rect]
    for t, k in lines:
        cls = 'lf-n' if k == 'n' else 'lf-m lf-d'
        st = f' style="fill:{on}"' if on else ''
        out.append(f'<text class="{cls}" x="{x+w/2}" y="{cy+lh[k]/2:.1f}" text-anchor="middle" dominant-baseline="central"{st}>{esc(t)}</text>')
        cy += lh[k]
    return f'  <g id="{b["id"]}">' + ''.join(out) + '</g>'

def flow_geometry(f):
    """path, length, and distance along the path for a given y (station)"""
    left = f['side'] == 'left'
    x, edge = (XI, 300) if left else (XO, 660)
    yb = f['end_y']
    if left:   # client -> down -> VM
        d = f'M{edge} {TOP_Y}H{x}V{yb}H{edge}'
        dist = lambda y: (edge - x) + (y - TOP_Y)
    else:      # VM -> up -> client
        d = f'M{edge} {yb}H{x}V{TOP_Y}H{edge}'
        dist = lambda y: (x - edge) + (yb - y)
    total = abs(edge - x) * 2 + (yb - TOP_Y)
    return d, total, dist, x, edge

def pct(v): return f'{v:.2f}%'

def build(spec):
    c = 'lf-' + spec['id']
    flows = spec['flows']
    active = [f for f in flows if not f.get('disabled')]
    n = len(active)
    T = 4 * n
    css, body = [], []
    body.append(f'  <g id="transit"><rect class="lf-card" x="20" y="150" width="920" height="40" rx="3"/>'
                f'<text class="lf-m lf-d lf-mu" x="{CX}" y="170" text-anchor="middle" dominant-baseline="central">{esc(spec["transit"])}</text></g>')
    body.append(f'  <g id="vpc"><rect class="lf-card" x="20" y="230" width="920" height="{spec["vpc"]["height"]}" rx="3"/>'
                f'<text class="lf-m lf-d lf-mu" x="40" y="256">{esc(spec["vpc"]["label"])}</text></g>')
    body.append('  <path class="lf-link" d="' + ''.join(f'M{CX} {a}V{b}' for a, b in spec['links']) + '"/>')

    # flow lines first (blocks sit on top)
    for f in flows:
        d, total, dist, x, edge = flow_geometry(f)
        col = f.get('color', 'var(--mute,#5f646c)')
        fid = f['id']
        if f.get('disabled'):
            body.append(f'  <g id="{fid}"><path class="lf-dash" d="{d}"/></g>')
            continue
        i = active.index(f)
        tip = (f'M300 {f["end_y"]}l-18 -10v20z' if f['side'] == 'left' else f'M660 {TOP_Y}l18 -10v20z')
        dl = d.rsplit('H', 1)[0] + f'H{edge - 16 if f["side"] == "left" else edge + 16}'
        body.append(f'  <g id="{fid}" class="lf-lane-{fid}"><path d="{dl}" fill="none" stroke="{col}" stroke-width="5" stroke-linejoin="round"/><path d="{tip}" fill="{col}"/></g>')

    for b in spec['blocks']:
        body.append(block(b))

    # stations, headers, names; animation keyframes per flow
    for f in flows:
        fid, side = f['id'], f['side']
        d, total, dist, x, edge = flow_geometry(f)
        col = f.get('color', 'var(--mute,#5f646c)')
        anchor, tx, hx = ('end', x - 22, x - 16) if side == 'left' else ('start', x + 22, x + 16)
        dis = f.get('disabled')
        if not dis:
            i = active.index(f)
            g0 = i * 100 / n
            L = lambda p: g0 + p / n          # local percent -> global percent
            appear, travel_end = 4, 80
            at = lambda y: L(appear + (travel_end - appear) * dist(y) / total)
            rw = [s for s in f.get('stations', []) if s.get('kind') == 'rewrite']
            r_at = at(rw[0]['y']) if rw else None
        parts = []
        for s in f.get('stations', []):
            y, kind = s['y'], s.get('kind', 'rewrite')
            scol = col if kind == 'rewrite' else ('var(--ink,#101214)' if kind == 'policy' else 'var(--mute,#5f646c)')
            dash = ' stroke-dasharray="4 3"' if kind == 'none' else ''
            stcls = ''
            if not dis:
                k = f'{c}-st-{fid}-{y}'
                p = at(y)
                css.append(f'    @keyframes {k}{{0%,{pct(p-1)}{{transform:scale(1)}}{pct(p+1)}{{transform:scale(1.4)}}{pct(p+4)},100%{{transform:scale(1)}}}}')
                css.append(f'    .{c} .lf-st-{fid}-{y}{{animation:{k} {T}s ease-out infinite}}')
                stcls = f' class="lf-step lf-st-{fid}-{y}"'
            parts.append(f'<circle{stcls} cx="{x}" cy="{y}" r="11" fill="var(--bg,#fff)" stroke="{scol}" stroke-width="4"{dash}/>')
            mu = ' lf-mu' if kind == 'none' else ''
            if s.get('sub'):
                parts.append(f'<text class="lf-n{mu}" x="{tx}" y="{y-8}" text-anchor="{anchor}" dominant-baseline="central">{esc(s["label"])}</text>'
                             f'<text class="lf-m lf-d lf-mu" x="{tx}" y="{y+12}" text-anchor="{anchor}" dominant-baseline="central">{esc(s["sub"])}</text>')
            else:
                parts.append(f'<text class="lf-n{mu}" x="{tx}" y="{y}" text-anchor="{anchor}" dominant-baseline="central">{esc(s["label"])}</text>')
        for h in f.get('headers', []):
            hcls = ''
            if h.get('after') and not dis and r_at is not None:
                k = f'{c}-after-{fid}'
                css.append(f'    @keyframes {k}{{0%,{pct(r_at)}{{opacity:.15}}{pct(r_at+3)},100%{{opacity:1}}}}')
                css.append(f'    .{c} .lf-after-{fid}{{animation:{k} {T}s linear infinite}}')
                hcls = f' lf-after-{fid}'
            parts.append(f'<text class="lf-m lf-d{hcls}" x="{hx}" y="{h["y"]}" text-anchor="{anchor}" dominant-baseline="central">{esc(h["text"])}</text>')
        nm = ' lf-mu' if dis else ''
        parts.append(f'<text class="lf-n{nm}" x="{hx}" y="60" text-anchor="{anchor}" dominant-baseline="central">{esc(f["name"])}</text>'
                     f'<text class="lf-m lf-d lf-mu" x="{hx}" y="80" text-anchor="{anchor}" dominant-baseline="central">{esc(f["sub"])}</text>')
        lane = '' if dis else f' class="lf-lane-{fid}"'
        body.append(f'  <g id="{fid}-labels"{lane}>' + ''.join(parts) + '</g>')

        if not dis:
            # lane focus (only when there is more than one active flow)
            if n > 1:
                k = f'{c}-focus-{fid}'
                a, z = L(0), L(100)
                kf = (f'0%,{pct(max(z-2,0))}{{opacity:1}}{pct(z)},{pct(100-2)}{{opacity:.3}}100%{{opacity:1}}' if a == 0
                      else f'0%,{pct(a-2)}{{opacity:.3}}{pct(a)},{pct(min(z,100)-2)}{{opacity:1}}{pct(min(z,100))},100%{{opacity:.3}}')
                css.append(f'    @keyframes {k}{{{kf}}}')
                css.append(f'    .{c} .lf-lane-{fid}{{animation:{k} {T}s linear infinite}}')
            # packet
            k = f'{c}-pk-{fid}'
            r = r_at if r_at is not None else L(travel_end)
            css.append(f'    @keyframes {k}{{0%,{pct(L(appear)-1)}{{opacity:0;offset-distance:0%;fill:var(--bg,#ffffff)}}'
                       f'{pct(L(appear))}{{opacity:1;offset-distance:0%;fill:var(--bg,#ffffff)}}{pct(r-0.5)}{{fill:var(--bg,#ffffff)}}'
                       f'{pct(r+1)}{{fill:{col}}}{pct(L(travel_end))}{{opacity:1;offset-distance:100%;fill:{col}}}'
                       f'{pct(L(travel_end)+3)},100%{{opacity:0;offset-distance:100%;fill:{col}}}}}')
            css.append(f'    .{c} .lf-pk-{fid}{{animation:{k} {T}s linear infinite}}')
            body.append(f'  <rect class="lf-pk lf-pk-{fid}" x="-9" y="-9" width="18" height="18" rx="2" stroke="{col}" stroke-width="4" style="offset-path:path(\'{d}\')"/>')

    css.append(f'    .{c}:hover *{{animation:none!important}}')
    css.append(f'    .{c}:hover .lf-pk{{opacity:0}}')
    css.append(f'    @media (prefers-reduced-motion:reduce){{.{c} *{{animation:none!important}}.{c} .lf-pk{{opacity:0}}}}')
    H = spec['height']
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 960 {H}" class="lf-diagram {c}" role="img">\n'
            f'  <title>{esc(spec["title"])}</title>\n' + style(c) + '\n'.join(css) + '\n  </style>\n' + '\n'.join(body) + '\n</svg>\n')

if __name__ == '__main__':
    args = sys.argv[1:]
    out = None
    if '--out' in args:
        i = args.index('--out'); out = args[i + 1]; del args[i:i + 2]
    for p in args:
        spec = yaml.safe_load(open(p))
        dst = os.path.join(out or os.path.dirname(p) or '.', f'kube-ovn-vpc-{spec["id"]}.svg' if 'file' not in spec else spec['file'])
        open(dst, 'w').write(build(spec))
        print('wrote', dst)
