#!/usr/bin/env python3
"""lfleak — animated "the exam was in the textbook" scene of "Live, Die, Repeat".

Usage: lfleak.py > assets/diagrams/drawn/ldr-leak.svg

One 12 s loop: an exam task is copied into the training data, the model studies
the copies, passes that exam, then misses a task it never saw. CSS only; hover or
reduced motion shows the static scene. 67 tasks, 3 rephrasings and 40/67 are real
(llm-k8s Phase 4); the single thick path is a picture of memorisation, not a
measurement, and the unseen task is an illustration. Weights are random.
"""
import random

C = 'lfk'
T = 12
ORANGE, GREEN, RED = '#f2581d', '#30ba78', '#d92d20'
o, css = [], []
A = o.append

def key(name, frames):
    """frames: [(percent, 'css')]; the first and last also hold 0% and 100%."""
    f = [(0, frames[0][1])] + frames + [(100, frames[-1][1])]
    f = dict((f'{p:g}', v) for p, v in f)
    css.append(f'@keyframes {C}-{name}{{' + ''.join(f'{p}%{{{v}}}' for p, v in f.items()) + '}')
    css.append(f'.{C} .{name}{{animation:{C}-{name} {T}s linear infinite}}')

def appear(name, a, until=97, off='opacity:0'):
    key(name, [(a - 2, off), (a, 'opacity:1'), (until, 'opacity:1'), (until + 2, off)])

def text(x, y, s, size=13, cls='', anchor='middle', extra=''):
    A(f'<text class="{cls}" x="{x}" y="{y}" font-size="{size}" text-anchor="{anchor}" dominant-baseline="central"{extra}>{s}</text>')

def box(x, y, w, h, cls='card'):
    A(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="2" class="{cls}"/>')

for i, (label, a, b) in enumerate((('1 copy', 0, 22), ('2 study', 22, 52), ('3 the exam', 52, 76), ('4 a new task', 76, 100))):
    x = i * 192
    box(x, 0, 184, 26)
    A(f'<rect x="{x}" y="23" width="184" height="3" class="bar s{i}" fill="{ORANGE}"/>')
    text(x + 92, 12, label, 13, 'm')
    key(f's{i}', [(max(a - 1, 0), 'opacity:0'), (a + 1, 'opacity:1'), (b - 1, 'opacity:1'), (min(b + 1, 100), 'opacity:0')])

# left: the exam task, its copies in the textbook, and a task from nowhere
box(0, 44, 232, 66)
text(116, 64, 'exam: 1 of 67 tasks', 12, 'm mu')
text(116, 90, '"web does not start"', 14, extra=' font-weight="600"')
box(0, 134, 232, 190)
text(116, 154, 'textbook = training data', 12, 'm mu')
for i, label in enumerate(('reference solution', 'rephrasing 1', 'rephrasing 2', 'rephrasing 3')):
    y = 170 + i * 37
    A(f'<g class="copy{i}">')
    box(14, y, 204, 30, 'cell')
    text(116, y + 15, label, 12, 'm')
    A('</g>')
    key(f'copy{i}', [(3 + i * 4, f'opacity:0;transform:translateY(-{y-64}px)'), (4 + i * 4, f'opacity:1;transform:translateY(-{y-64}px)'),
                     (9 + i * 4, 'opacity:1;transform:translateY(0)'), (97, 'opacity:1;transform:translateY(0)'),
                     (99, 'opacity:0;transform:translateY(0)')])
box(0, 348, 232, 66)
text(116, 368, 'a task it never saw', 12, 'm mu')
text(116, 394, '"fix the DNS policy"', 14, extra=' font-weight="600"')

# middle: the network
rng = random.Random(13)
layers = [(296, 5), (350, 6), (404, 6), (458, 5)]
nodes = [[(x, 229 + (j - (n - 1) / 2) * 52) for j in range(n)] for x, n in layers]
for a, b in zip(nodes, nodes[1:]):
    for p in a:
        for q in b:
            w = rng.uniform(0.05, 1)
            A(f'<path d="M{p[0]} {p[1]:g}L{q[0]} {q[1]:g}" stroke="var(--mute)" stroke-width="{0.3+1.6*w:.2f}" opacity="{0.1+0.35*w:.2f}"/>')

def route(picks):
    return [nodes[i][j] for i, j in enumerate(picks)]

def d(points):
    return 'M' + ' L'.join(f'{x} {y:g}' for x, y in points)

known = route((0, 1, 1, 0))          # the memorised path, ends level with PASS
unknown = route((4, 4, 3, 4))        # an unseen task lands somewhere else
A(f'<path class="memory" d="{d(known)}" fill="none" stroke="{ORANGE}" stroke-width="8" stroke-linejoin="round" stroke-linecap="round"/>')
# the path thickens once per studied copy
key('memory', [(2, 'stroke-width:0px')] +
    [f for i in range(4) for f in ((24 + i * 7, f'stroke-width:{2*i}px'), (29 + i * 7, f'stroke-width:{2*i+2}px'))] +
    [(97, 'stroke-width:8px'), (99, 'stroke-width:0px')])
for x, layer in zip((296, 350, 404, 458), nodes):
    for px, py in layer:
        A(f'<circle cx="{px}" cy="{py:g}" r="10" class="cell"/>')

def wire(name, path, marker=True):
    end = f' marker-end="url(#{C}-ah)"' if marker else ''
    A(f'<path class="wire strong {name}" d="{path}"{end}/>')

def pulse(name, path, starts, colour='var(--ink)'):
    A(f'<path class="flow {name}" d="{path}" pathLength="100" stroke="{colour}"/>')
    f = []
    for a in starts:
        f += [(a - 0.5, 'opacity:0;stroke-dashoffset:14'), (a, 'opacity:1;stroke-dashoffset:14'),
              (a + 5.5, 'opacity:1;stroke-dashoffset:-100'), (a + 6, 'opacity:0;stroke-dashoffset:-100')]
    key(name, f)

kin, kout = known[0], known[-1]
uin, uout = unknown[0], unknown[-1]
study = f'M232 229H256L{kin[0]-12} {kin[1]:g}'
ask = f'M232 77H262L{kin[0]-12} {kin[1]:g}'
new = f'M232 381H262L{uin[0]-12} {uin[1]:g}'
wire('', study); wire('', ask); wire('', new)
wire('', f'M{kout[0]+12} {kout[1]:g}L524 77H540')
wire('', f'M{uout[0]+12} {uout[1]:g}L524 381H540')
for x, y, label in ((244, 216, 'SFT'),):
    text(x, y, label, 12, 'm mu')
pulse('learn', study + ' L' + d(known)[1:], [23 + i * 7 for i in range(4)], ORANGE)
pulse('exam', ask + ' L' + d(known)[1:] + f' L524 77H540', [55, 63], ORANGE)
pulse('fresh', new + ' L' + d(unknown)[1:] + f' L524 381H540', [79])

# right: what came out
for name, y, label, sub, fill, ink, a in (('ok', 44, '✓ PASS', 'recall, not skill', GREEN, '#0f1115', 70),
                                          ('ko', 348, '✕ FAIL', 'nothing to recall', RED, '#fff', 87)):
    A(f'<g class="{name}">')
    A(f'<rect x="544" y="{y}" width="216" height="66" rx="2" fill="{fill}"/>')
    text(652, y + 25, label, 16, 'm', extra=f' style="fill:{ink}" font-weight="600"')
    text(652, y + 49, sub, 12, 'm', extra=f' style="fill:{ink}"')
    A('</g>')
    appear(name, a, off='opacity:.15')
box(544, 160, 216, 138)
A('<g class="score">')
text(652, 208, '59.7%', 38, 'm', extra=' font-weight="600"')
text(652, 248, '40 of 67 tasks', 13, 'm')
text(652, 270, 'it had studied', 13, 'm mu')
A('</g>')
appear('score', 72, off='opacity:.15')

base = [
    f'.{C}{{--ink:light-dark(#101214,#eef0f3);--mute:light-dark(#5f646c,#8d939b);--bg:light-dark(#ffffff,#101214);--card:light-dark(#f2f3f5,#1a1d21)}}',
    f'.{C} text{{font-family:Geist,"Helvetica Neue",Arial,sans-serif;fill:var(--ink)}}',
    f'.{C} .m{{font-family:"Geist Mono",ui-monospace,monospace}}',
    f'.{C} .mu{{fill:var(--mute)}}',
    f'.{C} .card{{fill:var(--card)}}',
    f'.{C} .cell{{fill:var(--bg);stroke:var(--ink);stroke-width:1.5}}',
    f'.{C} .wire{{fill:none;stroke:var(--mute);stroke-width:1}}',
    f'.{C} .strong{{stroke:var(--ink);stroke-width:1.5}}',
    f'.{C} .flow{{fill:none;stroke-width:5;stroke-linecap:round;stroke-dasharray:14 200}}',
    # static scene: what hover and reduced motion show
    f'.{C} .bar,.{C} .flow{{opacity:0}}',
]
stop = [f'.{C}:hover *{{animation:none!important}}',
        f'@media (prefers-reduced-motion:reduce){{.{C} *{{animation:none!important}}}}']

print(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="-4 -4 768 422" class="lf-diagram {C}" role="img">')
print('  <title>The leak: an evaluation task is copied into the training data with three rephrasings, so the model passes it from memory and misses a task it never saw</title>')
print('  <style>\n    ' + '\n    '.join(base + css + stop) + '\n  </style>')
print(f'  <defs><marker id="{C}-ah" viewBox="0 0 10 10" refX="10" refY="5" markerUnits="userSpaceOnUse" markerWidth="9" markerHeight="9" orient="auto"><path d="M0 0L10 5L0 10z" fill="var(--ink)"/></marker></defs>')
print('\n'.join(o))
print('</svg>')
