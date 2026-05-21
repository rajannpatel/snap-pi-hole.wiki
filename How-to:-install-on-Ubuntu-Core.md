Ubuntu Core is a transaction-based, minimal operating system designed for IoT and edge devices. It runs snaps exclusively, making it an excellent platform for deploying the strictly confined Pi-hole snap.

<details>
<summary>&ensp;TABLE OF CONTENTS<br><sup>&emsp;&ensp;&thinsp;&thinsp;CLICK TO EXPAND</sup><br></summary>

- **[1. FREE UP PORT 53](#1-free-up-port-53)**
- **[2. INSTALL AND CONNECT](#2-install-and-connect)**
- **[3. START AND CONFIGURE](#3-start-and-configure)**
- **[4. AUTOMATED DEPLOYMENT VIA CLOUD-INIT](#4-automated-deployment-via-cloud-init)**

</details>

---

<a name="1-free-up-port-53"></a>
## 1. Free up port 53

Like standard Ubuntu installations, Ubuntu Core runs the local DNS stub resolver `systemd-resolved` by default, which binds to port 53. You must disable this listener to allow the Pi-hole snap to bind to port 53.

Because Ubuntu Core features a read-only root filesystem, you cannot modify standard system configuration files directly. However, the `/etc` directory is writable and persistent. You can disable the stub resolver by writing a configuration drop-in file:

```bash
sudo mkdir -p /etc/systemd/resolved.conf.d
printf '[Resolve]\nDNS=127.0.0.1\nDNSStubListener=no\n' | sudo tee /etc/systemd/resolved.conf.d/pihole.conf
sudo systemctl restart systemd-resolved
```

---

<a name="2-install-and-connect"></a>
## 2. Install and connect

Install the snap package from the channel of your choice:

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
Connect these interfaces if you plan to use Pi-hole as your local DHCP server to allocate IP leases:
```bash
sudo snap connect pihole-by-rajannpatel:network-control
sudo snap connect pihole-by-rajannpatel:firewall-control
```

---

<a name="3-start-and-configure"></a>
## 3. Start and Configure

Enable the daemon and set the web administration password:

```bash
sudo snap start --enable pihole-by-rajannpatel.pihole-ftl
sudo pihole setpassword
```

Finally, access the web dashboard at `http://<your-host-ip>/admin`.

---

<a name="4-automated-deployment-via-cloud-init"></a>
## 4. Automated deployment via cloud-init

For automated deployments (such as provisioning an Ubuntu Core instance on KVM, Multipass, or bare-metal edge devices), you can automate all of the above steps using `cloud-init`. 

> [!NOTE]
> **Multipass Provisioning:** When provisioning Ubuntu Core via Multipass, the instance restarts once during the initial setup and takes a while to become completely ready. It may temporarily appear as though Multipass has lost connectivity to the VM.

Below is a validated `cloud-init-immutable.yaml` structure tailored for Ubuntu Core. Note that since Ubuntu Core is a minimal snap-only system, package managers (`apt`) do not exist, so directives like `package_update` or `package_upgrade` are omitted.

```yaml
#cloud-config
write_files:
  - path: /etc/systemd/resolved.conf.d/pihole.conf
    content: |
      [Resolve]
      DNS=127.0.0.1
      DNSStubListener=no

snap:
  commands:
    # 1. Install the Pi-hole snap
    - [install, pihole-by-rajannpatel]
    
    # 2. Configure convenience aliases
    - [alias, pihole-by-rajannpatel.pihole, pihole]
    - [alias, pihole-by-rajannpatel.check-system, pihole.check-system]
    - [alias, pihole-by-rajannpatel.health, pihole.health]
    - [alias, pihole-by-rajannpatel.status, pihole.status]
    - [alias, pihole-by-rajannpatel.debug, pihole.debug]
    - [alias, pihole-by-rajannpatel.snapdebug, pihole.snapdebug]
    
    # 3. Connect required diagnostics plug
    - [connect, pihole-by-rajannpatel:network-observe]
    
    # 4. Connect optional telemetry plugs
    - [connect, pihole-by-rajannpatel:system-observe]
    - [connect, pihole-by-rajannpatel:hardware-observe]
    - [connect, pihole-by-rajannpatel:mount-observe]
    
    # 5. Connect optional optimization plugs
    - [connect, pihole-by-rajannpatel:time-control]
    - [connect, pihole-by-rajannpatel:process-control]

runcmd:
  # Restart resolver to free port 53 and enable the daemon service
  - systemctl restart systemd-resolved
  - snap start --enable pihole-by-rajannpatel.pihole-ftl
```
