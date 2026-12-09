#!/usr/bin/env python3
"""lfmoe — animated mixture-of-experts scene of "Live, Die, Repeat".

Usage: lfmoe.py > assets/diagrams/drawn/ldr-moe.svg

A router sends each token to 8 of the 128 experts of a layer. 26.4B total, 3.4B
active and 8 of 128 are the model card figures quoted in llm-k8s ADR 0016; which
experts light up is random (fixed seed). Hovering (or focusing) a step header freezes
the first token at that step.
"""
import random
from lfscene import Scene, ORANGE

TOKENS = ('get', 'pods', '-n', 'app')
rng = random.Random(21)
s = Scene('lfmoe', 12)
A = s.A
s.steps(('1 a token arrives', 0, 33), ('2 the router picks', 33, 66), ('3 only those compute', 66, 100))

s.box(0, 42, 150, 300)
s.text(75, 62, 'tokens', 12, 'm mu')
for i, t in enumerate(TOKENS):
    y = 96 + i * 62
    s.box(20, y - 18, 110, 36, 'cell')
    A(f'<rect x="20" y="{y-18}" width="110" height="36" rx="2" class="tok{i}" fill="{ORANGE}"/>')
    s.text(75, y, t, 15, 'm')

s.box(190, 150, 110, 84, 'cell router')
s.text(245, 180, 'router', 15, extra=' font-weight="600"')
s.text(245, 204, 'picks 8', 12, 'm mu')
A(f'<path class="wire" d="M150 192H188" marker-end="url(#{s.c}-ah)"/>')

s.box(340, 42, 420, 300)
s.text(550, 62, 'one layer: 128 experts, each a small network', 12, 'm mu')
cell = lambda i: (356 + (i % 16) * 24.8, 82 + (i // 16) * 31)
for i in range(128):
    x, y = cell(i)
    A(f'<rect x="{x:.1f}" y="{y}" width="19" height="25" rx="2" class="cell" style="stroke:var(--mute);stroke-width:1"/>')

picks = [rng.sample(range(128), 8) for _ in TOKENS]
slot = 100 / len(TOKENS)
for k, chosen in enumerate(picks):
    a = k * slot
    wires = ''.join(f'M300 192L{cell(i)[0]:.1f} {cell(i)[1]+12.5}' for i in chosen)
    static = '' if k == 0 else ' style="opacity:0"'      # the static scene shows the first token
    A(f'<g class="pick{k}"{static}>')
    A(f'<path class="wires" d="{wires}" stroke="{ORANGE}" stroke-width="1.2" opacity=".55" fill="none"/>')
    for i in chosen:
        x, y = cell(i)
        A(f'<rect class="chosen" x="{x:.1f}" y="{y}" width="19" height="25" rx="2" fill="{ORANGE}"/>')
        A(f'<path class="work" d="M{x+4:.1f} {y+6}L{x+15:.1f} {y+19}M{x+4:.1f} {y+19}L{x+15:.1f} {y+6}M{x+4:.1f} {y+12.5}H{x+15:.1f}" stroke="#0f1115" stroke-width="1"/>')
    A('</g>')
    s.key(f'pick{k}', [(max(a + slot * .25, 0), 'opacity:0'), (a + slot * .4, 'opacity:1'), (a + slot * .9, 'opacity:1'), (a + slot, 'opacity:0')])
    s.key(f'tok{k}', [(a, 'opacity:0'), (a + 1, 'opacity:.55'), (a + slot - 1, 'opacity:.55'), (a + slot, 'opacity:0')])
    if k:
        s.hidden.append(f'.tok{k}')
A(f'<path class="wire" d="M300 192H338" marker-end="url(#{s.c}-ah)"/>')

# the point: you store all of it, you compute a fraction
s.box(0, 358, 760, 84)
s.text(16, 378, 'in memory: all 26.4B parameters', 13, 'm', 'start')
A('<rect x="16" y="390" width="728" height="14" rx="2" fill="var(--mute)" opacity=".5"/>')
s.text(16, 424, 'computing each token: 3.4B', 13, 'm', 'start')
A(f'<rect x="16" y="390" width="{728*3.4/26.4:.1f}" height="14" rx="2" class="active" fill="{ORANGE}"/>')
s.key('active', [(30, 'opacity:.4'), (50, 'opacity:1'), (70, 'opacity:.4')])

# hover or focus a step header: freeze the first token at that step
for n in range(3):
    A(f'<rect class="hit{n}" x="{n*256}" y="0" width="248" height="26" fill="transparent" tabindex="0" style="cursor:pointer" aria-label="show step {n+1}"/>')
at = lambda n, what: ','.join(f'.lfmoe:has(.hit{n}:{state}) {what}' for state in ('hover', 'focus'))
for n in range(3):
    s.css.append(at(n, '*') + '{animation:none!important}')
    s.css.append(at(n, f'.bar.s{n}') + '{opacity:1}')
# 1: only the token. 2: the router and its choice, not yet computing. 3: only the chosen compute.
s.css.append(at(0, '.pick0') + '{opacity:0}')
s.css.append(at(0, '.active') + '{opacity:.15}')
s.css.append(at(1, '.router') + f'{{stroke:{ORANGE};stroke-width:3}}')
s.css.append(at(1, '.chosen') + f'{{fill:var(--bg);stroke:{ORANGE};stroke-width:2.5}}')
s.css.append(at(1, '.work') + '{opacity:0}')
s.css.append(at(1, '.active') + '{opacity:.15}')
s.css.append(at(2, '.wires') + '{opacity:0}')
s.css.append(at(2, '.tok0') + '{opacity:0}')

s.write(760, 442, 'Mixture of experts: a router sends each token to 8 of 128 experts, so 3.4B of 26.4B parameters compute it')
