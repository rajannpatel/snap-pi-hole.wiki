This page outlines the strict security architecture of the Pi-hole snap, detailing how AppArmor, seccomp filters, and interface plugs isolate the daemon from your host OS.

<details>
<summary>&ensp;TABLE OF CONTENTS<br><sup>&emsp;&ensp;&thinsp;&thinsp;CLICK TO EXPAND</sup><br></summary>

- **[STRICT CONFINEMENT](#strict-confinement)**
- **[APPARMOR AND SECCOMP](#apparmor-and-seccomp)**
- **[INTERFACE PLUGS](#interface-plugs)**
- **[READ-ONLY SQUASHFS](#read-only-squashfs)**

</details>

---

<a name="strict-confinement"></a>
## STRICT CONFINEMENT
Unlike traditional `apt` installations or Docker containers running with `--net=host` and `--privileged`, the Pi-hole snap runs under `strict` confinement. This means the daemon has **zero access** to the host filesystem, host processes, or host hardware unless explicitly granted via a plug.

<a name="apparmor-and-seccomp"></a>
## APPARMOR AND SECCOMP
When the snap is installed, `snapd` automatically generates a bespoke AppArmor profile and a seccomp system-call filter specifically for Pi-hole.
- **AppArmor**: Denies read/write access to everything outside of `/var/snap/pihole/`. If Pi-hole is compromised, the attacker cannot read `/etc/shadow` or pivot to the host OS.
- **Seccomp**: Drops potentially dangerous kernel system calls (like `ptrace` or raw socket creation beyond what is explicitly permitted by the `network` plug), neutralizing many exploit chains before they reach the kernel.

<a name="interface-plugs"></a>
## INTERFACE PLUGS
To function, the Pi-hole snap requests specific "plugs" to punch tiny, auditable holes through the AppArmor sandbox.

| Plug | Purpose | Auto-Connected? |
|------|---------|-----------------|
| `network` | Allows binding to loopback and establishing outbound connections (upstream DNS). | Yes |
| `network-bind` | Allows binding to physical host network interfaces to listen for inbound port 53/80 traffic. | Yes |
| `system-observe` | Allows the diagnostic tool to read `dmesg` to surface AppArmor denials. | No |
| `network-control` | Required only if enabling Pi-hole's DHCP server. Allows configuring network routes and IPs. | No |
| `firewall-control` | Required only if enabling Pi-hole's DHCP server. Allows configuring iptables/nftables for DHCP. | No |

<a name="read-only-squashfs"></a>
## READ-ONLY SQUASHFS
The Pi-hole binaries and core scripts are shipped as a compressed `.squashfs` image. This image is mounted **read-only** by the kernel. 
Even as the root user, it is physically impossible to modify the `pihole-FTL` binary or inject malware into the application code on disk. The only writable locations are the specific data directories mapped to `/var/snap/pihole/common/` (for logs) and `/var/snap/pihole/current/` (for databases and config).
