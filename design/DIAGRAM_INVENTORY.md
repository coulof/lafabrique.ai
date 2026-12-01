> **Historical.** Scan of the MkDocs-era `docs/assets/images` (2026-11-30). Images now live in `static/assets/images/`, diagrams in `assets/diagrams/`.

# Diagram inventory — docs/assets/images

Scanned 2026-11-30 on `main` (commit 55149b3). 158 files: 129 PNG, 11 MP4, 8 GIF, 4 SVG, 2 JPG, 1 WebM, 1 PDF, 1 `.excalidraw`.
No PNG or SVG carries an embedded Excalidraw scene, so the PNGs cannot be reopened in Excalidraw.

## Summary

| Category | Files | Source available |
|---|---|---|
| Drawn diagrams used in posts | 20 in 9 posts | 1 `.excalidraw`, 2 hand-written SVG, **17 PNG only** |
| Drawn diagrams not used | 3 | none |
| Charts (matplotlib-style) | 18 in `llm-bench-lab/`, 5 used | data and scripts not in this repo |
| Screenshots, GIFs, photos, logos | the rest | n/a, keep as is |
| Old hero banners | 15 in `banner/` | retire |

## Drawn diagrams used in posts

| Post | File | Kind | Source | Suggested style |
|---|---|---|---|---|
| 2026-10-29 Following a packet through OVN | `kvovn-topo/kube-ovn-topology.png` | Logical topology, zones | **SVG** next to it (hand-written, Helvetica) | B or A + zones, restyle the SVG directly |
| 2026-10-29 | `kvovn-topo/kube-ovn-asymmetric-nat.png` | Packet path | **SVG** next to it | B |
| 2026-04-17 Kube-OVN BGP speaker | `bgp-harvester/kube-ovn-bgp-1.png` | End-to-end path, vertical | PNG only | B |
| 2026-04-17 | `bgp-harvester/kube-ovn-bgp-2.png` | AS-level view, 3 nodes | PNG only | A + zones |
| 2026-03-26 Egress IPs on Harvester | `egress-ip-harvester/network-architecture.png` | Topology, nested areas | **`raw-network-diagram.excalidraw`** (same content, different name) | A + zones |
| 2025-10-01 PowerStore Metro | `powerstore-metro/metro-uniform-ALUA-1-site.png` (2.0 MB) | Sites, paths | PNG only | A + zones |
| 2025-10-01 | `powerstore-metro/metro-uniform-ALUA-3-sites.png` (1.9 MB) | Sites, paths | PNG only | A + zones |
| 2025-10-01 | `powerstore-metro/metro-uniform-local-connectivity.png` (1.3 MB) | Sites, paths | PNG only | A + zones |
| 2025-09-30 PowerScale multi-tenancy | `powerscale-multi-tenancy/allowed-networks.png` | Node networks | PNG only | A + zones |
| 2025-09-30 | `powerscale-multi-tenancy/az-network.png` | Access zones | PNG only | A + zones |
| 2025-09-30 | `powerscale-multi-tenancy/csi-network-simple.png` | Pods → storage | PNG only | A |
| 2025-09-30 | `powerscale-multi-tenancy/csi-network-detailed.png` | Pods → storage, per network | PNG only | A |
| 2025-09-30 | `powerscale-multi-tenancy/csm-authorization-isolation.png` | Proxy isolation | PNG only | A + zones |
| 2025-01-12 Disaster recovery for VMs | `gitops-csm-replication.png` | Two clusters, replication | PNG only | A + zones |
| 2024-04-29 PowerScale CSI network design | `powerscale-csi-network/access-zones.png` | Stacked blocks | PNG only | A (blocks only) |
| 2024-04-29 | `powerscale-csi-network/allowed-networks.png` | Hosts, NICs, zones | PNG only | A + zones |
| 2024-04-29 | `powerscale-csi-network/csi-plugins-architecture.png` | Component stack | PNG only | A + zones |
| 2021-01-04 Tanzu on private networks | `tanzu/tanzu_ping_error.png` | Topology with failing path | PNG only | B |
| 2021-01-04 | `tanzu/vmware-dswitch.png` | Stacked blocks | PNG only | A (blocks only) |
| 2020-12-29 cert-manager with Karavi | `karavi-obs-vxflexos.png` | Component flow | PNG only | A |

The Excalidraw-style ones (powerscale-multi-tenancy, powerstore-metro, bgp-harvester, gitops-csm-replication, egress-ip) probably have `.excalidraw` sources on the author's machine. Recovering them makes conversion much faster than redrawing from the PNG.

## Drawn diagrams not used

- `powerflex-replication-to-aws.png` (a slide export), `tanzu/tanzu_ping.png`, `azure-arc/proxy-arc.png`. Do not migrate unless a post gets its images back (see below).

## Charts

`llm-bench-lab/`: 18 charts, 5 used by 2026-02-12 *Blackwell GPUs for local LLMs* (`merged-*`). They are default matplotlib styling. To match the identity, regenerate them from the benchmark data with a house matplotlib style (Geist, white ground, family colours, no grid clutter). This is a separate track: the data and scripts are not in this repo.

## Finding: old posts lost their images

60 raster files are referenced by no post. Most of them belong to five 2020–2022 posts that contain **no image at all** today, which points to images dropped during an earlier migration:

| Post | Orphaned folder |
|---|---|
| 2020-10-01 CloudIQ webhook to ServiceNow | `snow/` (5 PNG + 1 GIF) |
| 2020-12-20 CloudIQ webhook to Slack | `slack/` (9 PNG) |
| 2022-07-10 Azure Arc with CSM | `azure-arc/` (9 files) |
| 2020-11-01 PersistentVolume static provisioning | `static-pv/` (3 files) |
| 2022-03-01 CSI PowerFlex performance | `csi-powerflex-perf/` (6 PNG) |

Also orphaned: `teams/` (3, no matching post), `egress-ip-harvester/` (3 extra screenshots), 13 extra `llm-bench-lab` charts, and root files (`csi_volume_health.png`, `csm-wizard.gif`, `volume_expansion.gif`, `powermax-sg-perf.png`, `vibe-first-config.gif`, `heading-background-example.jpg`, `coulof-avatar.png`, `stern_logo.*`).

Decision for the author: restore the images into those five posts (the old blog or Dell archive may have the original placement), or drop the orphans during the migration.

## Conversion order (suggested)

1. `egress-ip-harvester` (source exists) and `kvovn-topo` (SVG exists): validate the generator's zone support.
2. Recent posts with PNG only: `bgp-harvester`, `powerstore-metro`, `powerscale-multi-tenancy`. Ask the author for the `.excalidraw` sources first.
3. 2024 and older: convert only if the post is still worth promoting; otherwise keep the PNG in a neutral figure frame.
