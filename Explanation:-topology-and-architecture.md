This page provides an explanation of how the [Pi-hole snap](https://snapcraft.io/pihole-by-rajannpatel) integrates with the host operating system and network.

<details>
<summary>&ensp;TABLE OF CONTENTS<br><sup>&emsp;&ensp;&thinsp;&thinsp;CLICK TO EXPAND</sup><br></summary>

- **[Host OS integration](#host-os-integration)**<br><sub>Confinement paths and runtime state</sub><br>
- **[Network traffic flow](#network-traffic-flow)**<br><sub>Dns resolution and port 53 interceptions</sub><br>

</details>

---

<a name="host-os-integration"></a>
## Host OS integration

The following section describes the strict isolation boundary between the host OS and the [snap](https://snapcraft.io/store). The `layout` directive in `snapcraft.yaml` transparently maps Pi-hole's hardcoded paths to the snap's writable directories.

### Sandbox boundaries and filesystem hierarchy

- **Host OS Boundary**

   Houses the kernel-level sandboxing control mechanisms.
  - **`snapd` Daemon** - Initializes and manages the snap container lifecycle.
  - **AppArmor Module** - Enforces runtime system boundaries and access limits.
  - **Host Network Stack** - Bridges external host interfaces with the sandbox.

- **Snap Sandbox (Pi-hole Context)**

   Confines the application daemon runtime.
  - **Runtime Daemon** - The `pihole-FTL` process.
  - **Read-Only Squashfs Mount** - Stores immutable application files.
    - `/bin/pihole-FTL` - The core daemon binary.
    - `/opt/pihole/` - Operational scripts.
    - `/var/www/html/` - The web administration user interface.
  - **Writable Mounts** - Stores persistent runtime configuration and diagnostics.
    - `/etc/pihole/` (mapped to `/var/snap/pihole-by-rajannpatel/current/etc/pihole/` on the host).
    - `/var/log/pihole/` (mapped to `/var/snap/pihole-by-rajannpatel/common/var/log/pihole/` on the host).

### Host OS integration mapping

| Host Component / Directory | Sandbox Path / Target | Permissions | Integration & Security Role |
| :--- | :--- | :---: | :--- |
| **`snapd` Daemon** | Sandbox Controller | N/A | Spawns, initializes, and confines the sandboxed environment and services. |
| **AppArmor Module** | Kernel Sandbox Enforcement | N/A | Restricts file access, system calls, and capabilities of the snap processes. |
| **Host Network Stack** | Network Socket | Read/Write | Exposed inside the sandbox via the `network-bind` plug to listen on port 53. |
| **Squashfs Image Mount** | `/` (Sandbox Root) | Read-Only | Houses immutable runtime files (`bin/pihole-FTL`, scripts, and admin UI files). |
| `/var/snap/pihole-by-rajannpatel/current/etc/pihole/` | `/etc/pihole/` | Read/Write | Persistent directory for configuration files (e.g., `setupVars.conf`, `gravity.db`). |
| `/var/snap/pihole-by-rajannpatel/common/var/log/pihole/` | `/var/log/pihole/` | Read/Write | Persistent directory for log output (e.g., `pihole-FTL.log`, `pihole.log`). |

<a name="network-traffic-flow"></a>
## Network traffic flow

When a client queries the network, the traffic bypasses Docker abstractions and hits the snap directly on the host interface via the `network-bind` plug.

### Step-by-step DNS query and resolution flow

1. **Client DNS Query**

   A client device on the local network sends a DNS query (typically UDP Port 53) to the host physical interface (e.g., `eth0`).

2. **Host Routing**

   The host operating system's network stack receives the packet and routes it to the designated socket.

3. **AppArmor Filtering**

   The AppArmor security module intercepts the packet routing. Because the snap has the `network-bind` plug connected, AppArmor permits the packet to pass into the sandbox.

4. **Adlist Filter Check**

   The `pihole-FTL` daemon intercepts the request and queries its local gravity database (`gravity.db`).

5. **Resolution Decision**

   - **Case A - Domain Blocked (Adlist Match)**
     The daemon immediately responds to the client with `0.0.0.0` (or `::` for IPv6). The request is blocked locally, and no external query is made.
   - **Case B - Domain Allowed (No Match)**
     1. **Forward Query** - The daemon forwards the query to the configured upstream DNS resolver (e.g., Quad9) over a secure protocol (e.g., DNS-over-TLS on Port 853).
     2. **Upstream Response** - The upstream resolver returns the resolved IP address to `pihole-FTL`.
     3. **Client Response** - `pihole-FTL` forwards the resolved IP address back to the local network client.

### DNS resolution steps summary

| Step | Source / Component | Destination / Target | Protocol / Port | Outcome & Action |
| :---: | :--- | :--- | :---: | :--- |
| **1** | Local Network Client | Host Physical Interface | UDP 53 | Host interface receives DNS query. |
| **2** | Host Physical Interface | AppArmor Security Filter | Internal | Packet is routed to the listening socket. |
| **3** | AppArmor Security Filter | `pihole-FTL` (Sandbox) | Internal | AppArmor allows ingress via active `network-bind` plug. |
| **4** | `pihole-FTL` (Sandbox) | `gravity.db` Database | Local SQL | FTL daemon checks the queried domain. |
| **5a** | `pihole-FTL` (Sandbox) | Local Network Client | UDP 53 | **Case A (Blocked)** - Instantly returns `0.0.0.0` to block the query. |
| **5b** | `pihole-FTL` (Sandbox) | Upstream DNS Resolver | TLS 853 / UDP 53 | **Case B (Allowed)** - Forwards query to upstream DNS resolver. |
| **6b** | Upstream DNS Resolver | `pihole-FTL` (Sandbox) | TLS 853 / UDP 53 | Upstream resolver returns the resolved IP address. |
| **7b** | `pihole-FTL` (Sandbox) | Local Network Client | UDP 53 | FTL daemon returns the resolved IP address to client. |
