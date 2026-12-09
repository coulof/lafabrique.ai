#!/usr/bin/env python3
"""lfstale — animated stale-object bug scene of "Live, Die, Repeat".

Usage: lfstale.py > assets/diagrams/drawn/ldr-stale.svg

The reset deleted a fixed list of kinds that missed GRPCRoute (and three more),
so a later attempt could pass on a leftover (llm-k8s notes L36, commit 0414edc).
"""
import lfhover
from lfscene import Scene, ORANGE, GREEN, RED

s = Scene('lfst', 12)
A = s.A
s.steps(('1 attempt one', 0, 26), ('2 clean up', 26, 50), ('3 attempt two', 50, 76), ('4 verdict', 76, 100))

s.box(0, 42, 200, 220)
s.text(100, 62, 'the model', 15, extra=' font-weight="600"')
layers = [(40, 3), (80, 5), (120, 5), (160, 3)]
nodes = [[(x, 160 + (j - (n - 1) / 2) * 30) for j in range(n)] for x, n in layers]
for a, b in zip(nodes, nodes[1:]):
    for i, p in enumerate(a):
        for j, q in enumerate(b):
            w = ((i * 7 + j * 3 + p[0]) % 10) / 10
            A(f'<path d="M{p[0]} {p[1]:g}L{q[0]} {q[1]:g}" stroke="{ORANGE}" stroke-width="{.3+1.8*w:.2f}" opacity="{.12+.6*w:.2f}"/>')
for layer in nodes:
    for x, y in layer:
        A(f'<circle cx="{x}" cy="{y:g}" r="7" class="cell"/>')

s.box(420, 42, 340, 220)
s.text(590, 62, 'kind cluster', 15, extra=' font-weight="600"')
A('<g class="route">')
s.box(480, 112, 220, 56, 'cell')
s.text(590, 140, 'GRPCRoute "echo"', 13, 'm')
A('</g>')
s.appear('route', 14)
A('<g class="web">')
s.box(480, 188, 220, 40, 'cell')
s.text(590, 208, 'Deployment, Service', 13, 'm')
A('</g>')
s.key('web', [(30, 'opacity:1'), (36, 'opacity:0'), (52, 'opacity:0'), (54, 'opacity:1')])

def message(name, y, label, back=False, at=0, until=97):
    A(f'<g class="{name}">')
    d = f'M418 {y}H204' if back else f'M202 {y}H416'
    A(f'<path class="wire" d="{d}" marker-end="url(#lfst-ah)"/>')
    s.text(310, y - 12, label, 12, 'm')
    A('</g>')
    s.appear(name, at, until)

message('make', 100, 'apply GRPCRoute', at=8, until=24)
message('look', 160, 'get grpcroute', at=58)
message('found', 220, 'it already exists', back=True, at=66)

A('<g class="miss">')
s.pill(590, 244, 280, 'reset list forgot GRPCRoute', RED, '#fff')
A('</g>')
s.appear('miss', 40)

s.box(0, 276, 760, 56)
A('<g class="verdict">')
s.pill(100, 304, 150, '✓ PASS', GREEN)
s.text(200, 304, 'the verifier finds the route. The second attempt wrote nothing.', 13, 'm', 'start')
A('</g>')
s.appear('verdict', 82, off='opacity:.12')

lfhover.add(s.c, s.css, A, [20, 46, 72, 94])
s.write(760, 332, 'The stale object: the clean-up forgets the route created by the first attempt, so the second attempt finds it, writes nothing and still passes')
