# Install on Ubuntu Core

Ubuntu Core is a transaction-based, minimal operating system designed for IoT and edge devices. It runs snaps exclusively, making it an excellent platform for deploying the strictly confined Pi-hole snap.

<details>
<summary>&ensp;TABLE OF CONTENTS<br><sup>&emsp;&ensp;&thinsp;&thinsp;CLICK TO EXPAND</sup><br></summary>

- **[Free up port 53](#free-up-port-53)**<br><sub>Resolve systemd-resolved conflicts</sub><br>
- **[Install and connect](#install-and-connect)**<br><sub>Deploy from snap store and grant interfaces</sub><br>
- **[Start and configure](#start-and-configure)**<br><sub>Initialize database and configure FTL</sub><br>
- **[Automated deployment](#automated-deployment)**<br><sub>Non-interactive installation flows</sub><br>

</details>

---

<a name="free-up-port-53"></a>
## Free up port 53

Like standard Ubuntu installations, Ubuntu Core runs the local DNS stub resolver `systemd-resolved` by default, which binds to port 53. The stub resolver listener must be disabled to allow the Pi-hole snap to bind to port 53.

Because Ubuntu Core features a read-only root filesystem, standard system configuration files cannot be modified directly. However, the `/etc` directory is writable and persistent. The stub resolver can be disabled by writing a configuration drop-in file:

```bash
sudo mkdir -p /etc/systemd/resolved.conf.d
printf '[Resolve]\nDNS=127.0.0.1\nDNSStubListener=no\n' | sudo tee /etc/systemd/resolved.conf.d/pihole.conf
sudo systemctl restart systemd-resolved
```

---

<a name="install-and-connect"></a>
## Install and connect

Install the snap package from the Snap Store:

```bash
sudo snap install pihole-by-rajannpatel
```

> [!IMPORTANT]
> **Command Aliases** Because the snap is currently published under the developer namespace `pihole-by-rajannpatel` rather than `pihole`, its commands are prefixed to prevent collisions. To use the standard `pihole` commands shown in this documentation, the aliases must be mapped manually after installation:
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
The remaining plug connections are not auto-connected. Connect them manually depending on the deployment requirements:

#### Required for status and diagnostics
Connect the `network-observe` interface to allow diagnostic tools (like `pihole status` and `pihole.check-system`) to inspect local sockets and query routing parameters:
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
Connect these interfaces to use Pi-hole as the local DHCP server to allocate IP leases:
```bash
sudo snap connect pihole-by-rajannpatel:network-control
sudo snap connect pihole-by-rajannpatel:firewall-control
```

---

<a name="start-and-configure"></a>
## Start and configure

Enable the daemon and set the web administration password:

```bash
sudo snap start --enable pihole-by-rajannpatel.pihole-ftl
sudo pihole setpassword
```

Finally, access the web dashboard at `http://<your-host-ip>/admin`.

---

<a name="automated-deployment"></a>
## Automated deployment

For automated deployments (such as provisioning an Ubuntu Core instance on KVM, Multipass, or bare-metal edge devices), all the above installation and configuration steps can be automated using cloud-init. For details, refer to the [[Install using cloud-init|How-to:-install-using-cloud-init]] guide.
