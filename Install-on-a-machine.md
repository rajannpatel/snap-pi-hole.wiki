This quickstart guide outlines how to deploy the Pi-hole snap directly onto a standard Ubuntu host in three easy steps.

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
printf '[Resolve]\nDNSStubListener=no\n' | sudo tee /etc/systemd/resolved.conf.d/pihole.conf
sudo systemctl restart systemd-resolved
```

<a name="2-install-and-connect"></a>
## 2. Install and connect

Install the snap package and grant the required network interface permissions using `snap connect`:

```bash
sudo snap install pihole-by-rajannpatel
```

> [!IMPORTANT]
> **Pre-release Aliasing:** Because the snap is currently published under the developer namespace `pihole-by-rajannpatel` rather than `pihole`, its commands are prefixed to prevent collisions. To use the standard `pihole` commands shown in this documentation, you must map the aliases manually after installation:
> ```bash
> sudo snap alias pihole-by-rajannpatel.pihole pihole
> sudo snap alias pihole-by-rajannpatel.check-system pihole.check-system
> sudo snap alias pihole-by-rajannpatel.health pihole.health
> sudo snap alias pihole-by-rajannpatel.status pihole.status
> sudo snap alias pihole-by-rajannpatel.debug pihole.debug
> sudo snap alias pihole-by-rajannpatel.snapdebug pihole.snapdebug
> ```

```bash
# [REQUIRED] Allow Pi-hole to bind to port 53 (DNS) and 80/443 (Web Interface)
sudo snap connect pihole-by-rajannpatel:network-bind
# [REQUIRED] Allow Pi-hole to observe system network interfaces for configuration
sudo snap connect pihole-by-rajannpatel:network-observe

# [OPTIONAL] Allow Pi-hole to enforce accurate time synchronization for DNSSEC validation
sudo snap connect pihole-by-rajannpatel:time-control

# [OPTIONAL] Allow Pi-hole to elevate its DNS resolution threads to real-time priority
sudo snap connect pihole-by-rajannpatel:process-control

# [OPTIONAL] Allow the Web Dashboard to read and display host CPU, RAM, and disk telemetry
sudo snap connect pihole-by-rajannpatel:system-observe
sudo snap connect pihole-by-rajannpatel:hardware-observe
sudo snap connect pihole-by-rajannpatel:mount-observe

# [OPTIONAL] Elevate permissions for DHCP broadcasting if Pi-hole is your router
sudo snap connect pihole-by-rajannpatel:network-control
sudo snap connect pihole-by-rajannpatel:firewall-control
```

<a name="3-start-and-configure"></a>
## 3. Start and Configure

Enable the daemon and set the web administration password:

```bash
sudo snap start --enable pihole-by-rajannpatel.pihole-ftl
echo "YourSecurePasswordHere" | sudo pihole setpassword
```

Finally, access the web dashboard at `http://<your-host-ip>/admin`.
