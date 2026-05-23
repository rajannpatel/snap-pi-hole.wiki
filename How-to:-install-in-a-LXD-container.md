[LXD](https://canonical.com/lxd) containers provide a lightweight, high-performance environment for deploying the [Pi-hole snap](https://snapcraft.io/pihole-by-rajannpatel). This guide outlines how to deploy a dedicated Pi-hole instance inside an LXD container.

<details>
<summary>&ensp;TABLE OF CONTENTS<br><sup>&emsp;&ensp;&thinsp;&thinsp;CLICK TO EXPAND</sup><br></summary>

- **[Deployment options](#deployment-options)**<br><sub>Choose manual or automated methods</sub><br>
- **[Prerequisites](#prerequisites)**<br><sub>Host system and LXD preparation</sub><br>
- **[Automated deployment via cloud-init](#automated-deployment-via-cloud-init)**<br><sub>Declarative container provisioning</sub><br>
- **[Manual installation pathway](#manual-installation-pathway)**<br><sub>Container launch and port mappings</sub><br>
- **[Access the dashboard](#access-the-dashboard)**<br><sub>Verify service and reach web console</sub><br>
- **[Tearing down](#tearing-down)**<br><sub>Removing LXD resources cleanly</sub><br>

</details>

---

<a name="deployment-options"></a>
## Deployment options

Installing the Pi-hole [snap](https://snapcraft.io/store) directly on a Linux host is the preferred deployment method, followed by installing it inside an LXD container.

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

---

<a name="prerequisites"></a>
## Prerequisites

Before starting, ensure you have LXD installed and initialized on your host system:

* **Install LXD**
  
   Ensure the `lxd` snap is installed:
   ```bash
   sudo snap install lxd --channel latest/stable
   ```

* **Configure permissions**
  
   Add your user to the `lxd` group so you can manage containers without using `sudo`:
   ```bash
   sudo usermod -aG lxd $USER
   newgrp lxd
   ```

* **Initialize LXD**
  
   Initialize the LXD storage and network bridges with default settings:
   ```bash
   lxd init --auto
   ```

---

<a name="automated-deployment-via-cloud-init"></a>
## Automated deployment via cloud-init

The fastest way to get a pre-configured Pi-hole container running is to launch the container using a [cloud-init](https://canonical.com/cloud-init) configuration blueprint:

```bash
lxc launch ubuntu:lts pihole-container --config user.user-data="$(curl -sSL https://raw.githubusercontent.com/wiki/rajannpatel/snap-pi-hole/cloud-init.yaml)"
```

For more details on automated deployments, refer to the [[Install using cloud-init|How-to:-install-using-cloud-init]] guide.

---

<a name="manual-installation-pathway"></a>
## Manual installation pathway

If you prefer to configure the container step-by-step, execute the following commands from your host terminal:

### 1. Launch the container
Start a fresh [Ubuntu LTS](https://ubuntu.com/) container and wait for the snapd environment to seed:
```bash
lxc launch ubuntu:lts pihole-container
lxc exec pihole-container -- snap wait system seed
```

### 2. Free port 53
Disable the container's local `systemd-resolved` stub listener on port 53 so Pi-hole can bind to it:
```bash
lxc exec pihole-container -- sudo mkdir -p /etc/systemd/resolved.conf.d
lxc exec pihole-container -- sh -c "printf '[Resolve]\nDNS=127.0.0.1\nDNSStubListener=no\n' > /etc/systemd/resolved.conf.d/pihole.conf"
lxc exec pihole-container -- sudo systemctl restart systemd-resolved
```

### 3. Install the snap
Install the `pihole-by-rajannpatel` package inside the container:
```bash
lxc exec pihole-container -- sudo snap install pihole-by-rajannpatel
```

### 4. Configure aliases
Map convenience command aliases inside the container:
```bash
lxc exec pihole-container -- sudo snap alias pihole-by-rajannpatel.pihole pihole
lxc exec pihole-container -- sudo snap alias pihole-by-rajannpatel.check-system pihole.check-system
lxc exec pihole-container -- sudo snap alias pihole-by-rajannpatel.health pihole.health
lxc exec pihole-container -- sudo snap alias pihole-by-rajannpatel.status pihole.status
lxc exec pihole-container -- sudo snap alias pihole-by-rajannpatel.debug pihole.debug
lxc exec pihole-container -- sudo snap alias pihole-by-rajannpatel.snapdebug pihole.snapdebug
```

### 5. Connect interfaces
Connect the diagnostics interface:
```bash
lxc exec pihole-container -- sudo snap connect pihole-by-rajannpatel:network-observe
```

*(Optional)* Connect additional system observation or optimization interfaces:
```bash
lxc exec pihole-container -- sudo snap connect pihole-by-rajannpatel:system-observe
lxc exec pihole-container -- sudo snap connect pihole-by-rajannpatel:hardware-observe
lxc exec pihole-container -- sudo snap connect pihole-by-rajannpatel:mount-observe
```

### 6. Expose container ports
Map the container's ports to your host machine's IP address:
```bash
lxc config device add pihole-container pihole-port-80-tcp proxy listen=tcp:0.0.0.0:80 connect=tcp:127.0.0.1:80
lxc config device add pihole-container pihole-port-443-tcp proxy listen=tcp:0.0.0.0:443 connect=tcp:127.0.0.1:443
lxc config device add pihole-container pihole-port-53-tcp proxy listen=tcp:0.0.0.0:53 connect=tcp:127.0.0.1:53
lxc config device add pihole-container pihole-port-53-udp proxy listen=udp:0.0.0.0:53 connect=udp:127.0.0.1:53
```

### 7. Start the daemon
Enable and start the Pi-hole FTL DNS engine service, and configure the admin password:
```bash
lxc exec pihole-container -- sudo snap start --enable pihole-by-rajannpatel.pihole-ftl
lxc exec pihole-container -- sudo pihole setpassword
```

---

<a name="access-the-dashboard"></a>
## Access the dashboard

1. **Get the container IP address**
   
    From your host machine's terminal, list your containers:
    ```bash
    lxc list pihole-container
    ```
    Note the IPv4 address listed for your container (e.g. `10.123.45.67`).

2. **Open the web dashboard**
   
    Open your host machine's web browser and navigate to `http://<container-ip>/admin` (or `http://<host-ip>/admin` if using the proxy devices).

---

<a name="tearing-down"></a>
## Tearing down

To delete the container and erase all associated data, run:
```bash
lxc delete pihole-container --force
```
