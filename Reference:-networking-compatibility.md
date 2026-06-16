How the [Pi-hole snap](https://snapcraft.io/pihole-by-rajannpatel) operates as a robust enterprise network appliance, proactively detecting, validating, and remediating networking conflicts across diverse environments.

<details>
<summary>&ensp;TABLE OF CONTENTS<br><sup>&emsp;&ensp;&thinsp;&thinsp;CLICK TO EXPAND</sup><br></summary>

- **[Environmental resiliency](#environmental-resiliency)**<br><sub>Docker, kubernetes, VMs, and bare metal</sub><br>
- **[Aggressive conflict management](#aggressive-conflict-management)**<br><sub>How the [snap](https://snapcraft.io/store) detects and remediates issues</sub><br>

</details>

---

<a name="environmental-resiliency"></a>
## Environmental resiliency

Pi-hole's hardest deployment problems historically stem from network bindings across fragmented Linux ecosystems. The Pi-hole snap alleviates these pains by packaging the entire stack into a [strictly confined](https://snapcraft.io/docs/snap-confinement), immutable image that interacts cleanly with the host network stack via controlled `plugs`.

| Environment | How the Snap Alleviates Pain |
|-------------|------------------------------|
| **Bare Metal** | No messy `apt` dependencies conflicting with host libraries. The snap binds directly to the physical network interface without polluting the host OS filesystem. |
| **Docker** | Installing Pi-hole via Docker often leads to MACvLAN headaches, bridge routing issues, and `--net=host` security compromises. The snap runs natively on the host kernel with strict AppArmor confinement, eliminating Docker networking abstraction layers while remaining containerized. |
| **Kubernetes** | While K8s uses CoreDNS internally, running Pi-hole as a network-wide DNS sinkhole on a K8s node often causes catastrophic port 53 collisions. The snap’s `pihole snap-check` tooling proactively detects Kubelet/CoreDNS port hijacking before allowing FTL to start. |
| **VMs / Hypervisors** | Hypervisors ([LXD](https://canonical.com/lxd), KVM) spawn rogue `dnsmasq` instances on virtual bridges (e.g., `virbr0`). The snap allows you to restrict Pi-hole's listening behavior (`ftl.dns.listeningMode`) natively via `snap set`, gracefully sidestepping VM bridge collisions. |
| **Snaps** | The snap acts as a single, atomic network appliance. Rollbacks, upgrades, and configurations are transactional, reducing the chance that the network's primary DNS infrastructure is left in a corrupted state. |

---

<a name="aggressive-conflict-management"></a>
## Aggressive conflict management

Enterprise appliances do not fail silently. The Pi-hole snap employs aggressive diagnostic tooling (`sudo pihole snap-check`) and runtime hooks to detect, validate, and remediate network conflicts before they take your network offline.

> [!IMPORTANT]
> To probe active socket states (such as scanning `/proc/net/tcp` and `/proc/net/udp` to verify port bindings), these diagnostic tools require the [`network-observe`](https://snapcraft.io/docs/network-observe-interface) interface. Store installs normally connect this interface, but operators should verify with [`snap connections`](https://snapcraft.io/docs/interface-management) `pihole-by-rajannpatel`. If the interface is disconnected, [AppArmor](https://snapcraft.io/docs/explanation/security/security-policies) profile policies will block access to these directories, resulting in diagnostic check failures and security denials.


<a name="systemd-resolved--localhost-resolvers"></a>
### `systemd-resolved` & localhost resolvers
Modern Ubuntu LTS deployments bind a local `systemd-resolved` stub listener to `127.0.0.53:53`.
- **Detection**

   The snap's `launcher-ftl` wrapper runs a pre-flight TCP check specifically targeting `127.0.0.53:53` before FTL is ever allowed to boot.
- **Validation**

   If detected, the launch sequence is aborted immediately to prevent a silent daemon panic.
- **Remediation**

   The snap prints a clear, copy-pasteable bash snippet instructing the administrator exactly how to drop a `resolved.conf.d` override to disable the stub listener and free the port.

<a name="dnsmasq--networkmanager"></a>
### Dnsmasq & NetworkManager
If your host utilizes `NetworkManager` with the `dnsmasq` plugin enabled, or runs a rogue `dnsmasq` package, port 53 will be hijacked.
- **Detection**

   Running `sudo pihole snap-check` probes `0.0.0.0:53` via both TCP and UDP (`/proc/net/udp` hex parsing).
- **Validation**

   It differentiates between Pi-hole's own legitimate sockets and third-party hijacking.
- **Remediation**

   Warns the administrator that a third-party DNS daemon is occupying the global socket, prompting the use of `ss -tulpn` to isolate the offending PID.

<a name="dhcp-overlap"></a>
### DHCP overlap
Enabling Pi-hole's internal DHCP server while the host router or an `isc-dhcp-server` package is already broadcasting on the subnet will fracture your network IP leasing.
- **Detection**

   `pihole snap-check` actively scans `/proc/net/udp` for processes binding to ports `67` (DHCPv4) and `546` (DHCPv6).
- **Validation**

   It proactively flags these bindings as critical warnings *before* an administrator attempts to enable the Pi-hole DHCP service.
- **Remediation**

   Explicitly identifies the conflict path so the administrator can purge or disable the conflicting host daemon before enabling Pi-hole's DHCP service.

<a name="router-dns-loops"></a>
### Router DNS loops
A common configuration error involves pointing Pi-hole's upstream DNS back at the router, while the router distributes Pi-hole's IP as the primary DNS via DHCP, creating an infinite query loop.
- **Detection**

   FTL's upstream architecture inherently detects repeated query loops dynamically.
- **Validation**

   Upstream reachability is continuously monitored and can be audited via `sudo pihole snap-check`.
- **Remediation**

   FTL gracefully rate-limits looping clients and flags the exact anomalous behavior in the Web Admin dashboard, preventing network-wide denial-of-service events.
