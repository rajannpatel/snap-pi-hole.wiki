This reference lists network ports, firewall considerations, and platform-specific packet-filtering notes for the Pi-hole snap.

<details>
<summary>&ensp;TABLE OF CONTENTS<br><sup>&emsp;&ensp;&thinsp;&thinsp;CLICK TO EXPAND</sup><br></summary>

- **[Port requirements](#port-requirements)**<br><sub>DNS, web, HTTPS, and DHCP ports</sub><br>
- **[Firewall rule examples](#firewall-rule-examples)**<br><sub>UFW commands for Ubuntu LTS</sub><br>
- **[Ubuntu Core packet filtering](#ubuntu-core-packet-filtering)**<br><sub>Snap confinement and netfilter tools</sub><br>
- **[Related guides](#related-guides)**<br><sub>Operational procedures for ports and TLS</sub><br>

</details>

---

<a name="port-requirements"></a>

## Port requirements

| Port | Protocol | Required for | Notes |
| --- | --- | --- | --- |
| `53` | TCP and UDP | DNS queries | Required for normal Pi-hole DNS service. |
| `80` | TCP | Web interface | Default HTTP binding for the admin interface. Also used by Caddy for HTTP validation when Pi-hole is moved to another local port. |
| `443` | TCP | HTTPS reverse proxy | Used by Caddy or another reverse proxy. Not required by the default Pi-hole HTTP binding. |
| `67` | UDP | DHCPv4 server mode | Required only when Pi-hole assigns IPv4 leases. |
| `546` | UDP | DHCPv6 server mode | Required only when Pi-hole assigns IPv6 leases. |

Host services that already bind to port `53` or port `80` can prevent Pi-hole or a reverse proxy from starting. This applies to direct host deployments and to LXD proxy devices that bind ports on the LXD host.

---

<a name="firewall-rule-examples"></a>

## Firewall rule examples

The following UFW rules apply to Ubuntu LTS systems that use `ufw`.

| Service | Commands |
| --- | --- |
| DNS | `sudo ufw allow 53/tcp`<br>`sudo ufw allow 53/udp` |
| Web interface | `sudo ufw allow 80/tcp` |
| HTTPS reverse proxy | `sudo ufw allow 443/tcp` |
| DHCPv4 | `sudo ufw allow 67/udp` |
| DHCPv6 | `sudo ufw allow 546/udp` |
| Status | `sudo ufw status` |

---

<a name="ubuntu-core-packet-filtering"></a>

## Ubuntu Core packet filtering

Ubuntu Core does not include UFW by default. Application isolation is primarily provided by snap confinement and declared snap interfaces.

| Mechanism | Role |
| --- | --- |
| Snap confinement | Restricts application access to host resources unless an interface grants access. |
| `network-bind` | Allows the snap to bind to network ports. |
| Network router or upstream firewall | Common location for LAN or perimeter access control. |
| `nftables` or `iptables` | Kernel packet-filtering engines available when deployed or exposed by the system. |
| Firewall utility snaps | Optional tools for managing packet-filtering rules on Ubuntu Core. |

---

<a name="related-guides"></a>

## Related guides

- [Install on Linux](./How-to:-install-on-Linux)
- [Install on Ubuntu Core](./How-to:-install-on-Ubuntu-Core)
- [Configure DHCP](./How-to:-configure-DHCP)
- [SSL for web interface using Caddy](./How-to:-SSL-for-web-interface-using-Caddy)
