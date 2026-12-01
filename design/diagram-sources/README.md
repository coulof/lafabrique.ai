# Diagram sources

Editable sources and superseded versions of diagrams. Not published (outside `static/` and `assets/`).

| File | What it is |
|---|---|
| `egress-ip-raw-network-diagram.excalidraw` | Excalidraw source of the old egress IP network architecture figure. The published figure is now `assets/diagrams/drawn/egress-ip-network-architecture.svg`. |
| `kvovn-topo-kube-ovn-topology-old.svg` | Earlier hand-written topology SVG (Helvetica). Replaced by `assets/diagrams/drawn/kube-ovn-topology.svg`. |
| `kvovn-topo-kube-ovn-asymmetric-nat-old.svg` | Earlier hand-written asymmetric NAT SVG. Replaced by `assets/diagrams/drawn/kube-ovn-asymmetric-nat.svg`. |
| `gateway-tree-make.py` | One-off script that drew the animated gateway decision tree. It writes to a hard-coded path outside the repo (`/home/claude/tree/`); the published figure is `assets/diagrams/drawn/kube-ovn-vpc-gateway-tree.svg` and is maintained by hand now. |
| `harvester-iso-architecture-flow.svg` | SVG that no post uses. Kept in case the Harvester ISO post needs it. |

Where diagrams live:
- `assets/diagrams/drawn/`: hand-made SVGs, maintained by hand.
- `assets/diagrams/generated/`: output of `task diagrams` from `content/**/*.diagram.yaml`. Do not edit.
