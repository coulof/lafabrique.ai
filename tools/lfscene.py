"""Shared pieces of the animated "Live, Die, Repeat" scenes: CSS-only loops that
show a complete static picture on hover and with reduced motion.

    s = Scene('lfx', seconds=12)
    s.steps(('1 first', 0, 50), ('2 second', 50, 100))
    s.box(...); s.text(...); s.appear('name', 20)
    s.write(width, height, title)
"""
ORANGE, GREEN, RED = '#f2581d', '#30ba78', '#d92d20'

class Scene:
    def __init__(self, cls, seconds):
        self.c, self.t = cls, seconds
        self.out, self.css, self.hidden = [], [], ['.bar', '.flow']
        self.A = self.out.append

    def key(self, name, frames):
        """frames: [(percent, 'css')]; the first and last also hold 0% and 100%."""
        f = [(0, frames[0][1])] + frames + [(100, frames[-1][1])]
        f = dict((f'{p:g}', v) for p, v in f)
        c = self.c
        self.css.append(f'@keyframes {c}-{name}{{' + ''.join(f'{p}%{{{v}}}' for p, v in f.items()) + '}')
        self.css.append(f'.{c} .{name}{{animation:{c}-{name} {self.t}s linear infinite}}')

    def appear(self, name, a, until=97, off='opacity:0'):
        self.key(name, [(max(a - 2, 0), off), (a, 'opacity:1'), (until, 'opacity:1'), (min(until + 2, 100), off)])

    def text(self, x, y, s, size=13, cls='', anchor='middle', extra=''):
        self.A(f'<text class="{cls}" x="{x}" y="{y}" font-size="{size}" text-anchor="{anchor}" dominant-baseline="central"{extra}>{s}</text>')

    def box(self, x, y, w, h, cls='card', extra=''):
        self.A(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="2" class="{cls}"{extra}/>')

    def pill(self, x, y, w, label, fill, ink='#0f1115', cls=''):
        self.A(f'<g class="{cls}"><rect x="{x-w/2:g}" y="{y-12}" width="{w}" height="24" rx="12" style="fill:{fill}"/>')
        self.text(x, y, label, 12, 'm', extra=f' style="fill:{ink}" font-weight="600"')
        self.A('</g>')

    def steps(self, *steps, width=760):
        n = len(steps)
        w = (width - 8 * (n - 1)) / n
        for i, (label, a, b) in enumerate(steps):
            x = i * (w + 8)
            self.box(f'{x:g}', 0, f'{w:g}', 26)
            self.A(f'<rect x="{x:g}" y="23" width="{w:g}" height="3" class="bar s{i}" fill="{ORANGE}"/>')
            self.text(f'{x+w/2:g}', 12, label, 13, 'm')
            self.key(f's{i}', [(max(a - 1, 0), 'opacity:0'), (a + 1, 'opacity:1'), (b - 1, 'opacity:1'), (min(b + 1, 100), 'opacity:0')])

    def write(self, width, height, title):
        c = self.c
        base = [
            f'.{c}{{--ink:light-dark(#101214,#eef0f3);--mute:light-dark(#5f646c,#8d939b);--bg:light-dark(#ffffff,#101214);--card:light-dark(#f2f3f5,#1a1d21)}}',
            f'.{c} text{{font-family:Geist,"Helvetica Neue",Arial,sans-serif;fill:var(--ink)}}',
            f'.{c} .m{{font-family:"Geist Mono",ui-monospace,monospace}}',
            f'.{c} .mu{{fill:var(--mute)}}',
            f'.{c} .card{{fill:var(--card)}}',
            f'.{c} .cell{{fill:var(--bg);stroke:var(--ink);stroke-width:1.5}}',
            f'.{c} .wire{{fill:none;stroke:var(--ink);stroke-width:1.5}}',
            f'.{c} .flow{{fill:none;stroke-width:2.5;stroke-linecap:round;stroke-dasharray:14 200}}',
            ','.join(f'.{c} {h}' for h in self.hidden) + '{opacity:0}',
        ]
        stop = [f'.{c}:hover *{{animation:none!important}}',
                f'@media (prefers-reduced-motion:reduce){{.{c} *{{animation:none!important}}}}']
        print(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="-4 -4 {width+8} {height+8}" class="lf-diagram {c}" role="img">')
        print(f'  <title>{title}</title>')
        print('  <style>\n    ' + '\n    '.join(base + self.css + stop) + '\n  </style>')
        print(f'  <defs><marker id="{c}-ah" viewBox="0 0 10 10" refX="10" refY="5" markerUnits="userSpaceOnUse" markerWidth="9" markerHeight="9" orient="auto"><path d="M0 0L10 5L0 10z" fill="var(--ink)"/></marker></defs>')
        print('\n'.join(self.out))
        print('</svg>')
