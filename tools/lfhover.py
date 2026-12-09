"""Hover, tap or focus a step header of an animated scene to see that step alone.

The still picture of a step is read from the scene's own keyframes at a chosen
percentage of the loop, so it cannot drift from the animation.
"""
import re

def add(c, css, A, at, width=760):
    """c: scene class; css: its rule list; A: appends SVG; at: one loop percentage per step."""
    frames = {}
    for rule in css:
        if m := re.match(rf'@keyframes {c}-([\w-]+)\{{(.*)\}}$', rule):
            frames[m[1]] = [(float(p), v) for p, v in re.findall(r'([\d.]+)%\{([^}]*)\}', m[2])]
    n = len(at)
    w = (width - 8 * (n - 1)) / n
    for i in range(n):
        A(f'<rect class="hit{i}" x="{i*(w+8):g}" y="0" width="{w:g}" height="26" fill="transparent" '
          f'tabindex="0" style="cursor:pointer" aria-label="show step {i+1}"/>')
    # focus first, so a pointer over another header wins over an earlier tap
    for state in ('focus', 'hover'):
        for i, p in enumerate(at):
            on = f'.{c}:has(.hit{i}:{state})'
            css.append(f'{on} *{{animation:none!important}}')
            for name, f in frames.items():
                value = [v for q, v in f if q <= p][-1]
                css.append(f'{on} .{name}{{' + ''.join(f'{d}!important;' for d in value.split(';')) + '}')
            css.append(f'{on} .flow{{opacity:0!important}}')
