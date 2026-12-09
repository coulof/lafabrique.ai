#!/usr/bin/env python3
"""lfquant — animated GGUF quantisation scene of "Live, Die, Repeat".

Usage: lfquant.py > assets/diagrams/drawn/ldr-quant.svg

Weights snap to a few steps and the file shrinks. Sizes, the layer recipe, the
18.9 GB server peak and the pass rates are from llm-k8s (ADR 0016, ADR 0018,
eval/reports/dev84-inkling2mini-*); the line widths are a sketch (fixed seed).
"""
import random
import lfhover
from lfscene import Scene, ORANGE, GREEN, RED

BF16, IQ4, PEAK, CARD = 52.2, 17.6, 18.9, 24
rng = random.Random(4)
s = Scene('lfq', 12)
A = s.A
s.steps(('1 full precision', 0, 30), ('2 round the experts', 30, 68), ('3 fits one GPU card', 68, 100))

layers = [(70, 3), (150, 5), (230, 5), (310, 3)]
nodes = [[(x, 160 + (j - (n - 1) / 2) * 30) for j in range(n)] for x, n in layers]
pairs = [(p, q) for a, b in zip(nodes, nodes[1:]) for p in a for q in b]
fine = [rng.uniform(0.02, 1) for _ in pairs]
coarse = [min((0.08, 0.5, 1.0), key=lambda v: abs(v - w)) for w in fine]
look = lambda w: f'stroke-width:{0.3+2.8*w:.2f}px;opacity:{0.15+0.65*w:.2f}'
for dx, title, sub, weights in ((0, 'BF16', f'{BF16} GB', fine), (388, 'IQ4_NL: 4-bit experts', f'{IQ4} GB', coarse)):
    s.box(dx, 42, 372, 210)
    s.text(dx + 186, 62, title, 15, extra=' font-weight="600"')
    s.text(dx + 186, 82, sub, 13, 'm')
    for i, ((p, q), w) in enumerate(zip(pairs, weights)):
        name = f'q{i}' if dx else ''
        A(f'<path class="{name}" d="M{p[0]+dx} {p[1]:g}L{q[0]+dx} {q[1]:g}" stroke="{ORANGE}" style="{look(w)}"/>')
        if dx:
            s.key(name, [(34, look(fine[i])), (48 + i % 12, look(w)), (97, look(w)), (99, look(fine[i]))])
    for layer in nodes:
        for x, y in layer:
            A(f'<circle cx="{x+dx}" cy="{y:g}" r="8" class="cell"/>')
A('<path class="wire" d="M372 147H386" marker-end="url(#lfq-ah)"/>')

# the recipe, layer by layer
s.box(0, 266, 760, 82)
s.text(16, 286, "the experts' 24 layers: 0 to 19 in 4 bits, the rest kept in 8", 13, 'm', 'start')
for i in range(24):
    x = 16 + i * 30.4
    low = i < 20
    A(f'<rect x="{x:.1f}" y="300" width="26" height="22" rx="2" fill="var(--mute)" opacity=".35"/>')
    A(f'<rect class="l{i}" x="{x:.1f}" y="300" width="26" height="22" rx="2" fill="{ORANGE if low else "var(--ink)"}"/>')
    s.text(f'{x+13:.1f}', 311, '4' if low else '8', 12, 'm', extra=' style="fill:#0f1115"' if low else ' style="fill:var(--bg)"')
    s.appear(f'l{i}', 32 + i * 1.4)
s.text(16, 336, 'layer 0', 12, 'm mu', 'start')
s.text(744, 336, 'layer 23', 12, 'm mu', 'end')

# the card
s.box(0, 362, 760, 100)
scale = 728 / BF16
A(f'<rect x="16" y="394" width="{CARD*scale:.1f}" height="22" rx="2" class="cell"/>')
s.text(16, 380, f'a {CARD} GB GPU card', 13, 'm', 'start')
A(f'<rect class="used" x="18" y="396" width="{PEAK*scale-2:.1f}" height="18" rx="2" fill="{GREEN}"/>')
A('<g class="peak">')
s.text(f'{16+CARD*scale+12:.1f}', 405, f'{PEAK} GB used at a 16k context', 13, 'm', 'start')
A('</g>')
wide = f'transform:scaleX({BF16/PEAK:.2f});fill:{RED}'
s.key('used', [(66, wide), (78, f'transform:scaleX(1);fill:{GREEN}'), (97, f'transform:scaleX(1);fill:{GREEN}'), (99, wide)])
s.css.append('.lfq .used{transform-origin:18px 405px}')
s.appear('peak', 80)
A('<g class="score">')
s.text(16, 442, 'pass rate on 84 tasks: release checkpoint 94.8%, IQ4_NL 95.0%', 13, 'm', 'start')
A('</g>')
s.appear('score', 86, off='opacity:.2')

lfhover.add(s.c, s.css, s.A, [20, 65, 92])
s.write(760, 462, f'Quantisation: the experts are rounded to 4 bits, the file shrinks from {BF16} to {IQ4} GB and fits a {CARD} GB card with the same pass rate')
