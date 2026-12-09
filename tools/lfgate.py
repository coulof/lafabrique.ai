#!/usr/bin/env python3
"""lfgate — animated "one gate, three checks" scorecard of "Live, Die, Repeat".

Usage: lfgate.py > assets/diagrams/drawn/ldr-gate.svg

Numbers are llm-k8s eval/reports/dev84-inkling2mini-{p64s,p64m,p103m}-p2-*,
adr0018-step6-gate and adr0018-p103-gate (harness 1.3.0); the gate is ADR 0018,
written before any pruned model existed.
"""
import lfhover
from lfscene import Scene, GREEN, RED

s = Scene('lfga', 12)
A = s.A
s.steps(('1 the score', 0, 34), ('2 every category', 34, 66), ('3 tool discipline', 66, 100))

COLS = ((196, 'score', '93.2% or more'), (384, 'categories', 'none down over 5'), (572, 'tool calls', 'not worse than before'))
s.box(0, 42, 760, 62)
s.text(16, 62, 'the gate, written first', 13, '', 'start', ' font-weight="600"')
for x, head, rule in COLS:
    s.text(x + 94, 62, head, 13, '', extra=' font-weight="600"')
    s.text(x + 94, 86, rule, 12, 'm mu')

ROWS = (('64 experts, A', '9.7 GB', (('87.4%', False), ('CRD −14.3', False), (None, None))),
        ('64 experts, B', '9.7 GB', (('76.7%', False), (None, None), (None, None))),
        ('103 experts', '14.5 GB', (('93.6%', True), ('worst −4.7', True), ('19 blocking vs 5', False))))
for r, (name, size, cells) in enumerate(ROWS):
    y = 114 + r * 62
    s.box(0, y, 760, 52)
    s.text(16, y + 18, name, 14, '', 'start', ' font-weight="600"')
    s.text(16, y + 38, size, 12, 'm mu', 'start')
    for c, ((x, _, _), (value, ok)) in enumerate(zip(COLS, cells)):
        if value is None:
            s.text(x + 94, y + 26, 'not checked', 12, 'm mu')
            continue
        s.pill(x + 94, y + 26, 172, f'{"✓" if ok else "✕"} {value}', GREEN if ok else RED, '#0f1115' if ok else '#fff', f'col{c}')
for c, at in enumerate((12, 44, 76)):
    s.appear(f'col{c}', at, off='opacity:.12')
A('<g class="end">')
s.text(380, 318, 'none passes: the full model stays', 14, 'm', extra=' font-weight="600"')
A('</g>')
s.appear('end', 86, off='opacity:0')

lfhover.add(s.c, s.css, A, [30, 60, 94])
s.write(760, 336, 'Three pruned models against a gate fixed in advance: two fail on score, the third passes score and categories but fails on blocking commands')
