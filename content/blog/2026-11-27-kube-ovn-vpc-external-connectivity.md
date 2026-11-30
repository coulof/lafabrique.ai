---
date: 2026-11-27
title: "Getting a Kube-OVN VPC out to the LAN"
slug: "getting-a-kube-ovn-vpc-out-to-the-lan"
description: "Three ways to connect a Kube-OVN custom VPC to the external network, how to choose between them, and what each one looks like on a lab cluster."
categories:
  - "Kubernetes"
  - "Networking"
  - "Harvester"
authors:
  - "coulof"
callouts:
  - {value: "3", label: "ways to connect a custom VPC to the external network"}
  - {value: "10", label: "gateway replicas at most for the Egress Gateway"}
  - {value: "3 s", label: "until BFD declares a peer down, with the defaults"}
draft: true
---

A Kube-OVN custom VPC can reach the external network in three ways :

* **VPC NAT Gateway** : a pod translates the traffic with iptables. Pick it for FIP, DNAT, per-EIP QoS or Service takeover.
* **OVN Gateway** : the OVN logical router does the NAT, with no gateway pod. Pick it when you want NAT inside OVN and can provide a VLAN subnet.
* **VPC Egress Gateway** : several pods share outbound SNAT through ECMP. Pick it for outbound-only traffic with a stable source IP.

<!--more-->

## Three modes, one router

TODO: Fig 1 (Excalidraw) : Pod -> OVN logical router -> (a) NAT Gateway pod, (b) router port on external subnet, (c) Egress Gateway pods.

* **NAT Gateway.** Traffic leaves OVN, goes through a multi-NIC pod, and iptables translates it there.
* **OVN Gateway.** The logical router does the NAT. No gateway pod sits in the data path.
* **Egress Gateway.** Several gateway pods share the load through ECMP. They do SNAT only.

> **Macvlan** gives a pod its own MAC address on a physical NIC, so the pod appears as a separate device on the LAN. It needs a network that accepts several MACs per port, so it does not work on public clouds.

> **BFD** (Bidirectional Forwarding Detection, RFC 5880) is a hello protocol between two peers. The peer is declared down after `multiplier × minRX` ms without a hello, 3 s with the defaults (1000 ms, 3). The router then drops that next hop.

## How the OVN Gateway attaches

1. A `ProviderNetwork` names the host NIC, a `Vlan` sets the VLAN ID, and a `Subnet` on that VLAN holds the external CIDR.
2. `enableExternal` or `extraExternalSubnets` on the VPC makes the controller create a router port named `<vpc>-<external-subnet>`.
3. You choose the gateway nodes by labelling them `ovn.kubernetes.io/external-gw=true`. The controller puts the labelled nodes in the router port's gateway chassis list.
4. NAT happens on the router. The active chassis sends traffic out of its physical NIC, and BFD handles chassis failover.

> [!NOTE] Why is the label not automatic ?
> The controller only sets the label itself on the legacy path : the `ovn-external-gw-config` ConfigMap for the default VPC, where you list nodes in `external-gw-nodes`. On the CRD path (custom VPC with `enableExternal` or `extraExternalSubnets`), I found no code that labels nodes, so it stays your choice. That makes sense : only nodes wired to the external VLAN can be gateways. With no ready labelled node, the router port has no chassis and the reconcile fails. TODO: confirm with the Kube-OVN maintainers.

## Feature comparison

| | NAT Gateway | OVN Gateway | Egress Gateway |
| --- | --- | --- | --- |
| CRDs | `IptablesEIP`, `IptablesFIPRule`, `IptablesSnatRule`, `IptablesDnatRule` | `OvnEip`, `OvnFip`, `OvnSnatRule`, `OvnDnatRule` | `VpcEgressGateway` |
| SNAT | Yes | Yes (subnet CIDR or single IP) | Yes |
| EIP, FIP, DNAT | Yes | Yes | No |
| Gateway pod in data path | Yes | No | Yes |
| High availability | Replicas with BFD | BFD through the VPC `enableBfd` | ECMP active-active with BFD |
| Throughput scaling | No | Not documented | Yes, up to 10 replicas |
| Per-EIP QoS | Yes (`qosPolicy`) | No QoS field in the CRDs | Not documented |
| Service takeover | Yes | Not documented | Not documented |
| Load-balanced DNAT (`type: share`) | Yes | No | No |
| BGP / EVPN | BGP speaker | Not documented | BGP and EVPN |
| Needs Macvlan | Yes | No, provider network and VLAN subnet | Yes |

"Not documented" means the docs and CRD specs are silent. It does not mean unsupported.

## Choosing

{{< diagram "kube-ovn-vpc-gateway-tree" "Which Kube-OVN gateway fits a VPC" >}}

* **FIP or DNAT, per-EIP QoS, or Service takeover :** NAT Gateway. It has the most features.
* **FIP or DNAT without a gateway pod :** OVN Gateway. You need to be comfortable with OVN, and the external subnet must be a provider-network VLAN subnet.
* **Outbound only, stable source IP, several gateway instances :** Egress Gateway.
* **Public cloud :** neither NAT Gateway nor Egress Gateway, because Macvlan needs user-defined MACs. Whether the OVN Gateway works there is unverified.

## Lab

One Harvester 1.9 cluster, one shared transit network, three tenant VPCs, one pattern each. Each VPC has one VM and its own `/28`. The upstream firewall only knows the transit subnet, so it needs no route to the tenant subnets. TODO: Kube-OVN version, node count, NIC.

### Step 1 : Transit network

A `ProviderNetwork` on the host NIC, an untagged `Vlan`, and a `Subnet` named `external` for the transit CIDR. All three tenants share it. TODO: manifest from `01-transit-network.yaml`, and the node labelling step (see the note above).

### Step 2 : Tenant A, OVN Gateway

`Vpc` with `enableExternal` and `extraExternalSubnets`, an `OvnEip` of type `lrp` for the router port, an `OvnEip` of type `nat`, an `OvnSnatRule` for the subnet and an `OvnDnatRule` for SSH. TODO: manifest and test output.

### Step 3 : Tenant B, VPC NAT Gateway

`VpcNatGateway` with a `lanIp` on the tenant subnet, `IptablesEIP`, `IptablesSnatRule`, `IptablesDnatRule`, and a `policySrc` route on the VPC. TODO: manifest and test output.

### Step 4 : Tenant C, VPC Egress Gateway

`VpcEgressGateway` with `internalSubnet`, `externalSubnet` and a `snat: true` policy. Kube-OVN creates the logical router policy itself. TODO: manifest, source IP seen from outside, then `replicas: 2` with BFD and a failover test.

{{< details title="Verification commands" >}}

TODO: `kubectl get veg`, `kubectl ko nbctl lr-policy-list vpc-tenant-c`, `iptables -t nat -S` in the gateway pods.

{{< /details >}}

## Limits

> [!WARNING] Know these before you pick
> * Egress Gateway does not record source address translation relationships.
> * NAT Gateway Service takeover supports `ExternalTrafficPolicy: Cluster` only.
> * OVN Gateway does not maintain routes for additional external networks. Configure them in the VPC spec.
> * Whether the modes can be mixed in one VPC is unverified.

## Conclusion

TODO: 2 to 3 sentences, ending on a limit or next step (for example BGP with the Egress Gateway).

## Further reading

* [Kube-OVN VPC Egress Gateway](https://kubeovn.github.io/docs/v1.17.x/en/vpc/vpc-egress-gateway/)
* Kube-OVN VPC NAT Gateway and OVN EIP, FIP and SNAT pages. TODO: add verified URLs.
* [Harvester v1.9 : Kube-OVN VPC](https://docs.harvesterhci.io/v1.9/networking/kubeovn-vpc)
* [Harvester v1.9 : VPC NAT Gateway](https://docs.harvesterhci.io/v1.9/networking/kubeovn-vpcnatgateway)
* [Following a packet through OVN]({{< relref "2026-10-29-following-a-packet-through-ovn.md" >}})
* [BGP with Kube-OVN on Harvester]({{< relref "2026-04-17-bgp-kube-ovn-harvester.md" >}})
