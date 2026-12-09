#!/usr/bin/env python3
"""lfgroup — animated "what a GRPO group teaches" scene of "Live, Die, Repeat".

Usage: lfgroup.py > assets/diagrams/drawn/ldr-grpo-group.svg

One 10 s loop over three groups: 8 attempts, minus the group average, then the
weights move only where something is left. CSS only; hover or reduced motion
shows the static scene. The 60-square strip is real (llm-k8s
eval/reports/phase-5-grpo-v2-report.md, third run), sorted by outcome, not by
time; the three example groups and the weights are a sketch (fixed seed).
"""
import random
import lfhover

C = 'lfg'
T = 10
ORANGE, GREEN, RED = '#f2581d', '#30ba78', '#d92d20'
ALL_PASS, MIXED, ALL_FAIL, OPT_STEPS = 31, 25, 4, 7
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

for i, (label, a, b) in enumerate((('1 try 8 times', 0, 35), ('2 minus the average', 35, 66), ('3 move the weights', 66, 100))):
    x = i * 256
    box(x, 0, 248, 26)
    A(f'<rect x="{x}" y="23" width="248" height="3" class="bar s{i}" fill="{ORANGE}"/>')
    text(x + 124, 12, label, 13, 'm')
    key(f's{i}', [(max(a - 1, 0), 'opacity:0'), (a + 1, 'opacity:1'), (b - 1, 'opacity:1'), (min(b + 1, 100), 'opacity:0')])

rng = random.Random(9)
GROUPS = (('All pass', [1] * 8), ('Mixed', [1, 0, 1, 1, 0, 1, 0, 1]), ('All fail', [0] * 8))
for g, (title, results) in enumerate(GROUPS):
    dx = g * 256
    mixed = 0 < sum(results) < 8
    mean = sum(results) / 8
    box(dx, 42, 248, 306)
    if mixed:
        A(f'<rect x="{dx}" y="42" width="248" height="4" fill="{ORANGE}"/>')
    text(dx + 124, 64, title, 15, extra=' font-weight="600"')

    # eight attempts
    for i, ok in enumerate(results):
        x = dx + 20 + i * 26
        A(f'<g class="att{i}"><rect x="{x}" y="80" width="22" height="26" rx="2" fill="{GREEN if ok else "var(--bg)"}" stroke="{GREEN if ok else "var(--mute)"}" stroke-width="1.5"/>')
        text(x + 11, 93, '✓' if ok else '✕', 13, 'm', extra=' style="fill:#0f1115"' if ok else ' style="fill:var(--mute)"')
        A('</g>')

    # reward minus group average: only a mixed group leaves anything
    text(dx + 124, 124, 'score − group average', 12, 'm mu')
    A(f'<path class="wire" d="M{dx+18} 160H{dx+230}"/>')
    for i, ok in enumerate(results):
        x, h = dx + 20 + i * 26, (ok - mean) * 40
        A(f'<g class="adv">')
        if h:
            A(f'<rect x="{x+3}" y="{160-max(h,0):.1f}" width="16" height="{abs(h):.1f}" fill="{ORANGE if h > 0 else "var(--ink)"}"/>')
        else:
            A(f'<rect x="{x+3}" y="158" width="16" height="4" fill="var(--mute)"/>')
        A('</g>')

    # the network: edges move only in the mixed group
    layers = [(56, 3), (101, 5), (147, 5), (192, 3)]
    nodes = [[(dx + x, 246 + (j - (n - 1) / 2) * 24) for j in range(n)] for x, n in layers]
    flow, e = '', 0
    for a, b in zip(nodes, nodes[1:]):
        for p in a:
            for q in b:
                before, after = rng.uniform(0.05, 1), rng.uniform(0.05, 1)
                look = [f'stroke-width:{0.4+2.4*w:.2f}px;opacity:{0.12+0.7*w:.2f}' for w in (before, after)]
                d = f'M{p[0]} {p[1]:g}L{q[0]} {q[1]:g}'
                col = ORANGE if mixed else 'var(--mute)'
                A(f'<path class="w{e}" d="{d}" stroke="{col}" style="{look[0]}"/>' if mixed else f'<path d="{d}" stroke="{col}" style="{look[0]}"/>')
                if mixed:
                    key(f'w{e}', [(70, look[0]), (82, look[1]), (96, look[1]), (99, look[0])])
                    if after > 0.65: flow += d
                e += 1
    if mixed:
        A(f'<path class="flow back" d="{flow}" stroke="var(--ink)"/>')
    for layer in nodes:
        for x, y in layer:
            A(f'<circle cx="{x}" cy="{y:g}" r="8" class="cell"/>')

    A('<g class="verdict">')
    if mixed:
        A(f'<rect x="{dx+34}" y="312" width="180" height="24" rx="12" fill="{ORANGE}"/>')
        text(dx + 124, 324, 'weights move', 12, 'm', extra=' style="fill:#0f1115" font-weight="600"')
    else:
        box(dx + 34, 312, 180, 24, 'cell')
        text(dx + 124, 324, 'nothing to learn', 12, 'm')
    A('</g>')

for i in range(8):
    appear(f'att{i}', 6 + i * 3.2)
appear('adv', 42)
appear('verdict', 74, off='opacity:.2')
key('back', [(66, 'opacity:0;stroke-dashoffset:-200'), (67, 'opacity:.9;stroke-dashoffset:-200'),
             (82, 'opacity:.9;stroke-dashoffset:18'), (83, 'opacity:0;stroke-dashoffset:18')])

# the real run: one square per group
box(0, 360, 760, 98)
text(16, 380, 'The third run, one square per group (sorted by outcome)', 13, anchor='start', extra=' font-weight="600"')
kinds = ['pass'] * ALL_PASS + ['mixed'] * MIXED + ['fail'] * ALL_FAIL
for i, k in enumerate(kinds):
    fill, stroke = {'pass': (GREEN, GREEN), 'mixed': (ORANGE, ORANGE), 'fail': ('var(--bg)', 'var(--mute)')}[k]
    A(f'<rect x="{16+i*12.2:.1f}" y="394" width="9" height="20" fill="{fill}" stroke="{stroke}" stroke-width="1.2"/>')
for first, n, label, anchor in ((0, ALL_PASS, f'{ALL_PASS} all pass', 'start'), (ALL_PASS, MIXED, f'{MIXED} mixed', 'start'),
                                (ALL_PASS + MIXED, ALL_FAIL, f'{ALL_FAIL} all fail', 'end')):
    x = 16 + (first + (n if anchor == 'end' else 0)) * 12.2 - (3 if anchor == 'end' else 0)
    text(f'{x:.1f}', 428, label, 12, 'm', anchor)
text(16, 446, f'{OPT_STEPS} optimizer steps in total', 12, 'm mu', 'start')

lfhover.add(C, css, A, [33, 60, 92])

base = [
    f'.{C}{{--ink:light-dark(#101214,#eef0f3);--mute:light-dark(#5f646c,#8d939b);--bg:light-dark(#ffffff,#101214);--card:light-dark(#f2f3f5,#1a1d21)}}',
    f'.{C} text{{font-family:Geist,"Helvetica Neue",Arial,sans-serif;fill:var(--ink)}}',
    f'.{C} .m{{font-family:"Geist Mono",ui-monospace,monospace}}',
    f'.{C} .mu{{fill:var(--mute)}}',
    f'.{C} .card{{fill:var(--card)}}',
    f'.{C} .cell{{fill:var(--bg);stroke:var(--ink);stroke-width:1.5}}',
    f'.{C} .wire{{fill:none;stroke:var(--mute);stroke-width:1}}',
    f'.{C} .flow{{fill:none;stroke-width:2.5;stroke-linecap:round;stroke-dasharray:14 200}}',
    # static scene: what hover and reduced motion show
    f'.{C} .bar,.{C} .flow{{opacity:0}}',
]
stop = [f'.{C}:hover *{{animation:none!important}}',
        f'@media (prefers-reduced-motion:reduce){{.{C} *{{animation:none!important}}}}']

print(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="-4 -4 768 466" class="lf-diagram {C}" role="img">')
print(f'  <title>GRPO learns only from mixed groups. In the third run, {ALL_PASS} of 60 groups all passed, {ALL_FAIL} all failed and {MIXED} were mixed, for {OPT_STEPS} optimizer steps</title>')
print('  <style>\n    ' + '\n    '.join(base + css + stop) + '\n  </style>')
print('\n'.join(o))
print('</svg>')
