
This page details the network ports required for the [Pi-hole snap](https://snapcraft.io/pihole-by-rajannpatel) to function correctly, along with instructions for configuring your host firewall.

<details>
<summary>&ensp;TABLE OF CONTENTS<br><sup>&emsp;&ensp;&thinsp;&thinsp;CLICK TO EXPAND</sup><br></summary>

- **[Port requirements](#port-requirements)**<br><sub>List of required network ports</sub><br>
- **[Firewall configuration](#firewall-configuration)**<br><sub>Managing firewall rules on Ubuntu LTS and Ubuntu Core</sub><br>
- **[Ubuntu LTS (Server or Desktop)](#ubuntu-lts-server-or-desktop)**<br><sub>Using UFW (Uncomplicated Firewall)</sub><br>
- **[Ubuntu Core](#ubuntu-core)**<br><sub>Confinement-based security and packet filtering</sub><br>

</details>

---

<a name="port-requirements"></a>
## Port requirements

The Pi-hole [snap](https://snapcraft.io/store) requires specific ports to be open and available on your host system.

| Port | Protocol | Purpose |
|------|----------|---------|
| `53` | TCP/UDP  | **DNS Queries.** This is the primary service port. Without port 53, Pi-hole cannot resolve domain names for clients. |
| `80` | TCP      | **Web Dashboard.** Required to access the Pi-hole admin interface. |
| `67` | UDP      | **DHCP Server (IPv4).** Only required if you enable Pi-hole's built-in DHCP server. |
| `546`| UDP      | **DHCP Server (IPv6).** Only required if you enable Pi-hole's built-in DHCPv6 server. |

---

<a name="firewall-configuration"></a>
## Firewall configuration

How you manage firewall rules and network access depends on whether your host system runs **Ubuntu LTS** (traditional server/desktop variants) or **Ubuntu Core**.

<a name="ubuntu-lts-server-or-desktop"></a>
### Ubuntu LTS (Server or Desktop)

If you are using Uncomplicated Firewall (`ufw`) on an **Ubuntu LTS** host, you must explicitly allow incoming traffic to these ports so devices on your network can reach Pi-hole.

---
#### Allow DNS (port 53)
---

To allow devices to query Pi-hole for DNS resolution:
```bash
sudo ufw allow 53/tcp
sudo ufw allow 53/udp
```

---
#### Allow web dashboard (port 80)
---

To allow access to the web administration dashboard:
```bash
sudo ufw allow 80/tcp
```

---
#### Allow DHCP (ports 67 / 546)
---

If you intend to use Pi-hole as your network's DHCP server, allow the DHCP ports:
```bash
sudo ufw allow 67/udp
sudo ufw allow 546/udp
```

---
#### Apply and verify
---

Ensure the firewall is enabled and verify the status:
```bash
sudo ufw enable
sudo ufw status
```

<a name="ubuntu-core"></a>
### Ubuntu Core

A traditional firewall tool like `ufw` **does not exist or run on Ubuntu Core**.

If you try to run `sudo ufw status` inside an Ubuntu Core VM or host (such as your `pihole-vm`), you will receive a command not found error:
```bash
bash: ufw: command not found
```

---
#### How security is handled on Ubuntu Core
---

Instead of manual port management via a host-level firewall, Ubuntu Core secures services natively using snap confinement.

1. **Strict isolation (the sandbox)**

   By default, snaps run inside a read-only, strictly confined sandbox. They cannot interact with the network, bind to host ports, or access the system unless explicitly permitted using plugs and slots (interfaces).
2. **Declarative network bindings**

   When you install the `pihole-by-rajannpatel` snap, the package explicitly hooks into the `:network-bind` interface to bind to host network interfaces and listen on port 53 (DNS) and port 80 (HTTP).
3. **Automatic kernel blocks**

   If a snap does not declare network interfaces or request specific bindings, the Ubuntu Core kernel automatically blocks its network access entirely.

For your Pi-hole virtual machine or edge device running Ubuntu Core, you generally do not need to configure a guest-level firewall; snap confinement handles application isolation, and network access control is typically managed at your host machine or network router level.

---
#### Advanced: Network-Level Packet Filtering on Ubuntu Core
---

If your specific deployment requires netfilter-level packet filtering (such as restricting DNS access to specific IP ranges), you cannot use `ufw`. Instead, you have two alternatives:

* **The native engine**

   Ubuntu Core utilizes the Linux kernel's underlying `nftables` or `iptables` engines. You can configure rules directly using these utilities, though it requires advanced knowledge of Netfilter.
* **The firewall snap**

   You can install official utility snaps (such as the `iptables` snap) to manage netfilter rules transactionally inside the confined environment.

