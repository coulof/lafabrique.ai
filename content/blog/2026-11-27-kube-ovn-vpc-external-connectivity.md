---
date: 2026-11-27
title: "Getting a Kube-OVN VPC out to the LAN"
slug: "getting-a-kube-ovn-vpc-out-to-the-lan"
description: "Three ways to connect a Kube-OVN custom VPC to the external network, what each one does, how to choose between them, and what to check before you commit."
family: "net"
subtopic: "Kube-OVN"
categories:
  - "Kubernetes"
  - "Networking"
  - "Harvester"
authors:
  - "coulof"
callouts:
  - {value: "3", label: "ways to connect a custom VPC to the external network"}
  - {value: "0", label: "gateway pods in the data path with the OVN Gateway"}
  - {value: "3 s", label: "until BFD declares a peer down, with the defaults"}
draft: true
---

A Kube-OVN custom VPC can reach the external network in three ways :

* **[VPC NAT Gateway](https://kubeovn.github.io/docs/stable/en/vpc/vpc/#create-vpc-nat-gateway)** : a pod translates the traffic with `iptables`. Pick it for [FIP](https://kubeovn.github.io/docs/stable/en/vpc/vpc/#create-floating-ip), [DNAT](https://kubeovn.github.io/docs/stable/en/vpc/vpc/#create-dnat-rules), [per-EIP QoS](https://kubeovn.github.io/docs/stable/en/vpc/vpc-qos/#eip-qos), or [Service takeover](https://kubeovn.github.io/docs/stable/en/vpc/vpc/#vpc-nat-gateway-taking-over-kubernetes-services).
* **[OVN Gateway](https://kubeovn.github.io/docs/stable/en/vpc/ovn-eip-fip-snat/)** : the OVN logical router does the NAT, with no gateway pod. Pick it when you want NAT inside OVN and can provide a VLAN subnet.
* **[VPC Egress Gateway](https://kubeovn.github.io/docs/stable/en/vpc/vpc-egress-gateway/)** : several pods share outbound SNAT through ECMP. Pick it for outbound-only traffic with a stable source IP.

<!--more-->

## Three modes, one router

{{< diagram "kube-ovn-vpc-exits-rows" "Three ways out of a Kube-OVN VPC, one line each from the OVN logical router to the external network" >}}

* **NAT Gateway.** Traffic leaves OVN, goes through a multi-NIC pod, and `iptables` translates it there.
* **OVN Gateway.** The logical router does the NAT. No gateway pod sits in the data path.
* **Egress Gateway.** Several gateway pods share the load through ECMP. They do SNAT only.

> [!NOTE] Macvlan
> macvlan gives a pod its own MAC address on a physical NIC, so the pod appears as a separate device on the LAN. It needs a network that accepts several MACs per port, so it does not work on public clouds.

> [!NOTE] BFD
> BFD (Bidirectional Forwarding Detection, RFC 5880) is a hello protocol between two peers. The peer is declared down after `multiplier × minRX` ms without a hello, 3 s with the defaults (1000 ms, 3). The router then drops that next hop. Lower `minRX` and `multiplier` to fail over faster; the docs claim under one second.

> [!NOTE] Terms
> **EIP** is an external IP owned by the VPC. **FIP** maps one external IP to one pod or VM. **SNAT** rewrites the source address of outbound traffic, **DNAT** rewrites the destination of inbound traffic (a port forward). **ECMP** spreads flows over several equal next hops. **LRP** is a logical router port.

## How the OVN Gateway attaches

1. A `ProviderNetwork` names the host NIC, a `Vlan` sets the VLAN ID, and a `Subnet` on that VLAN holds the external CIDR.
2. `enableExternal` or `extraExternalSubnets` on the VPC makes the controller create a router port named `<vpc>-<external-subnet>`.
3. You choose the gateway nodes by labeling them `ovn.kubernetes.io/external-gw=true`. The controller puts the labeled nodes in the router port's gateway chassis list.
4. NAT happens on the router. The active chassis sends traffic out of its physical NIC, and BFD handles chassis failover.

> [!NOTE] Why is the label not automatic ?
> The controller only sets the label itself on the legacy path : the `ovn-external-gw-config` ConfigMap for the default VPC, where you list nodes in `external-gw-nodes`. On the CRD path (custom VPC with `enableExternal` or `extraExternalSubnets`), I found no code that labels nodes, so it stays your choice. That makes sense : only nodes wired to the external VLAN can be gateways. With no ready labeled node, the router port has no chassis and the reconcile fails. I reproduced it on v1.16.2 : nothing labeled the nodes and the controller logged `no external gw nodes` (see [the lab]({{< relref "2026-12-01-kube-ovn-gateways-harvester-lab.md" >}})).

## Feature comparison

| | NAT Gateway | OVN Gateway | Egress Gateway |
| --- | --- | --- | --- |
| CRDs | `IptablesEIP`, `IptablesFIPRule`, `IptablesSnatRule`, `IptablesDnatRule` | `OvnEip`, `OvnFip`, `OvnSnatRule`, `OvnDnatRule` | `VpcEgressGateway` |
| SNAT | Yes | Yes (subnet CIDR or single IP) | Yes |
| EIP, FIP, DNAT | Yes | Yes | No |
| Gateway pod in data path | Yes | No | Yes |
| High availability | Replicas with BFD | BFD through the VPC `enableBfd` | ECMP active-active with BFD |
| Throughput scaling | No | Not documented | Yes, add replicas |
| Per-EIP QoS | Yes (`qosPolicy`) | No QoS field in the CRDs | Not documented |
| Service takeover | Yes | Not documented | Not documented |
| Load-balanced DNAT (`type: share`) | Yes (not in the v1.16.2 CRDs) | No | No |
| BGP / EVPN | BGP speaker | Not documented | BGP and EVPN |
| Needs macvlan | Yes | No, provider network and VLAN subnet | Yes |

"Not documented" means the docs and CRD specs are silent. It does not mean unsupported.

## Choosing

{{< diagram "kube-ovn-vpc-gateway-tree" "Which Kube-OVN gateway fits a VPC" >}}

* **FIP or DNAT, per-EIP QoS, or Service takeover :** NAT Gateway. It has the most features.
* **FIP or DNAT without a gateway pod :** OVN Gateway. You need to be comfortable with OVN, and the external subnet must be a provider-network VLAN subnet. Or use [kvovn-topo]({{< relref "2026-10-29-following-a-packet-through-ovn.md" >}}) to help you ;-)
* **Outbound only, stable source IP, several gateway instances :** Egress Gateway.
* **Public cloud :** neither NAT Gateway nor Egress Gateway, because macvlan needs user-defined MACs. Whether the OVN Gateway works there is unverified.

## Limits

> [!WARNING] Know these before you pick
> * Egress Gateway does not record the source address translation mapping (which pod IP became which egress IP).
> * NAT Gateway Service takeover supports `ExternalTrafficPolicy: Cluster` only.
> * OVN Gateway does not maintain routes for additional external networks. Configure them in the VPC spec.
> * Whether the modes can be mixed in one VPC is unverified.

## The lab

I ran the three modes side by side on a Harvester cluster, one tenant VPC each, with the manifests, the traps I hit and a failover test: [Three Kube-OVN gateways on a Harvester lab]({{< relref "2026-12-01-kube-ovn-gateways-harvester-lab.md" >}}).

## Conclusion

Start from what the VPC must offer. Inbound access or a floating IP points to the NAT Gateway, or to the OVN Gateway if you want no gateway pod. Outbound only, with a stable source address and several instances, points to the Egress Gateway. Read the limits above before you commit, then check the choice on a lab. The question I have not answered is how BGP changes this picture.

## Further reading

* [Kube-OVN VPC Egress Gateway](https://kubeovn.github.io/docs/stable/en/vpc/vpc-egress-gateway/)
* [Kube-OVN VPC and VPC NAT Gateway](https://kubeovn.github.io/docs/stable/en/vpc/vpc/)
* [Kube-OVN OVN EIP, FIP and SNAT](https://kubeovn.github.io/docs/stable/en/vpc/ovn-eip-fip-snat/)
* [Harvester v1.9 : Kube-OVN VPC](https://docs.harvesterhci.io/v1.9/networking/kubeovn-vpc)
* [Harvester v1.9 : VPC NAT Gateway](https://docs.harvesterhci.io/v1.9/networking/kubeovn-vpcnatgateway)
* [Three Kube-OVN gateways on a Harvester lab]({{< relref "2026-12-01-kube-ovn-gateways-harvester-lab.md" >}})
* [Following a packet through OVN]({{< relref "2026-10-29-following-a-packet-through-ovn.md" >}})
* [BGP with Kube-OVN on Harvester]({{< relref "2026-04-17-bgp-kube-ovn-harvester.md" >}})
