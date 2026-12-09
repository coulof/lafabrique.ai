#!/usr/bin/env python3
"""lflora — animated LoRA scene of "Live, Die, Repeat": frozen base, learning adapter.

Usage: lflora.py > assets/diagrams/drawn/ldr-lora.svg

Three training steps per 15 s loop: forward through both paths, compare, the
gradient goes back into the adapter only, its weights change. The base weights
are never animated. CSS only; hover or reduced motion shows the static scene.
Weights are a sketch (random, fixed seed); rank and alpha come from
llm-k8s train/sft/qwen-1.5b-v2-bf16-tok.yaml.
"""
import random
import lfhover

C = 'lfl'
T, STEPS = 15, 3
ORANGE = '#f2581d'
o, css = [], []
A = o.append

def key(name, frames):
    """frames: [(percent, 'css')]; the first and last also hold 0% and 100%."""
    f = [(0, frames[0][1])] + frames + [(100, frames[-1][1])]
    f = dict((f'{p:.2f}', v) for p, v in f)
    css.append(f'@keyframes {C}-{name}{{' + ''.join(f'{p}%{{{v}}}' for p, v in f.items()) + '}')
    css.append(f'.{C} .{name}{{animation:{C}-{name} {T}s linear infinite}}')

def every_step(name, a, b, on='opacity:1', off='opacity:0'):
    """on between a and b, both given in % of one training step"""
    f = []
    for s in range(STEPS):
        at = lambda p: (s * 100 + p) / STEPS
        f += [(at(max(a - 3, 0)), off), (at(a), on), (at(b), on), (at(min(b + 3, 100)), off)]
    key(name, f)

def text(x, y, s, size=13, cls='', anchor='middle', extra=''):
    A(f'<text class="{cls}" x="{x}" y="{y}" font-size="{size}" text-anchor="{anchor}" dominant-baseline="central"{extra}>{s}</text>')

def cell(x, y, r=9):
    A(f'<circle cx="{x}" cy="{y}" r="{r}" class="cell"/>')

# step strip
for i, (label, a, b) in enumerate((('1 forward', 0, 34), ('2 compare', 34, 48), ('3 backward', 48, 76), ('4 update', 76, 100))):
    x = i * 192
    A(f'<rect x="{x}" y="0" width="184" height="26" rx="2" class="card"/>')
    A(f'<rect x="{x}" y="23" width="184" height="3" class="bar s{i}" fill="{ORANGE}"/>')
    text(x + 92, 12, label, 13, 'm')
    every_step(f's{i}', a + 2, b - 2)

# the two paths
A('<rect x="110" y="44" width="480" height="176" rx="2" class="card"/>')
A(f'<rect x="110" y="236" width="480" height="176" rx="2" class="card"/>')
A(f'<rect x="110" y="236" width="4" height="176" fill="{ORANGE}"/>')
text(128, 64, 'Base weights W', 15, anchor='start', extra=' font-weight="600"')
text(128, 256, 'LoRA adapter: A then B', 15, anchor='start', extra=' font-weight="600"')
text(574, 256, 'trained, rank 32', 12, 'm mu', 'end')
text(552, 64, 'frozen', 12, 'm mu', 'end')
A('<g class="lock"><rect x="560" y="62" width="16" height="12" rx="2" fill="var(--ink)"/>'
  '<path d="M563 62v-4a5 5 0 0 1 10 0v4" fill="none" stroke="var(--ink)" stroke-width="2.2"/></g>')

rng = random.Random(11)
left, right = 200, 500
base_y = [90 + i * 23 for i in range(6)]
in_y = [284 + i * 23 for i in range(6)]
mid = [(350, 318), (350, 372)]

# input and output of the layer
for y in (132, 324):
    A(f'<path class="wire strong" d="M60 228H84V{y}H{left-16}" marker-end="url(#{C}-ah)"/>')
A(f'<circle cx="38" cy="228" r="22" class="cell"/>')
text(38, 228, 'x', 17, 'm')
text(38, 268, 'input', 12, 'm mu')
for y in (132, 324):
    A(f'<path class="wire strong" d="M{right+14} {y}H626V{228 + (-24 if y < 228 else 24)}" marker-end="url(#{C}-ah)"/>')
A(f'<circle cx="626" cy="228" r="22" class="cell"/>')
A(f'<circle cx="626" cy="228" r="22" class="sum" fill="{ORANGE}"/>')
text(626, 228, '+', 20, 'm')
A(f'<path class="wire strong" d="M648 228H690" marker-end="url(#{C}-ah)"/>')
A('<rect x="694" y="206" width="70" height="44" rx="2" class="card"/>')
text(729, 228, 'output', 13, 'm')

# base: dense, grey, never moves
strong = []
for p in base_y:
    for q in base_y:
        w = rng.uniform(0.05, 1)
        d = f'M{left} {p}L{right} {q}'
        A(f'<path d="{d}" stroke="var(--mute)" stroke-width="{0.4+2.0*w:.2f}" opacity="{0.15+0.45*w:.2f}"/>')
        if w > 0.75: strong.append(d)
base_flow = ''.join(strong)

# adapter: through a narrow middle; each edge steps through three weight sets
edges = [((left, p), m) for p in in_y for m in mid] + [(m, (right, q)) for m in mid for q in in_y]
adapter_flow = ''
for i, (p, q) in enumerate(edges):
    sets = [rng.uniform(0.05, 1) for _ in range(STEPS)]
    look = [f'stroke-width:{0.6+3.4*w:.2f}px;opacity:{0.2+0.75*w:.2f}' for w in sets]
    d = f'M{p[0]} {p[1]}L{q[0]} {q[1]}'
    w = sets[-1]
    A(f'<path class="w{i}" d="{d}" stroke="{ORANGE}" style="stroke-width:{0.6+3.4*w:.2f}px;opacity:{0.2+0.75*w:.2f}"/>')
    f = []
    for s in range(STEPS):
        at = lambda pc: (s * 100 + pc) / STEPS
        f += [(at(0), look[s - 1]), (at(78), look[s - 1]), (at(90), look[s])]
    key(f'w{i}', f)
    adapter_flow += d

# signal going forward (both paths), gradient coming back (adapter only)
A(f'<path class="flow fwd" d="{base_flow}" stroke="var(--ink)"/>')
A(f'<path class="flow fwd" d="{adapter_flow}" stroke="var(--ink)"/>')
A(f'<path class="flow back" d="{adapter_flow}" stroke="var(--ink)"/>')
for name, a, b, start, end in (('fwd', 4, 30, 18, -100), ('back', 50, 74, -100, 18)):
    f = []
    for s in range(STEPS):
        at = lambda p: (s * 100 + p) / STEPS
        f += [(at(a - 1), f'opacity:0;stroke-dashoffset:{start}'), (at(a), f'opacity:.9;stroke-dashoffset:{start}'),
              (at(b), f'opacity:.9;stroke-dashoffset:{end}'), (at(b + 1), f'opacity:0;stroke-dashoffset:{end}')]
    key(name, f)

for y in base_y:
    cell(left, y); cell(right, y)
for y in in_y:
    cell(left, y); cell(right, y)
for x, y in mid:
    cell(x, y, 11)
    A(f'<circle cx="{x}" cy="{y}" r="11" class="mid" fill="{ORANGE}"/>')
every_step('mid', 14, 22)
every_step('sum', 30, 46, 'opacity:.85')

# gradient: stops at the base, flows into the adapter
A(f'<g class="grad"><path d="M648 244V356H600" fill="none" stroke="{ORANGE}" stroke-width="3" marker-end="url(#{C}-ao)"/>')
text(660, 356, 'gradient', 12, 'm', 'start')
A('</g>')
A('<g class="stop"><path d="M648 212V104H608" fill="none" stroke="var(--mute)" stroke-width="2" stroke-dasharray="4 4"/>'
  '<path d="M588 96l16 16M604 96l-16 16" stroke="var(--ink)" stroke-width="3"/>')
text(660, 104, 'no update', 12, 'm', 'start')
A('</g>')
every_step('grad', 52, 90, off='opacity:.2')
every_step('stop', 52, 74, off='opacity:.2')
every_step('lock', 50, 76, 'opacity:1', 'opacity:.3')

text(380, 434, 'output = W·x + (alpha / rank) · B·A·x', 13, 'm mu')

lfhover.add(C, css, A, [20 / 3, 40 / 3, 62 / 3, 95 / 3])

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
    f'.{C} .bar,.{C} .flow,.{C} .mid,.{C} .sum{{opacity:0}}',
]
stop = [f'.{C}:hover *{{animation:none!important}}',
        f'@media (prefers-reduced-motion:reduce){{.{C} *{{animation:none!important}}}}']

def marker(i, fill, size):
    return (f'<marker id="{C}-{i}" viewBox="0 0 10 10" refX="10" refY="5" markerUnits="userSpaceOnUse" markerWidth="{size}" markerHeight="{size}" orient="auto">'
            f'<path d="M0 0L10 5L0 10z" fill="{fill}"/></marker>')

print(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="-4 -4 772 452" class="lf-diagram {C}" role="img">')
print('  <title>LoRA: the input goes through the frozen base weights and through a small adapter; the gradient updates only the adapter</title>')
print('  <style>\n    ' + '\n    '.join(base + css + stop) + '\n  </style>')
print(f'  <defs>{marker("ah", "var(--ink)", 9)}{marker("ao", ORANGE, 12)}</defs>')
print('\n'.join(o))
print('</svg>')
