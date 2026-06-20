This reference lists common network environments, conflict sources, and diagnostic coverage for the Pi-hole snap.

<details>
<summary>&ensp;TABLE OF CONTENTS<br><sup>&emsp;&ensp;&thinsp;&thinsp;CLICK TO EXPAND</sup><br></summary>

- **[Environment compatibility](#environment-compatibility)**<br><sub>Network behavior by deployment environment</sub><br>
- **[Common conflict sources](#common-conflict-sources)**<br><sub>DNS, DHCP, and routing conflicts</sub><br>
- **[Diagnostic coverage](#diagnostic-coverage)**<br><sub>snap-check and snap-debug checks</sub><br>
- **[Required interfaces](#required-interfaces)**<br><sub>Network observation and binding permissions</sub><br>

</details>

---

<a name="environment-compatibility"></a>

## Environment compatibility

| Environment | Compatibility notes |
| --- | --- |
| Direct Linux host | Pi-hole binds directly to host network interfaces. Host services using port `53` or port `80` can conflict. |
| Ubuntu Core | Pi-hole binds through snap interfaces. Host firewall tooling differs from classic Ubuntu systems. |
| LXD container | Pi-hole can bind inside the container. LXD proxy devices or bridged networking determine host and LAN reachability. |
| Multipass VM | Pi-hole binds inside the VM. VM address stability depends on Multipass networking. |
| Public cloud VM | Cloud firewall rules and routing determine client reachability. |
| Docker or Kubernetes host | Local DNS infrastructure such as bridge DNS, CoreDNS, or node services can conflict with port `53` on the host. |

See [Deployment environment comparison](./Reference:-deployment-environment-comparison) for deployment target comparisons.

---

<a name="common-conflict-sources"></a>

## Common conflict sources

| Conflict source | Affected service | Typical symptom |
| --- | --- | --- |
| `systemd-resolved` stub listener | DNS on port `53` | FTL cannot bind to the DNS port. |
| `dnsmasq` or NetworkManager DNS mode | DNS on port `53` | DNS port already in use before Pi-hole starts. |
| `unbound`, `named`, or another resolver | DNS on port `53` | DNS port collision or unexpected upstream loop. |
| Existing DHCP server | DHCP on ports `67` or `546` | Clients receive leases from multiple servers or fail to receive leases. |
| Router DNS loop | Upstream DNS forwarding | Pi-hole and router forward queries back to each other. |
| LXD or libvirt bridge DNS | Host DNS binding | Bridge-local DNS service owns a port or address needed by Pi-hole. |

---

<a name="diagnostic-coverage"></a>

## Diagnostic coverage

| Diagnostic | Coverage |
| --- | --- |
| `pihole snap-check` | Port checks, interface checks, and confinement summaries. |
| `pihole snap-debug` | `snap-check` coverage plus sanitized configuration, recent logs, and debug context. |
| `snap connections pihole-by-rajannpatel` | Snap interface connection state. |
| `snap services pihole-by-rajannpatel` | Snap service state. |

---

<a name="required-interfaces"></a>

## Required interfaces

| Interface | Network role |
| --- | --- |
| `network` | Allows outbound network access. |
| `network-bind` | Allows Pi-hole to bind to DNS and web ports. |
| `network-observe` | Allows diagnostic tools to inspect network sockets and routes. |
| `network-control` | Required for DHCP server mode. |
| `firewall-control` | Required for DHCP server mode when firewall changes are needed. |

Disconnected observation interfaces can cause diagnostic commands to report incomplete socket or route information.
