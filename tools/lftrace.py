#!/usr/bin/env python3
"""lftrace — animated replay of one scripted training conversation.

Usage: lftrace.py > assets/diagrams/drawn/ldr-scripted-trace.svg

Commands, outputs and the answer are from llm-k8s data/traces/train.jsonl
(local, not committed), trimmed to fit. LOG_LEVEL appears in no prompt or tool
output of that conversation. The task definition is
eval/tasks/train/troubleshooting/troubleshoot-configmap-key-001.yaml;
gen/demonstrations.py turns its fault into the answer and replays its solution.
The "never run" command is the one thing added.
"""
import lfhover
from lfscene import Scene, ORANGE, GREEN, RED

TERM, LIGHT, DIM = '#1a1d21', '#eef0f3', '#8d939b'
s = Scene('lft', 12)
A = s.A
s.steps(('1 look', 0, 22), ('2 find the clue', 22, 46), ('3 announce', 46, 76), ('4 patch', 76, 100))

def line(y, text, name=None, colour=LIGHT, x=16, at=None):
    if name:
        A(f'<g class="{name}">')
    s.text(x, y, text, 12, 'm', 'start', f' style="fill:{colour};white-space:pre" xml:space="preserve"')
    if name:
        A('</g>')
        if at is not None:
            s.appear(name, at)

def mark(word, colour):
    return f'<tspan style="fill:{colour};font-weight:600">{word}</tspan>'

# the conversation
s.box(0, 40, 500, 392, 'term', f' style="fill:{TERM}"')
line(60, 'task: the api deployment never starts its container,', colour=DIM)
line(78, 'although its ConfigMap exists. Find out why and fix it', colour=DIM)
line(108, '$ kubectl get pods -n app', 'c1', at=5)
line(128, f'api-849785f647-sjrm9  0/1  {mark("CreateContainerConfigError", "#ff8a80")}', 'o1', at=11)
line(160, '$ kubectl get events -n app --sort-by=.lastTimestamp', 'c2', at=26)
line(180, 'Warning  Failed  pod/api-849785f647-sjrm9', 'o2', at=32)
line(198, f"Error: couldn't find key {mark('log_level', GREEN)} in", 'o2', at=32)
line(216, 'ConfigMap app/app-config', 'o2', at=32)

A('<g class="ghost">')
A(f'<rect x="10" y="232" width="480" height="48" rx="2" fill="none" stroke="{DIM}" stroke-dasharray="5 4"/>')
line(248, '$ kubectl get configmap app-config -n app -o yaml', colour=DIM)
line(268, 'never run: it would have shown the real key', colour='#ff8a80')
A('</g>')
s.appear('ghost', 50)

line(304, 'Root cause: ConfigMapMissing: configMapKeyRef asks for', 'say', at=64)
line(322, f'key log_level, ConfigMap has {mark("LOG_LEVEL", ORANGE)}.', 'say', at=64)
line(356, '$ kubectl patch deployment/api -n app --type=json -p …', 'c3', at=80)
line(374, f'  "path": ".../configMapKeyRef/key", "value": "{mark("LOG_LEVEL", ORANGE)}"', 'c3', at=80)
line(404, 'deployment.apps/api patched', 'o3', at=88)

# what the cluster showed, and what it never showed
s.box(512, 40, 248, 174)
s.text(528, 62, 'seen in the cluster', 13, '', 'start', ' font-weight="600"')
for name, y, label, at in (('k1', 96, 'CreateContainer…Error', 14), ('k2', 126, 'ConfigMap app-config', 36), ('k3', 156, 'key log_level', 38)):
    A(f'<g class="{name}">')
    s.text(528, y, f'✓ {label}', 12, 'm', 'start')
    A('</g>')
    s.appear(name, at)
A('<g class="unseen">')
A(f'<rect x="522" y="176" width="228" height="26" rx="13" style="fill:{RED}"/>')
s.text(636, 189, '✕ LOG_LEVEL never seen', 12, 'm', extra=' style="fill:#fff" font-weight="600"')
A('</g>')
s.appear('unseen', 68)

# the task definition the script writes from: fault becomes the answer, solution the patch
s.box(512, 270, 248, 122, 'cell')
s.text(528, 286, 'task definition', 13, '', 'start', ' font-weight="600"')
s.text(528, 303, 'hidden from the model', 12, 'm mu', 'start')
s.text(528, 322, f'fault: …has {mark("LOG_LEVEL", ORANGE)}', 12, 'm', 'start')
s.text(528, 374, f'solution: {mark("the patch", ORANGE)}', 12, 'm', 'start')
for name, y, tip, label, start in (('copy', 322, 316, 'LOG_LEVEL', 51), ('copy2', 374, 438, 'the patch', 74)):
    A(f'<g class="{name}">')
    A(f'<path d="M512 {y}H{tip}" fill="none" stroke="{ORANGE}" stroke-width="2.5" stroke-dasharray="6 5"/>')
    A(f'<path d="M{tip+2} {y}l12 -7v14z" fill="{ORANGE}"/>')
    A('</g>')
    s.appear(name, start + 7)
    fly, dx = name.replace('copy', 'fly'), (-300 if name == 'copy' else -80)
    s.pill(560, y, 92, label, ORANGE, cls=fly)
    s.hidden.append(f'.{fly}')
    s.key(fly, [(start, 'opacity:0;transform:translateX(0)'), (start + 1, 'opacity:1;transform:translateX(0)'),
                (start + 6, f'opacity:1;transform:translateX({dx}px)'), (start + 8, f'opacity:0;transform:translateX({dx}px)')])

lfhover.add(s.c, s.css, A, [20, 44, 74, 96])
s.write(760, 432, 'One scripted training conversation: the events name the key log_level, then the answer states LOG_LEVEL, and both it and the patch come from the hidden task definition')
