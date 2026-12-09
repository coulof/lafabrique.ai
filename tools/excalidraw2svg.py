#!/usr/bin/env python3
"""excalidraw2svg — render an Excalidraw scene in the la fabrique house style.

Usage: excalidraw2svg.py scene.excalidraw [--keep-title] > diagram.svg
Accepts a .excalidraw file or an Excalidraw clipboard JSON.

House style:
- Geist for text, Geist Mono for edge labels and UPPERCASE outcome labels
- square corners (2px), 1.5px strokes, no hand-drawn roughness
- decisions: white box with ink hairline
- outcomes (any non-ink stroke colour): solid family colour field
- free text >= 24px is treated as the diagram title and dropped (it belongs in the figure caption); --keep-title keeps it
- colours go through CSS variables so the inline SVG follows light/dark mode
"""
import json, sys, html

INK = {'#0c322c', '#000000', '#1e1e1e', '#101214'}
# Excalidraw stroke colour -> house token (CSS var, fallback)
PALETTE = {
    '#30ba78': ('--lf-linux', '#30ba78'),   # Linux / SUSE green
    '#2453ff': ('--lf-virt', '#2c46d1'),    # cobalt
    '#192072': ('--lf-net', '#0b5f7a'),     # petrol
}
ON = {'--lf-linux': '#0f1115', '--lf-virt': '#ffffff', '--lf-net': '#ffffff'}

def tok(color):
    c = (color or '').lower()
    if c in INK or c == 'transparent':
        return None
    return PALETTE.get(c, ('--lf-accent', c))

def esc(s): return html.escape(str(s), quote=True)

def main(path, keep_title=False):
    data = json.load(open(path))
    els = [e for e in data['elements'] if not e.get('isDeleted')]
    if not keep_title:
        els = [e for e in els if not (e['type'] == 'text' and not e.get('containerId') and e['fontSize'] >= 24)]
    by_id = {e['id']: e for e in els}

    xs, ys = [], []
    for e in els:
        if e['type'] == 'arrow':
            for px, py in e['points']:
                xs.append(e['x'] + px); ys.append(e['y'] + py)
        else:
            xs += [e['x'], e['x'] + e['width']]; ys += [e['y'], e['y'] + e['height']]
    pad = 24
    x0, y0 = min(xs) - pad, min(ys) - pad
    W, H = max(xs) - x0 + pad, max(ys) - y0 + pad

    out = []
    A = out.append
    A(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{x0:.0f} {y0:.0f} {W:.0f} {H:.0f}" class="lf-diagram" role="img">')
    A('<style>.lf-diagram{--lf-ink:light-dark(#101214,#eef0f3);--lf-bg:light-dark(#ffffff,#101214);--lf-mute:light-dark(#5f646c,#8d939b);'
      '--lf-linux:#30ba78;--lf-virt:#2c46d1;--lf-net:#0b5f7a;font-family:Geist,"Helvetica Neue",Arial,sans-serif}'
      '.lf-diagram .m{font-family:"Geist Mono",ui-monospace,monospace}</style>')
    A('<defs><marker id="lf-ah" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">'
      '<path d="M0 0L10 5L0 10z" fill="context-stroke"/></marker></defs>')

    # arrows first (under boxes)
    for e in els:
        if e['type'] != 'arrow':
            continue
        t = tok(e['strokeColor'])
        col = f'var({t[0]},{t[1]})' if t else 'var(--lf-ink)'
        pts = ' '.join(f"{e['x']+px:.1f},{e['y']+py:.1f}" for px, py in e['points'])
        mk = ' marker-end="url(#lf-ah)"' if e.get('endArrowhead') else ''
        A(f'<polyline points="{pts}" fill="none" stroke="{col}" stroke-width="1.5" stroke-linejoin="miter"{mk}/>')

    # boxes
    fills = {}
    for e in els:
        if e['type'] not in ('rectangle', 'diamond', 'ellipse'):
            continue
        t = tok(e['strokeColor'])
        x, y, w, h = e['x'], e['y'], e['width'], e['height']
        if t:  # outcome: solid field
            fills[e['id']] = ON.get(t[0], '#ffffff')
            A(f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="2" fill="var({t[0]},{t[1]})"/>')
        else:  # decision
            sw = 1.5 if e.get('strokeWidth', 1) >= 2 else 1
            A(f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="2" fill="var(--lf-bg)" stroke="var(--lf-ink)" stroke-width="{sw}"/>')

    # text
    for e in els:
        if e['type'] != 'text':
            continue
        lines = e['text'].split('\n')
        fs = e['fontSize']
        cont = by_id.get(e.get('containerId'))
        lh = fs * 1.25
        if cont and cont['type'] == 'arrow':
            # edge label: mono, knocked out of the line
            t = tok(cont['strokeColor'])
            col = f'var({t[0]},{t[1]})' if t else 'var(--lf-ink)'
            cx, cy = e['x'] + e['width'] / 2, e['y'] + e['height'] / 2
            wlab = len(e['text']) * fs * 0.62 + 10
            A(f'<rect x="{cx-wlab/2:.1f}" y="{cy-fs*0.75:.1f}" width="{wlab:.1f}" height="{fs*1.5:.1f}" fill="var(--lf-bg)"/>')
            A(f'<text class="m" x="{cx:.1f}" y="{cy:.1f}" font-size="{fs*0.8:.1f}" fill="{col}" text-anchor="middle" dominant-baseline="central">{esc(e["text"])}</text>')
            continue
        if cont:
            cx = cont['x'] + cont['width'] / 2
            cy = cont['y'] + cont['height'] / 2
            outcome = cont['id'] in fills
            fill = fills.get(cont['id'], 'var(--lf-ink)')
            cls = ' class="m"' if outcome else ''
            size = fs * (0.82 if outcome else 1.0)
            ls = ' letter-spacing="0.06em"' if outcome else ' letter-spacing="-0.01em"'
            weight = ' font-weight="500"' if (cont.get('strokeWidth', 1) >= 2 and not outcome) else ''
            top = cy - (len(lines) - 1) * size * 1.25 / 2
            A(f'<text{cls} x="{cx:.1f}" font-size="{size:.1f}" fill="{fill}" text-anchor="middle"{ls}{weight}>' +
              ''.join(f'<tspan x="{cx:.1f}" y="{top + i*size*1.25:.1f}" dominant-baseline="central">{esc(l)}</tspan>' for i, l in enumerate(lines)) + '</text>')
            continue
        # free text: headings (>=24px) in Geist 500, small labels in Geist Mono muted
        heading = fs >= 24
        cls = '' if heading else ' class="m"'
        size = fs * (1.0 if heading else 0.8)
        fill = 'var(--lf-ink)' if heading else 'var(--lf-mute)'
        extra = ' font-weight="500" letter-spacing="-0.03em"' if heading else ''
        A(f'<text{cls} x="{e["x"]:.1f}" font-size="{size:.1f}" fill="{fill}"{extra}>' +
          ''.join(f'<tspan x="{e["x"]:.1f}" y="{e["y"] + (i+0.5)*lh:.1f}" dominant-baseline="central">{esc(l)}</tspan>' for i, l in enumerate(lines)) + '</text>')

    A('</svg>')
    print('\n'.join(out))

if __name__ == '__main__':
    main(sys.argv[1], '--keep-title' in sys.argv)
