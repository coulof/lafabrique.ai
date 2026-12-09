#!/usr/bin/env python3
"""lfagent — animated guarded agent scene of "Live, Die, Repeat".

Usage: lfagent.py > assets/diagrams/drawn/ldr-agent.svg

The rules are llm-k8s ADR 0017 (`k8s-slm agent ask`). The three commands are
examples.
"""
import lfhover
from lfscene import Scene, ORANGE, GREEN, RED

AMBER = '#f5b83d'
s = Scene('lfag', 12)
A = s.A
s.steps(('1 read', 0, 34), ('2 write', 34, 66), ('3 destroy', 66, 100))

ROWS = (('get pods', GREEN, '#0f1115', 'runs', 'read verbs run in every mode'),
        ('scale deploy web --replicas=3', AMBER, '#0f1115', 'asks y/n', 'needs write mode, then your approval'),
        ('delete namespace app', RED, '#fff', 'blocked', 'needs a flag and the command retyped'))
for r, (command, colour, ink, verdict, rule) in enumerate(ROWS):
    y = 42 + r * 92
    s.box(0, y, 760, 82)
    s.text(16, y + 20, 'model asks', 12, 'm mu', 'start')
    s.box(16, y + 34, 250, 32, 'cell')
    s.text(141, y + 50, command, 12, 'm')
    A(f'<path class="wire" d="M268 {y+50}H318" marker-end="url(#lfag-ah)"/>')
    A(f'<rect class="gate{r}" x="322" y="{y+14}" width="16" height="56" rx="2" fill="{colour}"/>')
    A(f'<g class="row{r}">')
    s.pill(410, y + 50, 112, verdict, colour, ink)
    s.text(478, y + 50, rule, 12, 'm', 'start')
    A('</g>')
    a = 8 + r * 33
    s.appear(f'row{r}', a, off='opacity:.12')
    s.appear(f'gate{r}', a, off='opacity:.25')
s.box(0, 322, 760, 44)
s.text(380, 344, 'every call goes to an audit log · Kubernetes RBAC is the real boundary', 13, 'm')

lfhover.add(s.c, s.css, A, [28, 60, 94])
s.write(760, 366, 'A guarded agent: reads run, writes need approval, destructive commands need a flag and a retyped command, and every call is logged')
