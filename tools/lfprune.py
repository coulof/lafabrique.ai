#!/usr/bin/env python3
"""lfprune — animated expert pruning scene of "Live, Die, Repeat".

Usage: lfprune.py > assets/diagrams/drawn/ldr-prune.svg

Count how much each expert is used, drop the least used, write a smaller file.
128 and 64 experts, 9.7 and 17.6 GB are llm-k8s ADR 0018; the usage bars are
random (fixed seed).
"""
import random
import lfhover
from lfscene import Scene, ORANGE

rng = random.Random(31)
s = Scene('lfpr', 12)
A = s.A
s.steps(('1 watch the router', 0, 28), ('2 rank the experts', 28, 52), ('3 cut half', 52, 76), ('4 smaller file', 76, 100))

s.box(0, 42, 760, 236)
s.text(16, 62, 'one layer, 128 experts: bar = how much each one was used', 13, '', 'start', ' font-weight="600"')
use = [rng.random() ** 2 for _ in range(128)]
keep = set(sorted(range(128), key=lambda i: -use[i])[:64])
for i, u in enumerate(use):
    x, y = 16 + (i % 32) * 22.8, 80 + (i // 32) * 48
    A(f'<g class="{"kept" if i in keep else "cut"}">')
    s.box(f'{x:.1f}', y, 18, 42, 'cell', ' style="stroke:var(--mute);stroke-width:1"')
    h = 3 + 36 * u
    A(f'<rect class="use" x="{x+3:.1f}" y="{y+39-h:.1f}" width="12" height="{h:.1f}" fill="var(--mute)"/>')
    if i in keep:
        A(f'<rect class="win" x="{x+3:.1f}" y="{y+39-h:.1f}" width="12" height="{h:.1f}" fill="{ORANGE}"/>')
    A('</g>')
s.appear('use', 12)
s.appear('win', 36)
s.key('cut', [(56, 'opacity:1'), (62, 'opacity:.08'), (97, 'opacity:.08'), (99, 'opacity:1')])

s.box(0, 292, 760, 96)
for y, label, gb, name in ((318, '128 experts per layer', 17.6, 'full'), (360, '64 experts per layer', 9.7, 'half')):
    s.text(16, y, label, 13, 'm', 'start')
    A(f'<g class="{name}">')
    A(f'<rect x="196" y="{y-10}" width="{gb*26:.1f}" height="20" rx="2" fill="{ORANGE if name == "half" else "var(--mute)"}"/>')
    s.text(f'{204+gb*26:.1f}', y, f'{gb} GB file', 13, 'm', 'start')
    A('</g>')
s.appear('half', 82, off='opacity:0')

lfhover.add(s.c, s.css, A, [24, 48, 70, 94])
s.write(760, 388, 'Expert pruning: record how much the router uses each expert, keep the most used half, and the file shrinks from 17.6 to 9.7 GB')
