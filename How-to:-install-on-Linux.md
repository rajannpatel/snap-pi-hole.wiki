This guide explains how to install and configure the [Pi-hole snap](https://snapcraft.io/pihole-by-rajannpatel) on any Linux distribution.

<details>
<summary>&ensp;TABLE OF CONTENTS<br><sup>&emsp;&ensp;&thinsp;&thinsp;CLICK TO EXPAND</sup><br></summary>

- **[Deployment options](#deployment-options)**<br><sub>Select host or container method</sub><br>
- **[Prerequisites](#prerequisites)**<br><sub>Verify system architecture and ports</sub><br>
- **[Free up port 53](#free-up-port-53)**<br><sub>Resolve systemd-resolved conflicts</sub><br>
- **[Install and connect](#install-and-connect)**<br><sub>Deploy from snap store and grant interfaces</sub><br>
- **[Start and configure](#start-and-configure)**<br><sub>Initialize database and configure ftl</sub><br>
- **[Automated deployment](#automated-deployment)**<br><sub>Non-interactive installation flows</sub><br>
- **[Uninstall](#uninstall)**<br><sub>Remove the snap and restore host DNS settings</sub><br>

</details>

---

<a name="deployment-options"></a>
## Deployment options

Installing the Pi-hole [snap](https://snapcraft.io/store) directly on a Linux host is the preferred deployment method, followed by installing it inside an [LXD](https://canonical.com/lxd) container.

### Direct Linux host installation

Installing directly on the host operating system provides the most straightforward network configuration. This is the ideal setup for dedicated servers (such as a Raspberry Pi or home server) where Pi-hole acts as the primary network resource.

**Advantages**
- **Simplified networking**

   Avoids port forwarding, NAT routing, or container bridge configurations.
- **Direct hardware access**

   Requires no command translation or proxy configuration.
- **Minimal overhead**

   Executes natively with zero containerisation layers.

**Disadvantages**
- **Resource conflicts**

   May conflict with existing host services that bind to port 53 (DNS) or port 80 (HTTP).

### LXD container installation

Installing inside an LXD container isolates the Pi-hole environment from the host operating system, making it suitable for multi-purpose servers.

**Advantages**
- **Environment isolation**

   Separates Pi-hole and its dependencies from other services on the host.
- **No port conflicts**

   Allows other applications on the host to use ports 53 and 80, as the container has its own IP address.
- **Snapshot and migration support**

   Simplifies backups, cloning, and migrating the instance to other hosts.

**Disadvantages**
- **Networking complexity**

   Requires setting up proxy devices or network bridges to allow external clients to access the DNS service.

<a name="prerequisites"></a>
## Prerequisites

Before starting, ensure that the snap daemon ([`snapd`](https://snapcraft.io/docs/tutorials/install-the-daemon)) is installed and running on the host system.

### Install snapd

Choose your Linux distribution below to install `snapd`:

<details>
<summary>&ensp;<b>Ubuntu / Linux Mint / Pop!_OS / KDE neon</b></summary>

`snapd` is pre-installed by default on Ubuntu and its flavor derivatives. If it was removed, you can reinstall it running:
```bash
sudo apt update
sudo apt install -y snapd
```
</details>

<details>
<summary>&ensp;<b>Debian / Raspberry Pi OS</b></summary>

```bash
sudo apt update
sudo apt install -y snapd
```

> [!NOTE]
> Log out and back in, or reboot, if snap commands are not available in your
> shell after installation.
</details>

<details>
<summary>&ensp;<b>RHEL / Rocky Linux / AlmaLinux</b></summary>

Install `snapd` by enabling the EPEL repository:
```bash
sudo dnf install -y epel-release
sudo dnf install -y snapd
sudo systemctl enable --now snapd.socket
```

> [!NOTE]
> Log out and back in, or reboot, to refresh your shell's snap command path.
</details>

<details>
<summary>&ensp;<b>Fedora</b></summary>

```bash
sudo dnf install -y snapd
```

> [!NOTE]
> Log out and back in, or reboot, if snap commands are not available in your
> shell after installation.
</details>

<details>
<summary>&ensp;<b>Arch Linux / Manjaro</b></summary>

`snapd` is available in the Arch User Repository (AUR). Build it manually:
```bash
git clone https://aur.archlinux.org/snapd.git
cd snapd
makepkg -si
sudo systemctl enable --now snapd.socket
```
Alternatively, you can install it using an AUR helper:
```bash
yay -S snapd
sudo systemctl enable --now snapd.socket
```
</details>

<details>
<summary>&ensp;<b>openSUSE</b></summary>

Add the official snappy repository and install `snapd`:
```bash
# For openSUSE Leap 15.5:
sudo zypper addrepo --refresh https://download.opensuse.org/repositories/system:snappy/openSUSE_Leap_15.5/system:snappy.repo
sudo zypper install -y snapd
sudo systemctl enable --now snapd
```
*(Replace `openSUSE_Leap_15.5` in the URL with your respective version, such as `openSUSE_Tumbleweed` or `openSUSE_Leap_15.6` if using a different release).*
</details>

<details>
<summary>&ensp;<b>Alpine Linux</b></summary>

Enable the community repository in `/etc/apk/repositories`, then run:
```bash
sudo apk add snapd
sudo rc-update add snapd
sudo rc-service snapd start
```
</details>

---

<a name="free-up-port-53"></a>
## Free up port 53

Many Linux distributions run a local DNS resolver service that binds to port 53 by default, which will conflict with Pi-hole FTL. Follow the steps below for your init system to free up port 53:

> [!WARNING]
> Changing the host resolver can temporarily break DNS on the machine. Keep a
> second terminal open and know which service was listening on port 53 before
> disabling or restarting it.

### systemd distributions

On systemd-based distributions (such as Ubuntu, Debian, Fedora, RHEL, Rocky Linux, or AlmaLinux), a local stub resolver service named `systemd-resolved` typically listens on port 53. If active, configure a drop-in override to disable its stub listener:

```bash
if systemctl is-active --quiet systemd-resolved; then
    sudo mkdir -p /etc/systemd/resolved.conf.d
    printf '[Resolve]\nDNS=127.0.0.1\nDNSStubListener=no\n' | sudo tee /etc/systemd/resolved.conf.d/pihole.conf
    sudo systemctl restart systemd-resolved
elif sudo ss -tulpn | grep -q ":53 "; then
    echo "Error: Port 53 conflict detected. Identify and stop the conflicting service:"
    sudo ss -tulpn | grep :53
fi
```

### non-systemd distributions

On non-systemd distributions (such as Alpine Linux, Void Linux, Devuan, MX Linux, or Gentoo), `systemd-resolved` is not present. If port 53 is occupied, it is typically being bound by another service like `dnsmasq`, `unbound`, or `named`.

Identify and stop the conflicting listener using `ss`:

```bash
if command -v ss >/dev/null 2>&1 && sudo ss -tulpn | grep -q ":53 "; then
    echo "Error: Port 53 conflict detected. Identify and stop the conflicting service:"
    echo ""
    sudo ss -tulpn | grep :53
    echo ""
fi
```

---

<a name="install-and-connect"></a>
## Install and connect

Install the snap package from the Snap Store:

```bash
sudo snap install pihole-by-rajannpatel
```

> [!IMPORTANT]
> **Command Aliases** Because the snap is currently published under the developer namespace `pihole-by-rajannpatel` rather than `pihole`, its commands are prefixed to prevent collisions. To use the standard `pihole` commands shown in this documentation, you must map the [aliases](https://snapcraft.io/docs/commands-and-aliases) manually after installation:
> ```bash
> sudo snap alias pihole-by-rajannpatel.pihole pihole
> ```

### Default networking interfaces
The following [interfaces](https://snapcraft.io/docs/supported-interfaces) are expected for normal DNS and dashboard operation. Store installs usually connect them automatically, but operators should verify the real state with [`snap connections`](https://snapcraft.io/docs/interface-management) `pihole-by-rajannpatel`, especially after local `--dangerous` installs or manual disconnections:
* **`network`**

   Allows Pi-hole to make outbound connections (e.g. forwarding queries to upstream DNS).
* **`network-bind`**

   Allows Pi-hole to bind to ports on physical interfaces to serve inbound DNS and Admin Console traffic.
* **`network-observe`**

   Allows diagnostic tools (like `pihole status` and `pihole snap-check`) to inspect local sockets and query routing parameters.

### Feature-specific interface connections
Connect additional host-reaching permissions only for the deployment features that require them:

---
#### Optional telemetry (Web Console status)
---

Connect these interfaces to allow the web administrator console to read and display host CPU load, RAM usage, and disk capacity metrics:
```bash
sudo snap connect pihole-by-rajannpatel:system-observe
sudo snap connect pihole-by-rajannpatel:hardware-observe
sudo snap connect pihole-by-rajannpatel:mount-observe
```

---
#### Optional system optimizations
---

* **`time-control`**

   Allows the embedded NTP client to sync the host clock (critical for verifying DNSSEC signature validity).
* **`process-control`**

   Allows FTL to elevate its query-resolving threads to real-time priority under high load.
```bash
sudo snap connect pihole-by-rajannpatel:time-control
sudo snap connect pihole-by-rajannpatel:process-control
```

---
#### Optional DHCP server features
---

Connect these interfaces if you plan to use Pi-hole as your local DHCP server to allocate IP leases:
```bash
sudo snap connect pihole-by-rajannpatel:network-control
sudo snap connect pihole-by-rajannpatel:firewall-control
```

---

<a name="start-and-configure"></a>
## Start and configure

To set up or repair your Pi-hole snap installation, run the interactive configuration wizard:

```bash
sudo pihole -r
```

This wizard will automatically perform system prerequisite checks (detecting port 53 conflicts and disconnected plugs), configure your upstream DNS servers, prompt you to set a web admin password (optional, but highly recommended), and enable/start the `pihole-ftl` service.

Alternatively, you can manually enable the daemon and set the password:

```bash
sudo snap start --enable pihole-by-rajannpatel.pihole-ftl
sudo pihole setpassword
```

> [!NOTE]
> **Why does the snap daemon install in a disabled state?**
> The service is intentionally disabled on initial installation ([`install-mode: disable`](https://snapcraft.io/docs/services-and-daemons)) rather than starting automatically. This ensures:
> 1. **Port 53 Collision Prevention**: It prevents the daemon from crash-looping on hosts where `systemd-resolved` or another local resolver is already binding port 53.
> 2. **Sandbox Interface Configuration**: It allows the operator to configure manual interface connections (such as `system-observe` or `network-control`) before the daemon boots.
> 3. **Web Dashboard Security**: It allows the administrator to set the web admin password (`sudo pihole setpassword`) before the web server is exposed to the local network.

Finally, access the web dashboard at `http://<your-host-ip>/admin`.

---

<a name="automated-deployment"></a>
## Automated deployment

For automated deployments (such as provisioning an instance on [Ubuntu Core](https://ubuntu.com/core), KVM, [Multipass](https://multipass.run/), or bare-metal edge devices), all the above installation and configuration steps can be automated using [cloud-init](https://canonical.com/cloud-init). For details, refer to the [[Install using cloud-init|How-to:-install-using-cloud-init]] guide.

---

<a name="uninstall"></a>
## Uninstall

To remove the Pi-hole snap and restore the host's default DNS settings:

1. Remove the snap package:
   ```bash
   sudo snap remove pihole-by-rajannpatel
   ```

2. Clean up host systemd-resolved settings:
   Because strict snap confinement prevents the snap from modifying host configuration during removal, you must manually remove the `systemd-resolved` drop-in config and restart the resolver on the host:
   ```bash
   sudo rm -f /etc/systemd/resolved.conf.d/pihole.conf
   sudo systemctl restart systemd-resolved
   ```
