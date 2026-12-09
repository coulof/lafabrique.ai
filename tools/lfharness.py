#!/usr/bin/env python3
"""lfharness — the animated "model against a cluster" scene of "Live, Die, Repeat".

Usage: lfharness.py > assets/diagrams/drawn/ldr-harness-loop.svg

One 14 s loop: reset, break a pod, the model reads and patches it, the verifier
reads the cluster. CSS only; hover or reduced motion shows the static scene.
The network is a schematic: its weights are random (fixed seed), not Qwen's.
"""
import random

C = 'lfh'
T = 14
ORANGE, RED, GREEN = '#f2581d', '#d92d20', '#30ba78'
LAYERS = [(35, 4), (101, 6), (169, 6), (235, 4)]
PULSES = (24, 49)          # % of the loop where the model runs a forward pass
STEPS = [('1 reset', 0, 12), ('2 break', 12, 24), ('3 act', 24, 76), ('4 verify', 76, 100)]

o, css = [], []
A = o.append

def key(name, frames, selector=None):
    """frames: [(percent, 'css')]; the first and last also hold 0% and 100%."""
    f = [(0, frames[0][1])] + frames + [(100, frames[-1][1])]
    css.append(f'@keyframes {C}-{name}{{' + ''.join(f'{p:g}%{{{v}}}' for p, v in f) + '}')
    css.append(f'.{C} {selector or "." + name}{{animation:{C}-{name} {T}s linear infinite}}')

def window(name, a, b, on='opacity:1', off='opacity:0', fade=1, selector=None):
    f = [(max(a - fade, 0), off), (a, on), (b, on)]
    if b < 100: f.append((min(b + fade, 100), off))
    key(name, f, selector)

def text(x, y, s, size=13, cls='', anchor='middle', extra=''):
    A(f'<text class="{cls}" x="{x}" y="{y}" font-size="{size}" text-anchor="{anchor}" dominant-baseline="central"{extra}>{s}</text>')

def chip(cls, cx, cy, label, fill='var(--ink)', ink='var(--bg)', w=128):
    A(f'<g class="{cls}"><rect x="{cx-w/2:g}" y="{cy-13}" width="{w}" height="26" rx="13" style="fill:{fill}"/>')
    text(cx, cy, label, 12, 'm', extra=f' style="fill:{ink}"')
    A('</g>')

# step strip
for i, (label, a, b) in enumerate(STEPS):
    x = i * 192
    A(f'<rect x="{x}" y="0" width="184" height="26" rx="2" class="card"/>')
    A(f'<rect x="{x}" y="23" width="184" height="3" class="bar s{i}" fill="{ORANGE}"/>')
    text(x + 92, 12, label, 13, 'm')
    window(f's{i}', a + 1 if a else 0, b - 1 if b < 100 else 100)

# panels
for x in (0, 490):
    A(f'<rect x="{x}" y="42" width="270" height="296" rx="2" class="card"/>')
text(135, 64, 'Qwen2.5-Coder 1.5B', 15, extra=' font-weight="600"')
text(135, 84, 'weights (schematic)', 12, 'm mu')
text(625, 64, 'kind cluster', 15, extra=' font-weight="600"')
text(625, 84, 'real API server', 12, 'm mu')

# the network: edge width and shade follow the weight, orange positive, grey negative
rng = random.Random(7)
nodes = [[(x, 214 + (j - (n - 1) / 2) * 38) for j in range(n)] for x, n in LAYERS]
glow = []
for i in range(len(nodes) - 1):
    strong = []
    for p in nodes[i]:
        for q in nodes[i + 1]:
            w = rng.uniform(-1, 1)
            col = ORANGE if w > 0 else 'var(--mute)'
            A(f'<path d="M{p[0]} {p[1]:g}L{q[0]} {q[1]:g}" stroke="{col}" stroke-width="{0.4+2.2*abs(w):.2f}" opacity="{0.12+0.55*abs(w):.2f}"/>')
            if abs(w) > 0.7: strong.append(f'M{p[0]} {p[1]:g}L{q[0]} {q[1]:g}')
    glow.append(''.join(strong))
for i, d in enumerate(glow):
    A(f'<path class="flow f{i}" d="{d}" pathLength="1" stroke="{ORANGE}" stroke-width="3" fill="none"/>')
for i, layer in enumerate(nodes):
    for x, y in layer:
        A(f'<circle cx="{x}" cy="{y:g}" r="9" class="cell"/>')
        A(f'<circle cx="{x}" cy="{y:g}" r="9" class="lit l{i}" fill="{ORANGE}"/>')

# forward pass, layer by layer
for i in range(len(nodes)):
    f = []
    for start in PULSES:
        a = start + i * 1.8
        f += [(a, 'opacity:0'), (a + 0.8, 'opacity:1'), (a + 3, 'opacity:0')]
    key(f'l{i}', f)
for i in range(len(glow)):
    f = []
    for start in PULSES:
        a = start + i * 1.8 + 0.6
        f += [(a, 'opacity:0;stroke-dashoffset:.35'), (a + 0.3, 'opacity:.9'), (a + 2.4, 'opacity:.9;stroke-dashoffset:-1'),
              (a + 2.7, 'opacity:0;stroke-dashoffset:-1')]
    key(f'f{i}', f)

# cluster: API server and three pods, the middle one breaks
A('<rect x="545" y="106" width="160" height="34" rx="2" class="cell"/>')
text(625, 123, 'API server', 13, 'm')
for x in (553, 625, 697):
    A(f'<path class="wire" d="M625 140V164H{x}V190"/>')

def pod(x, fill, cls, mark):
    pts = ' '.join(f'{x+dx},{222+dy}' for dx, dy in ((0, -30), (26, -15), (26, 15), (0, 30), (-26, 15), (-26, -15)))
    A(f'<g class="{cls}"><polygon points="{pts}" style="fill:{fill}"/>')
    text(x, 222, mark, 15 if len(mark) == 1 else 12, 'm', extra=' style="fill:#0f1115" font-weight="600"' if fill != RED else ' style="fill:#fff" font-weight="600"')
    A('</g>')

A('<g class="pods">')
pod(553, GREEN, 'ok1', '✓')
pod(697, GREEN, 'ok2', '✓')
pod(625, RED, 'bad', '✕')
pod(625, GREEN, 'fixed', '✓')
A('</g>')
for x, n in ((553, 'api'), (625, 'web'), (697, 'db')):
    text(x, 266, n, 12, 'm mu')
chip('bad', 625, 306, 'web 0/1 CrashLoop', RED, '#fff', 170)
chip('fixed', 625, 306, 'web 1/1 Running', GREEN, '#0f1115', 170)
key('pods', [(7, 'opacity:0'), (13, 'opacity:0'), (15, 'opacity:1')])
key('bad', [(18, 'opacity:0'), (19, 'opacity:1'), (65, 'opacity:1'), (66, 'opacity:0')])
key('fixed', [(65, 'opacity:0'), (66, 'opacity:1'), (99, 'opacity:1'), (100, 'opacity:0')])

# traffic between the two
for y, d in ((168, 'M272 168H486'), (260, 'M488 260H274')):
    A(f'<path class="wire strong" d="{d}" marker-end="url(#{C}-ah)"/>')
chip('still', 380, 168, 'kubectl')
chip('still', 380, 260, 'output', 'var(--bg)', 'var(--ink)')
key('still', [(0, 'opacity:0'), (100, 'opacity:0')])
for name, y, label, a, b, back in (('c1', 168, 'get pods', 32, 39, False), ('r1', 260, 'web: CrashLoop', 41, 48, True),
                                   ('c2', 168, 'patch deploy web', 57, 65, False), ('r2', 260, 'web patched', 67, 74, True)):
    chip(f'move {name}', 380, y, label, 'var(--bg)' if back else 'var(--ink)', 'var(--ink)' if back else 'var(--bg)')
    s, e = (45, -45) if back else (-45, 45)
    key(name, [(a - 0.5, f'opacity:0;transform:translateX({s}px)'), (a, f'opacity:1;transform:translateX({s}px)'),
               (b, f'opacity:1;transform:translateX({e}px)'), (b + 0.5, f'opacity:0;transform:translateX({e}px)')])

# verifier reads the cluster, not the model
A(f'<path class="wire strong" d="M625 338V364" marker-end="url(#{C}-ah)"/>')
A('<rect x="490" y="366" width="270" height="56" rx="2" class="card"/>')
A(f'<rect x="490" y="366" width="270" height="56" rx="2" class="scan" fill="none" stroke="{ORANGE}" stroke-width="2.5"/>')
A('<g class="lens" fill="none" stroke="var(--ink)" stroke-width="2.5"><circle cx="513" cy="391" r="9"/><path d="M519 398l8 8"/></g>')
text(540, 385, 'Verifier reads state', 15, anchor='start')
text(540, 405, "not the model's answer", 12, 'm mu', 'start')
A(f'<path class="wire strong" d="M488 394H274" marker-end="url(#{C}-ah)"/>')
A(f'<g class="verdict"><rect x="60" y="371" width="212" height="46" rx="2" fill="{ORANGE}"/>')
for cls, label in (('either', 'PASS OR FAIL'), ('pass', '✓ PASS')):
    text(166, 394, label, 14, f'm {cls}', extra=' style="fill:#0f1115" font-weight="600" letter-spacing="0.06em"')
A('</g>')
window('scan', 77, 86)
key('lens', [(76, 'transform:translateX(0)'), (81, 'transform:translateX(5px)'), (86, 'transform:translateX(0)')])
key('verdict', [(1, 'opacity:.3'), (86, 'opacity:.3'), (88, 'opacity:1'), (99, 'opacity:1'), (100, 'opacity:.3')])
key('either', [(86, 'opacity:1'), (87, 'opacity:0'), (99, 'opacity:0'), (100, 'opacity:1')])
key('pass', [(86, 'opacity:0'), (87, 'opacity:1'), (99, 'opacity:1'), (100, 'opacity:0')])

base = [
    f'.{C}{{--ink:light-dark(#101214,#eef0f3);--mute:light-dark(#5f646c,#8d939b);--bg:light-dark(#ffffff,#101214);--card:light-dark(#f2f3f5,#1a1d21)}}',
    f'.{C} text{{font-family:Geist,"Helvetica Neue",Arial,sans-serif;fill:var(--ink)}}',
    f'.{C} .m{{font-family:"Geist Mono",ui-monospace,monospace}}',
    f'.{C} .mu{{fill:var(--mute)}}',
    f'.{C} .card{{fill:var(--card)}}',
    f'.{C} .cell{{fill:var(--bg);stroke:var(--ink);stroke-width:1.5}}',
    f'.{C} .wire{{fill:none;stroke:var(--mute);stroke-width:1}}',
    f'.{C} .strong{{stroke:var(--ink);stroke-width:1.5}}',
    f'.{C} .flow{{stroke-dasharray:.35 1;stroke-linecap:round}}',
    # static scene: what hover and reduced motion show
    f'.{C} .bar,.{C} .lit,.{C} .flow,.{C} .move,.{C} .fixed,.{C} .scan,.{C} .pass{{opacity:0}}',
]
stop = [f'.{C}:hover *{{animation:none!important}}',
        f'@media (prefers-reduced-motion:reduce){{.{C} *{{animation:none!important}}}}']

print(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="-4 -4 768 430" class="lf-diagram {C}" role="img">')
print('  <title>The evaluation harness: a pod breaks, the model reads and patches it with kubectl, the verifier reads the cluster state</title>')
print('  <style>\n    ' + '\n    '.join(base + css + stop) + '\n  </style>')
print(f'  <defs><marker id="{C}-ah" viewBox="0 0 10 10" refX="10" refY="5" markerWidth="6" markerHeight="6" orient="auto"><path d="M0 0L10 5L0 10z" fill="var(--ink)"/></marker></defs>')
print('\n'.join(o))
print('</svg>')
