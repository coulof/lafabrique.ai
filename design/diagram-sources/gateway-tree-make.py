#!/usr/bin/env python3
"""Kube-OVN VPC gateway decision tree, transit-line style, with a light animation:
a packet walks one route at a time (egress, OVN, NAT), the route lights up, the terminus pulses.
CSS only; hover or reduced motion shows the static, complete tree."""
EG, OVN, NAT = 'var(--eg,#0b5f7a)', '#30ba78', '#2c46d1'
INK = 'var(--ink,#101214)'
ROUTES = [  # id, colour, path, terminus y
    ('eg', EG, 'M80 240H160L280 120H320L380 60H780', 60),
    ('ovn', OVN, 'M80 240H160L280 120H440L560 240H780', 240),
    ('nat', NAT, 'M80 240H160L280 360H320L380 420H780', 420),
]
STYLE = '''  <style>
    .lf-gwt{--ink:light-dark(#101214,#eef0f3);--mute:light-dark(#5f646c,#8d939b);--bg:light-dark(#ffffff,#101214);--eg:light-dark(#0b5f7a,#4fa9c4)}
    .lf-gwt text{font-family:Geist,"Helvetica Neue",Arial,sans-serif;fill:var(--ink,#101214)}
    .lf-gwt .lf-m{font-family:"Geist Mono",ui-monospace,monospace}
    .lf-gwt .lf-mu{fill:var(--mute,#5f646c)}
    .lf-gwt .lf-n{font-size:15px;font-weight:500;letter-spacing:-0.01em}
    .lf-gwt .lf-d{font-size:12px}
    .lf-gwt .lf-bg{fill:var(--bg,#ffffff)}
    /* motion: one route every 3 s on a 9 s loop */
    .lf-gwt .lf-base{animation:lf-dim 9s linear infinite}
    .lf-gwt .lf-route{opacity:0;animation:lf-route 9s linear infinite}
    .lf-gwt .lf-dot{opacity:0;offset-rotate:0deg;animation:lf-dot 9s linear infinite}
    .lf-gwt .lf-end{transform-box:fill-box;transform-origin:center;animation:lf-pulse 9s ease-out infinite}
    .lf-gwt .lf-r1{animation-delay:-6s}
    .lf-gwt .lf-r2{animation-delay:-3s}
    @keyframes lf-dim{0%,100%{opacity:.3}}
    @keyframes lf-route{0%{opacity:0}3%,30%{opacity:1}33%,100%{opacity:0}}
    @keyframes lf-dot{0%,3%{opacity:0;offset-distance:0%}5%{opacity:1;offset-distance:0%}26%{opacity:1;offset-distance:100%}29%,100%{opacity:0;offset-distance:100%}}
    @keyframes lf-pulse{0%,25%{transform:scale(1)}28%{transform:scale(1.3)}33%,100%{transform:scale(1)}}
    .lf-gwt:hover .lf-base{animation:none;opacity:1}
    .lf-gwt:hover .lf-route,.lf-gwt:hover .lf-dot{animation:none;opacity:0}
    .lf-gwt:hover .lf-end{animation:none}
    @media (prefers-reduced-motion:reduce){.lf-gwt *{animation:none!important}.lf-gwt .lf-base{opacity:1}.lf-gwt .lf-route,.lf-gwt .lf-dot{opacity:0}}
  </style>'''

def lab(x, y, s):
    w = len(s) * 7.3 + 14
    return (f'<rect class="lf-bg" x="{x-w/2:.0f}" y="{y-11}" width="{w:.0f}" height="22"/>'
            f'<text class="lf-m lf-d lf-mu" x="{x}" y="{y}" text-anchor="middle" dominant-baseline="central">{s}</text>')

def term(i, y, col, name, sub):
    return (f'<g id="{name.lower().replace(" ", "-")}"><rect class="lf-end lf-r{i}" x="763" y="{y-17}" width="34" height="34" rx="2" fill="{col}"/>'
            f'<text class="lf-n" x="812" y="{y-9}" dominant-baseline="central">{name}</text>'
            f'<text class="lf-m lf-d lf-mu" x="812" y="{y+13}" dominant-baseline="central">{sub}</text></g>')

def main():
    b = []
    b.append('  <!-- base tree: ink until the last decision, then the gateway colour -->')
    b.append('  <g class="lf-base" fill="none" stroke-width="5" stroke-linejoin="round">'
             f'<path d="M80 240H160L280 120H320" stroke="{INK}"/><path d="M160 240L280 360H320" stroke="{INK}"/>'
             f'<path d="M320 120H440L560 240H600" stroke="{INK}"/><path d="M320 360H440L560 240" stroke="{INK}"/>'
             f'<path d="M320 120L380 60H780" stroke="{EG}"/><path d="M320 360L380 420H780" stroke="{NAT}"/>'
             f'<path d="M600 240H780" stroke="{OVN}"/><path d="M600 240L780 420" stroke="{NAT}"/></g>')
    b.append('  <!-- animated routes, drawn over the base, one at a time -->')
    for i, (rid, col, d, _) in enumerate(ROUTES):
        b.append(f'  <path class="lf-route lf-r{i}" d="{d}" fill="none" stroke="{col}" stroke-width="7" stroke-linejoin="round"/>')
    b.append('  <!-- answers -->')
    b.append('  <g id="answers">' + lab(220, 180, 'no · outbound') + lab(220, 300, 'yes · inbound') + lab(350, 90, 'yes') + lab(396, 120, 'no')
             + lab(350, 390, 'yes') + lab(396, 360, 'no') + lab(690, 240, 'yes') + lab(690, 330, 'no') + '</g>')
    b.append('  <!-- questions: open stations -->')
    b.append(f'  <g id="stations" stroke="{INK}" stroke-width="3" fill="var(--bg,#ffffff)">'
             '<circle cx="80" cy="240" r="11"/><circle cx="320" cy="120" r="11"/><circle cx="320" cy="360" r="11"/><circle cx="600" cy="240" r="11"/></g>')
    b.append('  <g id="questions">'
             '<text class="lf-n" x="58" y="190">Need inbound</text><text class="lf-n" x="58" y="209">access?</text>'
             '<text class="lf-m lf-d lf-mu" x="58" y="282">EIP · FIP · DNAT</text>'
             '<text class="lf-n" x="282" y="160">ECMP across several</text><text class="lf-n" x="282" y="179">gateway instances?</text>'
             '<text class="lf-n" x="282" y="301">Per-EIP QoS, Service</text><text class="lf-n" x="282" y="320">takeover or shared DNAT?</text>'
             '<text class="lf-n" x="572" y="192">VLAN provider network</text><text class="lf-n" x="572" y="211">on the nodes?</text></g>')
    b.append('  <!-- termini -->')
    b.append('  ' + term(0, 60, EG, 'Egress gateway', 'outbound · ECMP') + term(1, 240, OVN, 'OVN gateway', 'OVN NAT rules') + term(2, 420, NAT, 'NAT gateway', 'EIP · FIP · DNAT'))
    b.append('  <!-- packets: one per route, moving along its path -->')
    for i, (rid, col, d, _) in enumerate(ROUTES):
        b.append(f'  <rect class="lf-dot lf-r{i}" x="-8" y="-8" width="16" height="16" rx="2" fill="var(--bg,#ffffff)" stroke="{col}" stroke-width="4" style="offset-path:path(\'{d}\')"/>')
    title = ('Which Kube-OVN gateway for a VPC. Need inbound access? No: need ECMP across several gateway instances? Yes: egress gateway; no: go to the VLAN question. '
             'Yes: per-EIP QoS, Service takeover or shared DNAT? Yes: NAT gateway; no: go to the VLAN question. VLAN provider network available on the nodes? Yes: OVN gateway; no: NAT gateway.')
    return ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 960 480" class="lf-diagram lf-gwt" role="img">\n'
            f'  <title>{title}</title>\n{STYLE}\n' + '\n'.join(b) + '\n</svg>\n')

open('/home/claude/tree/kube-ovn-vpc-gateway-tree.svg', 'w').write(main())
print('ok')
