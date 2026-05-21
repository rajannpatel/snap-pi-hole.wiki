Install the Pi-hole snap on Ubuntu LTS.

<details>
<summary>&ensp;TABLE OF CONTENTS<br><sup>&emsp;&ensp;&thinsp;&thinsp;CLICK TO EXPAND</sup><br></summary>

- **[1. FREE UP PORT 53](#1-free-up-port-53)**
- **[2. INSTALL AND CONNECT](#2-install-and-connect)**
- **[3. START AND CONFIGURE](#3-start-and-configure)**

</details>

---

<a name="1-free-up-port-53"></a>
## 1. Free up port 53

The local DNS resolver service in Ubuntu, `systemd-resolved`, securely binds to port 53 by default. You must disable its stub listener to free port 53 before starting Pi-hole:

```bash
sudo mkdir -p /etc/systemd/resolved.conf.d
printf '[Resolve]\nDNS=127.0.0.1\nDNSStubListener=no\n' | sudo tee /etc/systemd/resolved.conf.d/pihole.conf
sudo systemctl restart systemd-resolved
```

<a name="2-install-and-connect"></a>
## 2. Install and connect

Install the snap package:

```bash
sudo snap install pihole-by-rajannpatel
```

> [!IMPORTANT]
> **Command Aliases:** Because the snap is currently published under the developer namespace `pihole-by-rajannpatel` rather than `pihole`, its commands are prefixed to prevent collisions. To use the standard `pihole` commands shown in this documentation, you must map the aliases manually after installation:
> ```bash
> sudo snap alias pihole-by-rajannpatel.pihole pihole
> sudo snap alias pihole-by-rajannpatel.check-system pihole.check-system
> sudo snap alias pihole-by-rajannpatel.health pihole.health
> sudo snap alias pihole-by-rajannpatel.status pihole.status
> sudo snap alias pihole-by-rajannpatel.debug pihole.debug
> sudo snap alias pihole-by-rajannpatel.snapdebug pihole.snapdebug
> ```

### Auto-connected interfaces
The following interfaces are automatically connected by `snapd` during installation. No manual action is required:
* **`network`**

   Allows Pi-hole to make outbound connections (e.g. forwarding queries to upstream DNS).
* **`network-bind`**

   Allows Pi-hole to bind to ports on physical interfaces to serve inbound traffic (DNS on port 53, Admin Console on port 80/443).

### Manual interface connections
The remaining plug connections are not auto-connected. Connect them manually depending on your needs:

#### Required for status & diagnostics
Connect the `network-observe` interface to allow diagnostic tools (like `pihole.status` and `pihole.check-system`) to inspect local sockets and query routing parameters:
```bash
sudo snap connect pihole-by-rajannpatel:network-observe
```

#### Optional telemetry (Web Console status)
Connect these interfaces to allow the web administrator console to read and display host CPU load, RAM usage, and disk capacity metrics:
```bash
sudo snap connect pihole-by-rajannpatel:system-observe
sudo snap connect pihole-by-rajannpatel:hardware-observe
sudo snap connect pihole-by-rajannpatel:mount-observe
```

#### Optional system optimizations
* **`time-control`**

   Allows the embedded NTP client to sync the host clock (critical for verifying DNSSEC signature validity).
* **`process-control`**

   Allows FTL to elevate its query-resolving threads to real-time priority under high load.
```bash
sudo snap connect pihole-by-rajannpatel:time-control
sudo snap connect pihole-by-rajannpatel:process-control
```

#### Optional DHCP server features
Connect these interfaces if you plan to use Pi-hole as your local DHCP server to allocate IP leases:
```bash
sudo snap connect pihole-by-rajannpatel:network-control
sudo snap connect pihole-by-rajannpatel:firewall-control
```

<a name="3-start-and-configure"></a>
## 3. Start and Configure

Enable the daemon and set the web administration password:

```bash
sudo snap start --enable pihole-by-rajannpatel.pihole-ftl
sudo pihole setpassword
```

Finally, access the web dashboard at `http://<your-host-ip>/admin`.
