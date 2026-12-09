#!/usr/bin/env python3
"""lfwatch — animated "the command that never returns" scene of "Live, Die, Repeat".

Usage: lfwatch.py > assets/diagrams/drawn/ldr-watch.svg

Top: `get pods -w` streams until the 300 s sandbox timeout. Bottom: with the
prompt rules the command returns. 35 and 4 of 1260 attempts and the pass rates
are llm-k8s eval/reports/dev84-inkling2mini-iq4nl-p{1,2}-s*-n3. The loop is not
to scale.
"""
import random
import lfhover
from lfscene import Scene, ORANGE, GREEN, RED

rng = random.Random(8)
s = Scene('lfw', 12)
A = s.A
s.steps(('1 the model calls', 0, 25), ('2 the cluster answers', 25, 70), ('3 count the damage', 70, 100))

def network(top):
    layers = [(40, 3), (88, 5), (136, 5), (184, 3)]
    nodes = [[(x, top + 92 + (j - (n - 1) / 2) * 22) for j in range(n)] for x, n in layers]
    for a, b in zip(nodes, nodes[1:]):
        for p in a:
            for q in b:
                w = rng.uniform(0.05, 1)
                A(f'<path d="M{p[0]} {p[1]:g}L{q[0]} {q[1]:g}" stroke="{ORANGE}" stroke-width="{0.3+1.8*w:.2f}" opacity="{0.12+0.6*w:.2f}"/>')
    for layer in nodes:
        for x, y in layer:
            A(f'<circle cx="{x}" cy="{y:g}" r="7" class="cell"/>')

def lane(top, title, command):
    s.box(0, top, 760, 156)
    s.text(16, top + 20, title, 15, anchor='start', extra=' font-weight="600"')
    network(top)
    A(f'<path class="wire" d="M200 {top+92}H416" marker-end="url(#{s.c}-ah)"/>')
    s.box(226, top + 64, 164, 22, 'cell')
    s.text(308, top + 75, command, 12, 'm')
    s.box(420, top + 40, 150, 104, 'cell')

# prompt v1: the stream never ends
lane(42, 'First prompt', 'get pods -w')
for i in range(5):
    s.text(495, 98 + i * 17, 'web 0/1 Pending', 12, f'm line{i}')
    s.appear(f'line{i}', 28 + i * 7)
s.box(586, 82, 158, 104, 'cell')
s.text(665, 102, 'timeout', 12, 'm mu')
A(f'<rect x="600" y="118" width="130" height="14" rx="2" fill="var(--mute)" opacity=".3"/>')
A(f'<rect class="clock" x="600" y="118" width="130" height="14" rx="2" fill="{RED}"/>')
s.css.append('.lfw .clock{transform-origin:600px 125px}')
s.key('clock', [(26, 'transform:scaleX(0)'), (68, 'transform:scaleX(1)'), (97, 'transform:scaleX(1)'), (99, 'transform:scaleX(0)')])
s.pill(665, 162, 130, '300 s lost', RED, '#fff', 'lost')
s.appear('lost', 70)

# prompt v2: it returns
lane(214, 'With three rules', 'get pods')
A('<g class="once">')
s.text(495, 306, 'web 0/1 Pending', 12, 'm')
A('</g>')
s.appear('once', 30)
A(f'<g class="back"><path class="wire" d="M420 338H200" marker-end="url(#{s.c}-ah)"/>')
s.text(308, 352, 'returns at once', 12, 'm mu')
A('</g>')
s.appear('back', 36)
s.pill(665, 306, 130, 'next step', GREEN, cls='next')
s.appear('next', 44)

s.box(0, 384, 760, 96)
s.text(16, 404, '84 tasks, 1,260 attempts each', 13, anchor='start', extra=' font-weight="600"')
for y, label, blocked, rate, cls in ((428, 'first prompt', 35, '95.0%', 'v1'), (456, 'with the rules', 4, '95.5%', 'v2')):
    s.text(16, y, label, 13, 'm', 'start')
    for i in range(35):
        fill = RED if i < blocked else 'none'
        stroke = RED if i < blocked else 'var(--mute)'
        A(f'<rect class="{cls}" x="{150+i*9.4:.1f}" y="{y-9}" width="7" height="18" fill="{fill}" stroke="{stroke}"/>')
    s.text(492, y, f'{blocked} blocked', 13, 'm', 'start')
    s.text(744, y, f'pass rate {rate}', 13, 'm', 'end')
    s.appear(cls, 72 if cls == 'v1' else 82, off='opacity:.2')

lfhover.add(s.c, s.css, s.A, [22, 68, 92])
s.write(760, 480, 'A blocking kubectl watch costs 300 seconds; three prompt rules cut blocked attempts from 35 to 4 of 1,260 while the pass rate barely moves')
