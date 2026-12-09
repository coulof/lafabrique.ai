#!/usr/bin/env python3
"""lfsftgrpo — animated "two ways to teach" scene of "Live, Die, Repeat": SFT and GRPO.

Usage: lfsftgrpo.py > assets/diagrams/drawn/ldr-sft-grpo.svg

One 10 s loop, both rows in step: the model produces, the result is compared
(SFT) or scored (GRPO), the weights move. CSS only; hover or reduced motion shows
the static scene. Weights, commands and pass/fail marks are a sketch (fixed
seed); the group of 8 attempts is num_generations in llm-k8s train/grpo/*.yaml.
"""
import random

C = 'lfs'
T = 10
ORANGE, GREEN, RED = '#f2581d', '#30ba78', '#d92d20'
PASSES = (1, 4, 6)          # which of the 8 attempts pass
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

def box(x, y, w, h, cls='cell'):
    A(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="2" class="{cls}"/>')

# step strip
for i, (label, a, b) in enumerate((('1 the model tries', 0, 40), ('2 compare or score', 40, 68), ('3 move the weights', 68, 100))):
    x = i * 256
    box(x, 0, 248, 26, 'card')
    A(f'<rect x="{x}" y="23" width="248" height="3" class="bar s{i}" fill="{ORANGE}"/>')
    text(x + 124, 12, label, 13, 'm')
    key(f's{i}', [(max(a - 1, 0), 'opacity:0'), (a + 1, 'opacity:1'), (b - 1, 'opacity:1'), (min(b + 1, 100), 'opacity:0')])

rng = random.Random(5)

def network(row, top):
    """small net with trained (orange) weights that move in step 3"""
    cy = top + 100
    layers = [(280, 3), (334, 5), (388, 5), (442, 3)]
    nodes = [[(x, cy + (j - (n - 1) / 2) * 24) for j in range(n)] for x, n in layers]
    flow, i = '', 0
    for a, b in zip(nodes, nodes[1:]):
        for p in a:
            for q in b:
                before, after = rng.uniform(0.05, 1), rng.uniform(0.05, 1)
                look = [f'stroke-width:{0.4+2.4*w:.2f}px;opacity:{0.12+0.7*w:.2f}' for w in (before, after)]
                d = f'M{p[0]} {p[1]:g}L{q[0]} {q[1]:g}'
                A(f'<path class="{row}w{i}" d="{d}" stroke="{ORANGE}" style="{look[1]}"/>')
                key(f'{row}w{i}', [(4, look[0]), (76, look[0]), (86, look[1]), (97, look[1]), (99, look[0])])
                if after > 0.7: flow += d
                i += 1
    A(f'<path class="flow fwd" d="{flow}" stroke="var(--ink)"/>')
    for k, layer in enumerate(nodes):
        for x, y in layer:
            A(f'<circle cx="{x}" cy="{y:g}" r="8" class="cell"/>')

def panel(row, top, title, back_label):
    box(0, top, 760, 190, 'card')
    text(16, top + 20, title, 15, anchor='start', extra=' font-weight="600"')
    network(row, top)
    A(f'<path class="wire" d="M226 {top+100}H264" marker-end="url(#{C}-ah)"/>')
    A(f'<path class="wire" d="M458 {top+100}H496" marker-end="url(#{C}-ah)"/>')
    A(f'<g class="back"><path d="M626 {top+150}V{top+170}H361V{top+160}" fill="none" stroke="{ORANGE}" stroke-width="2.5" marker-end="url(#{C}-ao)"/></g>')
    text(494, top + 182, back_label, 12, 'm')

# SFT: the recorded answer is the target
top = 42
panel('a', top, 'SFT: copy good examples', 'move toward the example')
text(121, top + 46, 'recorded conversation', 12, 'm mu')
text(626, top + 46, "the model's prediction", 12, 'm mu')
for i, (want, got) in enumerate((('get pods', 'get pods'), ('describe pod web', 'get logs web'), ('patch deploy web', 'patch deploy web'))):
    y = top + 60 + i * 30
    box(16, y, 210, 24)
    text(121, y + 12, want, 12, 'm')
    box(500, y, 252, 24)
    A(f'<g class="try{i}">')
    text(612, y + 12, got, 12, 'm')
    A('</g>')
    ok = want == got
    A(f'<g class="diff"><rect x="500" y="{y}" width="252" height="24" rx="2" fill="none" stroke="{GREEN if ok else RED}" stroke-width="2"/>')
    text(736, y + 12, '✓' if ok else '✕', 14, 'm')
    A('</g>')
    appear(f'try{i}', 12 + i * 9)

# GRPO: eight attempts, the verifier scores each, the group is the reference
top = 244
panel('b', top, 'GRPO: compare your own tries', 'toward passes, away from fails')
text(121, top + 46, 'one task, no answer given', 12, 'm mu')
box(16, top + 72, 210, 56)
text(121, top + 91, '"web does not start,', 13)
text(121, top + 110, 'fix it"', 13)
text(626, top + 46, '8 attempts, verifier scores', 12, 'm mu')
for i in range(8):
    x, y = 500 + (i % 4) * 64, top + 60 + (i // 4) * 46
    ok = i in PASSES
    A(f'<g class="att{i}">')
    box(x, y, 58, 40)
    A(f'<g class="mark"><rect x="{x}" y="{y}" width="58" height="40" rx="2" fill="{GREEN if ok else "var(--bg)"}" stroke="{GREEN if ok else "var(--mute)"}" stroke-width="1.5"/>')
    text(x + 29, y + 20, '✓ pass' if ok else '✕ fail', 12, 'm', extra=' style="fill:#0f1115" font-weight="600"' if ok else ' style="fill:var(--mute)"')
    A('</g></g>')
    appear(f'att{i}', 8 + i * 3.8)

key('fwd', [(3, 'opacity:0;stroke-dashoffset:18'), (4, 'opacity:.9;stroke-dashoffset:18'),
            (36, 'opacity:.9;stroke-dashoffset:-410'), (38, 'opacity:0;stroke-dashoffset:-410')])
appear('diff', 46)
appear('mark', 48)
appear('back', 70, off='opacity:.2')

base = [
    f'.{C}{{--ink:light-dark(#101214,#eef0f3);--mute:light-dark(#5f646c,#8d939b);--bg:light-dark(#ffffff,#101214);--card:light-dark(#f2f3f5,#1a1d21)}}',
    f'.{C} text{{font-family:Geist,"Helvetica Neue",Arial,sans-serif;fill:var(--ink)}}',
    f'.{C} .m{{font-family:"Geist Mono",ui-monospace,monospace}}',
    f'.{C} .mu{{fill:var(--mute)}}',
    f'.{C} .card{{fill:var(--card)}}',
    f'.{C} .cell{{fill:var(--bg);stroke:var(--ink);stroke-width:1.5}}',
    f'.{C} .wire{{fill:none;stroke:var(--ink);stroke-width:1.5}}',
    f'.{C} .flow{{fill:none;stroke-width:2.5;stroke-linecap:round;stroke-dasharray:14 200}}',
    # static scene: what hover and reduced motion show
    f'.{C} .bar,.{C} .flow{{opacity:0}}',
]
stop = [f'.{C}:hover *{{animation:none!important}}',
        f'@media (prefers-reduced-motion:reduce){{.{C} *{{animation:none!important}}}}']

def marker(i, fill, size):
    return (f'<marker id="{C}-{i}" viewBox="0 0 10 10" refX="10" refY="5" markerUnits="userSpaceOnUse" markerWidth="{size}" markerHeight="{size}" orient="auto">'
            f'<path d="M0 0L10 5L0 10z" fill="{fill}"/></marker>')

print(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="-4 -4 768 442" class="lf-diagram {C}" role="img">')
print('  <title>SFT moves the weights toward a recorded answer; GRPO moves them toward the attempts that passed and away from those that failed</title>')
print('  <style>\n    ' + '\n    '.join(base + css + stop) + '\n  </style>')
print(f'  <defs>{marker("ah", "var(--ink)", 9)}{marker("ao", ORANGE, 11)}</defs>')
print('\n'.join(o))
print('</svg>')
