This reference compares supported environments for running the Pi-hole snap. Use it when selecting between a direct Linux host, Ubuntu Core device, LXD container, Multipass VM, or automated cloud-init deployment.

<details>
<summary>&ensp;TABLE OF CONTENTS<br><sup>&emsp;&ensp;&thinsp;&thinsp;CLICK TO EXPAND</sup><br></summary>

- **[Environment matrix](#environment-matrix)**<br><sub>Compare runtime targets and operational fit</sub><br>
- **[Network binding considerations](#network-binding-considerations)**<br><sub>Plan DNS and web port ownership</sub><br>
- **[Persistence and migration characteristics](#persistence-and-migration-characteristics)**<br><sub>Compare state handling across environments</sub><br>
- **[Automation characteristics](#automation-characteristics)**<br><sub>Compare first boot provisioning options</sub><br>

</details>

---

<a name="environment-matrix"></a>

## Environment matrix

| Environment | Typical use | Network model | Main operational consideration |
| --- | --- | --- | --- |
| Direct Linux host | Dedicated DNS appliance, home server, or Raspberry Pi | Pi-hole binds directly to host ports `53` and `80` | Host services such as `systemd-resolved`, `dnsmasq`, or another web server can conflict with required ports. |
| Ubuntu Core | Strictly confined snap deployment with rollback capability | Pi-hole binds directly to device ports through snap interfaces | Device provisioning and recovery should account for snap refresh and rollback behavior. |
| LXD container | Shared Linux host that also runs other services | Container owns its internal ports; LXD proxy devices or bridged networking expose them externally | Host proxy devices still need available host ports if clients access Pi-hole through the LXD host IP address. |
| Multipass VM | Local testing, evaluation, or Ubuntu Core verification | VM receives a virtual network address from Multipass | Multipass IP addresses are not static by default. |
| Public cloud with cloud-init | Repeatable VM provisioning | Instance exposes DNS and web ports through cloud firewall rules | Security groups, routing, and public exposure must be configured deliberately. |

---

<a name="network-binding-considerations"></a>

## Network binding considerations

Pi-hole needs port `53` for DNS. The web interface uses port `80` unless it is moved behind a reverse proxy such as Caddy.

| Port | Protocol | Required for | Notes |
| --- | --- | --- | --- |
| `53` | TCP and UDP | DNS queries | Must be available on the address clients use as their DNS server. |
| `80` | TCP | Web interface and HTTP reverse-proxy validation | Can be moved behind Caddy by rebinding Pi-hole to localhost port `8080`. |
| `443` | TCP | HTTPS reverse proxy | Used by Caddy or another reverse proxy, not by the default Pi-hole web binding. |
| `67` | UDP | DHCPv4 server mode | Required only when Pi-hole provides DHCP leases. |
| `546` | UDP | DHCPv6 server mode | Required only when Pi-hole provides DHCPv6 leases. |

Direct host and Ubuntu Core installations require the host port to be free before the daemon starts. LXD deployments can avoid conflicts inside the container, but host-level proxy devices still require free host ports. Multipass deployments use the VM address unless host-level forwarding is added separately.

---

<a name="persistence-and-migration-characteristics"></a>

## Persistence and migration characteristics

| Environment | Snap data location | Backup mechanism | Migration notes |
| --- | --- | --- | --- |
| Direct Linux host | `/var/snap/pihole-by-rajannpatel/` on the host | `snap save`, automatic pre-refresh archives, filesystem backups | Move snap state or migrate from `/etc/pihole/` before first daemon start. |
| Ubuntu Core | Snap-managed writable partitions | `snap save` and image-level recovery workflows | Custom images can include the snap and default connections. |
| LXD container | Container filesystem under LXD storage | LXD snapshots plus snap snapshots inside the container | Container snapshots can capture the full guest state. |
| Multipass VM | VM disk managed by Multipass | VM snapshots where supported, plus snap snapshots inside the VM | Treat as disposable unless VM networking and storage are managed deliberately. |
| Public cloud instance | Cloud block storage plus snap data paths | Cloud snapshots, `snap save`, and automatic pre-refresh archives | Coordinate cloud snapshot timing with snap data consistency requirements. |

---

<a name="automation-characteristics"></a>

## Automation characteristics

| Environment | Supported automation path | Notes |
| --- | --- | --- |
| Direct Linux host | Shell provisioning, configuration management, or cloud-init where supported | Follow [Install on Linux](./How-to:-install-on-Linux) for the base command sequence. |
| Ubuntu Core | cloud-init or a custom Ubuntu Core image | Follow [Install on Ubuntu Core](./How-to:-install-on-Ubuntu-Core) for direct install and image-building steps. |
| LXD container | `lxc launch` with `user.user-data` | Follow [Install in a LXD container](./How-to:-install-in-a-LXD-container) for proxy device configuration. |
| Multipass VM | `multipass launch --cloud-init` | Follow [Install using Multipass](./How-to:-install-using-Multipass) for Ubuntu LTS and Ubuntu Core examples. |
| Public cloud instance | Cloud-init user data | Follow [Install using cloud-init](./How-to:-install-using-cloud-init) for a reusable user-data file. |
