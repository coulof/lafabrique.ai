#!/usr/bin/env python3
"""lfprecision — animated "same adapter, two bases" scene of "Live, Die, Repeat".

Usage: lfprecision.py > assets/diagrams/drawn/ldr-precision.svg

One 12 s loop: the adapter grows on a 4-bit base, answers there, then moves to a
bf16 base and answers nothing. CSS only; hover or reduced motion shows the static
scene. Scores are from llm-k8s commit c2b14e4 (27 dev tasks). Weights are a
sketch (fixed seed), and the number line is an illustration of the likely cause,
not a measurement.
"""
import random
import lfhover

C = 'lfp'
T = 12
SHIFT = 388                 # left panel to right panel
ORANGE, GREEN, RED = '#f2581d', '#30ba78', '#d92d20'
o, css = [], []
A = o.append

def key(name, frames):
    """frames: [(percent, 'css')]; the first and last also hold 0% and 100%."""
    f = [(0, frames[0][1])] + frames + [(100, frames[-1][1])]
    f = dict((f'{p:g}', v) for p, v in f)
    css.append(f'@keyframes {C}-{name}{{' + ''.join(f'{p}%{{{v}}}' for p, v in f.items()) + '}')
    css.append(f'.{C} .{name}{{animation:{C}-{name} {T}s linear infinite}}')

def appear(name, a, until=97):
    key(name, [(a - 2, 'opacity:0'), (a, 'opacity:1'), (until, 'opacity:1'), (until + 2, 'opacity:0')])

def text(x, y, s, size=13, cls='', anchor='middle', extra=''):
    A(f'<text class="{cls}" x="{x}" y="{y}" font-size="{size}" text-anchor="{anchor}" dominant-baseline="central"{extra}>{s}</text>')

def box(x, y, w, h, cls='card'):
    A(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="2" class="{cls}"/>')

for i, (label, a, b) in enumerate((('1 train on 4-bit', 0, 34), ('2 load on 4-bit', 34, 64), ('3 load on bf16', 64, 100))):
    x = i * 256
    box(x, 0, 248, 26)
    A(f'<rect x="{x}" y="23" width="248" height="3" class="bar s{i}" fill="{ORANGE}"/>')
    text(x + 124, 12, label, 13, 'm')
    key(f's{i}', [(max(a - 1, 0), 'opacity:0'), (a + 1, 'opacity:1'), (b - 1, 'opacity:1'), (min(b + 1, 100), 'opacity:0')])

# two bases: the same weights, rounded to a few steps on the left
rng = random.Random(3)
layers = [(66, 3), (146, 5), (226, 5), (306, 3)]
nodes = [[(x, 160 + (j - (n - 1) / 2) * 30) for j in range(n)] for x, n in layers]
pairs = [(p, q) for a, b in zip(nodes, nodes[1:]) for p in a for q in b]
fine = [rng.uniform(0.02, 1) for _ in pairs]
coarse = [min((0.05, 0.5, 1.0), key=lambda s: abs(s - w)) for w in fine]
adapter = sorted(rng.sample(range(len(pairs)), 16))

def line(i, dx=0):
    p, q = pairs[i]
    return f'M{p[0]+dx} {p[1]:g}L{q[0]+dx} {q[1]:g}'

for dx, weights, title, sub in ((0, coarse, '4-bit base', 'weights rounded to a few steps'),
                                (SHIFT, fine, 'bf16 base', 'finer weights, used by the evaluation')):
    box(dx, 42, 372, 250)
    text(dx + 186, 62, title, 15, extra=' font-weight="600"')
    text(dx + 186, 82, sub, 12, 'm mu')
    for i, w in enumerate(weights):
        A(f'<path d="{line(i, dx)}" stroke="var(--mute)" stroke-width="{0.3+2.6*w:.2f}" opacity="{0.12+0.5*w:.2f}"/>')

# the adapter: the very same edges on both sides
def adapter_edges(dx):
    for i in adapter:
        A(f'<path d="{line(i, dx)}" stroke="{ORANGE}" stroke-width="2.4" fill="none"/>')

A('<g class="home">'); adapter_edges(0); A('</g>')
A('<g class="moved">'); adapter_edges(SHIFT); A('</g>')
key('home', [(2, 'opacity:.1'), (30, 'opacity:1'), (97, 'opacity:1'), (99, 'opacity:.1')])
key('moved', [(63, f'opacity:0;transform:translateX(-{SHIFT}px)'), (65, f'opacity:1;transform:translateX(-{SHIFT}px)'),
              (74, 'opacity:1;transform:translateX(0)'), (97, 'opacity:1;transform:translateX(0)'),
              (99, 'opacity:0;transform:translateX(0)')])

# one forward pass on each side
for name, dx, a in (('go', 0, 36), ('gone', SHIFT, 76)):
    A(f'<path class="flow {name}" d="{"".join(line(i, dx) for i in adapter)}" stroke="var(--ink)"/>')
    key(name, [(a - 1, 'opacity:0;stroke-dashoffset:18'), (a, 'opacity:.9;stroke-dashoffset:18'),
               (a + 10, 'opacity:.9;stroke-dashoffset:-360'), (a + 11, 'opacity:0;stroke-dashoffset:-360')])
for dx in (0, SHIFT):
    for layer in nodes:
        for x, y in layer:
            A(f'<circle cx="{x+dx}" cy="{y:g}" r="8" class="cell"/>')

# what came out
for name, dx, reply, score, fill, ink, a in (('good', 0, '&lt;tool_call&gt; kubectl …', '✓ 15 of 27 passed', GREEN, '#0f1115', 47),
                                           ('bad', SHIFT, '(empty reply)', '✕ 0 of 27 passed', RED, '#fff', 87)):
    A(f'<g class="{name}">')
    box(dx + 66, 238, 240, 22, 'cell')
    text(dx + 186, 249, reply, 12, 'm')
    A(f'<rect x="{dx+86}" y="266" width="200" height="22" rx="11" fill="{fill}"/>')
    text(dx + 186, 277, score, 12, 'm', extra=f' style="fill:{ink}" font-weight="600"')
    A('</g>')
    appear(name, a)

# one weight, as a picture: same correction, two starting points (ticks: 4-bit steps)
A('<rect x="0" y="304" width="760" height="104" rx="2" class="card"/>')
text(380, 322, 'one weight, as a picture: same correction, two starting points (ticks: 4-bit steps)', 12, 'm mu')
START, ROUND_ERR, DELTA = 110, 70, 100     # rounded value, true value - rounded, learned correction
for name, dx, x0, a in (('fix', 0, START, 36), ('miss', SHIFT, START + ROUND_ERR, 76)):
    A(f'<path class="wire" d="M{dx+30} 370H{dx+342}"/>')
    for tick in (START - 60, START, START + 150):
        A(f'<path class="wire strong" d="M{dx+tick} 362V378"/>')
    goal = dx + START + DELTA
    A(f'<circle cx="{goal}" cy="370" r="9" fill="none" stroke="var(--ink)" stroke-width="2"/>')
    text(goal, 392, 'aim', 12, 'm')
    A(f'<circle cx="{dx+x0}" cy="370" r="5" fill="var(--ink)"/>')
    text(dx + x0, 392, '4-bit' if name == 'fix' else 'bf16', 12, 'm')
    A(f'<g class="{name}">')
    A(f'<path d="M{dx+x0} 370Q{dx+x0+DELTA/2} 322 {dx+x0+DELTA-3} 365" fill="none" stroke="{ORANGE}" stroke-width="2.5" marker-end="url(#{C}-ao)"/>')
    if name == 'miss':
        A(f'<path d="M{goal+9} 370H{dx+x0+DELTA}" stroke="{RED}" stroke-width="5"/>')
        text(dx + x0 + DELTA + 8, 354, 'overshoot', 12, 'm', 'start')
    else:
        text(goal + 20, 354, 'on target', 12, 'm', 'start')
    A('</g>')
    appear(name, a + 6)

lfhover.add(C, css, A, [32, 60, 92])

base = [
    f'.{C}{{--ink:light-dark(#101214,#eef0f3);--mute:light-dark(#5f646c,#8d939b);--bg:light-dark(#ffffff,#101214);--card:light-dark(#f2f3f5,#1a1d21)}}',
    f'.{C} text{{font-family:Geist,"Helvetica Neue",Arial,sans-serif;fill:var(--ink)}}',
    f'.{C} .m{{font-family:"Geist Mono",ui-monospace,monospace}}',
    f'.{C} .mu{{fill:var(--mute)}}',
    f'.{C} .card{{fill:var(--card)}}',
    f'.{C} .cell{{fill:var(--bg);stroke:var(--ink);stroke-width:1.5}}',
    f'.{C} .wire{{fill:none;stroke:var(--mute);stroke-width:1}}',
    f'.{C} .strong{{stroke:var(--ink);stroke-width:1.5}}',
    f'.{C} .flow{{fill:none;stroke-width:2.5;stroke-linecap:round;stroke-dasharray:14 200}}',
    # static scene: what hover and reduced motion show
    f'.{C} .bar,.{C} .flow{{opacity:0}}',
]
stop = [f'.{C}:hover *{{animation:none!important}}',
        f'@media (prefers-reduced-motion:reduce){{.{C} *{{animation:none!important}}}}']

print(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="-4 -4 768 416" class="lf-diagram {C}" role="img">')
print('  <title>The same adapter passes 15 of 27 tasks on the 4-bit base it was trained on, and 0 of 27 on a bf16 base</title>')
print('  <style>\n    ' + '\n    '.join(base + css + stop) + '\n  </style>')
print(f'  <defs><marker id="{C}-ao" viewBox="0 0 10 10" refX="8" refY="5" markerUnits="userSpaceOnUse" markerWidth="11" markerHeight="11" orient="auto"><path d="M0 0L10 5L0 10z" fill="{ORANGE}"/></marker></defs>')
print('\n'.join(o))
print('</svg>')
