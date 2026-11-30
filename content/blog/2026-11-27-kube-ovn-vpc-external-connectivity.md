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
> The controller only sets the label itself on the legacy path : the `ovn-external-gw-config` ConfigMap for the default VPC, where you list nodes in `external-gw-nodes`. On the CRD path (custom VPC with `enableExternal` or `extraExternalSubnets`), I found no code that labels nodes, so it stays your choice. That makes sense : only nodes wired to the external VLAN can be gateways. With no ready labeled node, the router port has no chassis and the reconcile fails. TODO: confirm with the Kube-OVN maintainers.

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
* **FIP or DNAT without a gateway pod :** OVN Gateway. You need to be comfortable with OVN, and the external subnet must be a provider-network VLAN subnet.
* **Outbound only, stable source IP, several gateway instances :** Egress Gateway.
* **Public cloud :** neither NAT Gateway nor Egress Gateway, because macvlan needs user-defined MACs. Whether the OVN Gateway works there is unverified.

## Lab

One Harvester 1.9 cluster, one shared transit network, three tenant VPCs, one pattern each. Each VPC has one VM and its own `/28`. The upstream firewall only knows the transit subnet, so it needs no route to the tenant subnets. It runs Kube-OVN v1.16.2 from the Harvester `kubeovn-operator` addon, on 4 nodes (3 control-plane and etcd, 1 worker).

| | Mode | Subnet | External IP | VM |
| --- | --- | --- | --- | --- |
| Transit | shared | `10.144.124.0/27` | upstream firewall `.30` | n/a |
| Tenant A | OVN Gateway | `192.168.56.32/28` | NAT IP `.16`, router port `.17` | `.34` |
| Tenant B | VPC NAT Gateway | `192.168.56.48/28` | EIP `.20`, gateway pod `.18` | `.50` |
| Tenant C | VPC Egress Gateway | `192.168.56.64/28` | egress IP `.19` | `.66` |

### Step 1 : Transit network

A `ProviderNetwork` on the host NIC, an untagged `Vlan`, and a `Subnet` named `external` for the transit CIDR. All three tenants share it. TODO: the node labeling step (see the note above).

```yaml
# 1. Map physical NIC to a Kube-OVN ProviderNetwork
apiVersion: kubeovn.io/v1
kind: ProviderNetwork
metadata:
  name: pn-transit
spec:
  defaultInterface: enp2s0           # Ensure this matches the physical/virtio NIC on your Harvester nodes

---
# 2. Map ProviderNetwork to an untagged VLAN
apiVersion: kubeovn.io/v1
kind: Vlan
metadata:
  name: vlan0-transit
spec:
  id: 0                              # 0 for untagged, or specify a VLAN ID
  provider: pn-transit

---
# 3. Define the underlay transit Subnet
apiVersion: kubeovn.io/v1
kind: Subnet
metadata:
  name: external
spec:
  protocol: IPv4
  provider: external.default.ovn
  vlan: vlan0-transit
  cidrBlock: 10.144.124.0/27         # Replace with your transit subnet CIDR
  gateway: 10.144.124.30             # Upstream firewall IP
  excludeIps:
  - 10.144.124.1..10.144.124.9       # Exclude reserved IPs from Kube-OVN allocation
  - 10.144.124.23..10.144.124.30     # .20-.22 released for tenant EIPs; .30 = upstream firewall

---
# 4. Harvester NetworkAttachmentDefinition for the Transit Network
apiVersion: k8s.cni.cncf.io/v1
kind: NetworkAttachmentDefinition
metadata:
  name: external
  namespace: default
  labels:
    network.harvesterhci.io/type: OverlayNetwork
spec:
  config: '{"cniVersion":"0.3.1","name":"external","type":"kube-ovn","server_socket":"/run/openvswitch/kube-ovn-daemon.sock","provider":"external.default.ovn"}'
```

### Step 2 : Tenant A, OVN Gateway

`Vpc` with `enableExternal` and `extraExternalSubnets`, an `OvnEip` of type `lrp` for the router port, an `OvnEip` of type `nat`, an `OvnSnatRule` for the subnet, and an `OvnDnatRule` for SSH. TODO: test output.

{{< diagram "kube-ovn-vpc-ns-nat" "Tenant A, OVN Gateway: the logical router vpc-tenant-a does SNAT and DNAT between the subnet and the transit network" >}}

```yaml
# 1. Namespace
apiVersion: v1
kind: Namespace
metadata:
  name: tenant-a
  labels:
    kubernetes.io/metadata.name: tenant-a

---
# 2. Harvester VM Network (NAD)
apiVersion: k8s.cni.cncf.io/v1
kind: NetworkAttachmentDefinition
metadata:
  name: tenant-a
  namespace: tenant-a
  labels:
    network.harvesterhci.io/type: OverlayNetwork
spec:
  config: '{"cniVersion":"0.3.1","name":"tenant-a","type":"kube-ovn","server_socket":"/run/openvswitch/kube-ovn-daemon.sock","provider":"tenant-a.tenant-a.ovn"}'

---
# 3. Explicit Static LRP EIP for the VPC Logical Router Port
apiVersion: kubeovn.io/v1
kind: OvnEip
metadata:
  name: vpc-tenant-a-external
spec:
  externalSubnet: external           # Must match the transit Subnet name
  type: lrp
  v4Ip: 10.144.124.17                # The IP the VPC router uses on the transit network

---
# 4. Custom VPC (Bound to the external subnet with a static default route to the upstream firewall)
apiVersion: kubeovn.io/v1
kind: Vpc
metadata:
  name: vpc-tenant-a
spec:
  namespaces:
  - tenant-a
  enableExternal: true
  extraExternalSubnets:
  - external
  staticRoutes:
  - cidr: 0.0.0.0/0
    nextHopIP: 10.144.124.30         # Your upstream firewall/gateway IP

---
# 5. Overlay Subnet (Tenant internal network)
apiVersion: kubeovn.io/v1
kind: Subnet
metadata:
  name: subnet-tenant-a
spec:
  vpc: vpc-tenant-a
  namespaces:
  - tenant-a
  protocol: IPv4
  provider: tenant-a.tenant-a.ovn
  cidrBlock: 192.168.56.32/28
  gateway: 192.168.56.33
  excludeIps:
  - 192.168.56.33
  natOutgoing: false                 # Not effective in custom VPCs; kept explicit. Outbound SNAT is handled by OvnSnatRule below
  enableDHCP: true
  dhcpV4Options: "lease_time=3600,router=192.168.56.33,dns_server=10.144.124.30"

---
# 6. Dedicated NAT EIP on External Transit Network
apiVersion: kubeovn.io/v1
kind: OvnEip
metadata:
  name: vpc-tenant-a-nat-eip
spec:
  externalSubnet: external
  type: nat
  v4Ip: 10.144.124.16                # The external Floating IP used for NAT

---
# 7. Subnet-wide Outbound SNAT Rule (Translates internal subnet -> External NAT IP)
apiVersion: kubeovn.io/v1
kind: OvnSnatRule
metadata:
  name: snat-tenant-a
spec:
  ovnEip: vpc-tenant-a-nat-eip
  vpcSubnet: subnet-tenant-a

---
# 8. Inbound DNAT Rule (Port Forwarding: External NAT IP:2222 -> Internal VM:22)
apiVersion: kubeovn.io/v1
kind: OvnDnatRule
metadata:
  name: dnat-tenant-a-ssh
spec:
  ovnEip: vpc-tenant-a-nat-eip
  vpc: vpc-tenant-a
  protocol: tcp
  externalPort: "2222"
  internalPort: "22"
  v4Ip: 192.168.56.34                # The IP of the internal VM
```

### Step 3 : Tenant B, VPC NAT Gateway

`VpcNatGateway` with a `lanIp` on the tenant subnet, `IptablesEIP`, `IptablesSnatRule`, `IptablesDnatRule`, and a `policySrc` route on the VPC. TODO: test output.

{{< diagram "kube-ovn-vpc-ns-natgw" "Tenant B, VPC NAT Gateway: a gateway pod does iptables SNAT and DNAT, and a policySrc route on the logical router sends the VM traffic to it" >}}

```yaml
# 1. Namespace for Tenant B
apiVersion: v1
kind: Namespace
metadata:
  name: tenant-b
  labels:
    kubernetes.io/metadata.name: tenant-b

---
# 2. Harvester VM Network (NAD) for Tenant B
apiVersion: k8s.cni.cncf.io/v1
kind: NetworkAttachmentDefinition
metadata:
  name: tenant-b
  namespace: tenant-b
  labels:
    network.harvesterhci.io/type: OverlayNetwork
spec:
  config: '{"cniVersion":"0.3.1","name":"tenant-b","type":"kube-ovn","server_socket":"/run/openvswitch/kube-ovn-daemon.sock","provider":"tenant-b.tenant-b.ovn"}'

---
# 3. Custom VPC for Tenant B (Bound to external transit subnet with static routes)
apiVersion: kubeovn.io/v1
kind: Vpc
metadata:
  name: vpc-tenant-b
spec:
  namespaces:
  - tenant-b
  enableExternal: true
  extraExternalSubnets:
  - external                         # Transit Subnet name from Step 1
  staticRoutes:
  # Upstream default gateway via transit network
  - cidr: 0.0.0.0/0
    nextHopIP: 10.144.124.30         # External gateway IP (e.g., VyOS/Perimeter Firewall)
    policy: policyDst
  # Policy route: redirect tenant outbound traffic to the VPC NAT Gateway pod LAN IP
  # Must be a /32 per VM, not the subnet /28: Kube-OVN already installs <subnet CIDR> -> subnet gateway
  # as a policySrc route, and a /28 here fights with it (next hop flips between .49 and .62).
  - cidr: 192.168.56.50/32
    nextHopIP: 192.168.56.62         # LAN IP of gw-tenant-b
    policy: policySrc

---
# 4. Overlay Subnet (Tenant B Internal Network)
apiVersion: kubeovn.io/v1
kind: Subnet
metadata:
  name: subnet-tenant-b
spec:
  vpc: vpc-tenant-b
  namespaces:
  - tenant-b
  protocol: IPv4
  provider: tenant-b.tenant-b.ovn
  cidrBlock: 192.168.56.48/28
  gateway: 192.168.56.49
  excludeIps:
  - 192.168.56.49                     # Router gateway IP
  - 192.168.56.62                     # Reserved for VPC NAT Gateway LAN IP
  natOutgoing: false
  enableDHCP: true
  dhcpV4Options: "lease_time=3600,router=192.168.56.49,dns_server=10.144.124.30"

---
# 5. VPC NAT Gateway (Spawns StatefulSet vpc-nat-gw-gw-tenant-b in kube-system)
apiVersion: kubeovn.io/v1
kind: VpcNatGateway
metadata:
  name: gw-tenant-b
  annotations:
    k8s.v1.cni.cncf.io/networks: tenant-b/tenant-b
spec:
  vpc: vpc-tenant-b
  subnet: subnet-tenant-b
  lanIp: 192.168.56.62
  externalSubnets:
  - external

---
# 6. External Floating IP (IptablesEIP attached to VPC NAT Gateway)
apiVersion: kubeovn.io/v1
kind: IptablesEIP
metadata:
  name: eip-tenant-b
spec:
  natGwDp: gw-tenant-b
  externalSubnet: external
  v4ip: 10.144.124.20              # not .18: the NAT gateway pod itself takes .18 on the external subnet

---
# 7. Outbound SNAT Rule (Translates internal CIDR -> External EIP)
apiVersion: kubeovn.io/v1
kind: IptablesSnatRule
metadata:
  name: snat-tenant-b
spec:
  eip: eip-tenant-b
  internalCIDR: 192.168.56.48/28

---
# 8. Inbound DNAT Rule (Port Forwarding: External EIP:2222 -> Internal VM:22)
apiVersion: kubeovn.io/v1
kind: IptablesDnatRule
metadata:
  name: dnat-tenant-b-ssh
spec:
  eip: eip-tenant-b
  protocol: tcp
  externalPort: "2222"
  internalIp: 192.168.56.50
  internalPort: "22"
```

> [!WARNING] Two traps in this manifest
> * The NAT gateway pod takes `.18` on the external subnet, so the EIP must use another address (`.20` here).
> * The `policySrc` route must be a `/32` for the VM, not the subnet `/28`. Kube-OVN already installs a `policySrc` route from the subnet CIDR to the subnet gateway, and a `/28` here fights with it : the next hop flips between `.49` and `.62`.

### Step 4 : Tenant C, VPC Egress Gateway

`VpcEgressGateway` with `internalSubnet`, `externalSubnet` and a `snat: true` policy. Kube-OVN creates the logical router policy itself. TODO: source IP seen from outside, then `replicas: 2` with BFD and a failover test.

{{< diagram "kube-ovn-vpc-ns-egw" "Tenant C, VPC Egress Gateway: an automatic policy on the logical router reroutes outbound traffic to the gateway pods, which SNAT it. There is no inbound path" >}}

```yaml
# 1. Namespace for Tenant C
apiVersion: v1
kind: Namespace
metadata:
  name: tenant-c
  labels:
    kubernetes.io/metadata.name: tenant-c

---
# 2. Harvester VM Network (NAD) for Tenant C
apiVersion: k8s.cni.cncf.io/v1
kind: NetworkAttachmentDefinition
metadata:
  name: tenant-c
  namespace: tenant-c
  labels:
    network.harvesterhci.io/type: OverlayNetwork
spec:
  config: '{"cniVersion":"0.3.1","name":"tenant-c","type":"kube-ovn","server_socket":"/run/openvswitch/kube-ovn-daemon.sock","provider":"tenant-c.tenant-c.ovn"}'

---
# 3. Custom VPC for Tenant C
apiVersion: kubeovn.io/v1
kind: Vpc
metadata:
  name: vpc-tenant-c
spec:
  namespaces:
  - tenant-c
  enableExternal: true
  extraExternalSubnets:
  - external                         # Transit Subnet name from Step 1
  staticRoutes:
  - cidr: 0.0.0.0/0
    nextHopIP: 10.144.124.30         # Upstream gateway IP (VyOS / Perimeter Firewall)
    policy: policyDst
  # Optional: Enable BFD port on the VPC router for sub-second failover when scaling replicas > 1
  # bfdPort:
  #   enabled: true
  #   ip: 10.255.255.255

---
# 4. Overlay Subnet (Tenant C Internal Network)
apiVersion: kubeovn.io/v1
kind: Subnet
metadata:
  name: subnet-tenant-c
spec:
  vpc: vpc-tenant-c
  namespaces:
  - tenant-c
  protocol: IPv4
  provider: tenant-c.tenant-c.ovn
  cidrBlock: 192.168.56.64/28
  gateway: 192.168.56.65
  excludeIps:
  - 192.168.56.65
  natOutgoing: false
  enableDHCP: true
  dhcpV4Options: "lease_time=3600,router=192.168.56.65,dns_server=10.144.124.30"

---
# 5. Kube-OVN VPC Egress Gateway
# Creates a Deployment (default 1 replica, scaleable to N replicas for ECMP load balancing)
# Automatically manages OVN routing policies (lr-policy) to reroute egress to gateway pods.
apiVersion: kubeovn.io/v1
kind: VpcEgressGateway
metadata:
  name: gw-tenant-c
  namespace: tenant-c
spec:
  vpc: vpc-tenant-c
  replicas: 1                        # Increase to 2+ for horizontal throughput scaling & HA
  internalSubnet: subnet-tenant-c    # Internal Kube-OVN overlay subnet
  externalSubnet: external           # Underlay transit subnet for egress
  externalIPs:
  - 10.144.124.19                    # Static egress IP on transit subnet (optional, or auto-allocated)
  policies:
  - snat: true                       # Enable SNAT/MASQUERADE for outbound internet traffic
    subnets:
    - subnet-tenant-c
  # bfd:
  #   enabled: true                  # Enable BFD probe (3 s with defaults, tune minRX/multiplier for under 1 s); requires vpc.spec.bfdPort
```

{{< details title="Verification commands" >}}

TODO: `kubectl get veg`, `kubectl ko nbctl lr-policy-list vpc-tenant-c`, `iptables -t nat -S` in the gateway pods.

{{< /details >}}

## Limits

> [!WARNING] Know these before you pick
> * Egress Gateway does not record the source address translation mapping (which pod IP became which egress IP).
> * NAT Gateway Service takeover supports `ExternalTrafficPolicy: Cluster` only.
> * OVN Gateway does not maintain routes for additional external networks. Configure them in the VPC spec.
> * Whether the modes can be mixed in one VPC is unverified.

## Conclusion

TODO: 2 to 3 sentences, ending on a limit or next step (for example BGP with the Egress Gateway).

## Further reading

* [Kube-OVN VPC Egress Gateway](https://kubeovn.github.io/docs/stable/en/vpc/vpc-egress-gateway/)
* [Kube-OVN VPC and VPC NAT Gateway](https://kubeovn.github.io/docs/stable/en/vpc/vpc/)
* [Kube-OVN OVN EIP, FIP and SNAT](https://kubeovn.github.io/docs/stable/en/vpc/ovn-eip-fip-snat/)
* [Harvester v1.9 : Kube-OVN VPC](https://docs.harvesterhci.io/v1.9/networking/kubeovn-vpc)
* [Harvester v1.9 : VPC NAT Gateway](https://docs.harvesterhci.io/v1.9/networking/kubeovn-vpcnatgateway)
* [Following a packet through OVN]({{< relref "2026-10-29-following-a-packet-through-ovn.md" >}})
* [BGP with Kube-OVN on Harvester]({{< relref "2026-04-17-bgp-kube-ovn-harvester.md" >}})
