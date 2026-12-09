# Kube-OVN VPC lab notes (2026-11-30)

Cluster: Harvester v1.9.0, Kube-OVN v1.16.2, 4 nodes. Tenants A (OVN Gateway), B (VPC NAT Gateway), C (VPC Egress Gateway).
Raw outputs: `0*.txt`, `kvovn-topo-*.ansi`. Images: `static/assets/images/kube-ovn-vpc/`.

## Done (cluster side)
| Capture | Files |
|---|---|
| NAT per logical router | `01-ovn-nat.txt`, `ovn-nat-lists.png` |
| Routes and policies | `02-routes-policies.txt`, `ovn-routes-policies.png` |
| NAT inside the gateways | `03-gateway-iptables.txt`, `gateway-iptables.png` |
| Created objects | `04-objects.txt`, `objects.png` |
| Failing state before the label | `05-failing-state.txt`, `failing-state.png` |
| Inbound from the transit subnet | `06-inbound-from-transit.txt`, `inbound-from-transit.png` |
| kvovn-topo views | `kvovn-topo-{vpcs,chassis,workloads}.{ansi,png}` (Problems and Changes were empty, not kept) |

## Findings that touch the article
- **Tenant A's DNAT is an OVN load balancer, not a NAT entry.** `lr-nat-list vpc-tenant-a` shows only the `snat` line; the port forward 10.144.124.16:2222 -> 192.168.56.34:22 is in `lr-lb-list`. Fig. 3 and the "where is the NAT" story should say so.
- **Tenant C: no router link for `external-vpc-tenant-c`.** kvovn-topo shows the logical switch port without a `router` link (only tenants A and B are linked). Its egress path goes through the gateway pod, so this does not break SNAT, but the VPC's `enableExternal: true` in the manifest has no visible effect here.
- **kvovn-topo chassis view** shows `active gateway for LRP vpc-tenant-a-external [GW active hv-04]`: a ready screenshot for the node-label note.
- **Inbound from the transit subnet** (pod at .22): tenant C's .19:2222 is refused (gateway pod answers, no DNAT, as designed); .16:2222 and .20:2222 time out. From the Mac (VPN) every transit address times out on 2222. Cause unknown: the iptables and OVN rules are correct (`SHARED_DNAT ... --to-destination 192.168.56.50:22`, the LB for A), so the guest side (sshd, guest firewall) is the suspect.

## Not done (needs access inside the VMs)
Source-IP capture, throughput and failover ping races all need a command shell in tenant VMs. They have no serial console output, `guest-exec` is disabled and SSH on the DNAT ports does not answer. `vm-client` (10.144.102.15) cannot reach the transit subnet.

## Cluster state left behind
- Namespace `lab-tools` with pod `nettest` (transit address .22, netshoot). Delete with `kubectl delete ns lab-tools` when done.
- Node `hv-04` labeled `ovn.kubernetes.io/external-gw=true`.
- `vpc-tenant-c-external` OvnEip pinned to .21; `gw-tenant-c` carries the multus default-network annotation.
