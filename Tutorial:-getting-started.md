This tutorial guides you through the process of configuring a fresh Ubuntu LTS or Ubuntu Core machine as a network-wide ad blocker using the [Pi-hole snap](https://snapcraft.io/pihole-by-rajannpatel).

<details>
<summary>&ensp;TABLE OF CONTENTS<br><sup>&emsp;&ensp;&thinsp;&thinsp;CLICK TO EXPAND</sup><br></summary>

- **[Key terms and technologies](#key-terms-and-technologies)**<br><sub>Core concepts and terminology</sub><br>
- **[Prerequisites](#prerequisites)**<br><sub>System requirements and preparation</sub><br>
- **[Install the snap](#install-the-snap)**<br><sub>Download and deploy from stable channel</sub><br>
- **[Free up port 53](#free-up-port-53)**<br><sub>Resolve systemd-resolved port conflicts</sub><br>
- **[Connect interfaces](#connect-interfaces)**<br><sub>Grant sandbox permissions</sub><br>
- **[Start the daemon](#start-the-daemon)**<br><sub>Bootstrap the system services</sub><br>
- **[Verify port availability](#verify-port-availability)**<br><sub>Check DNS resolver bindings</sub><br>
- **[Access the dashboard](#access-the-dashboard)**<br><sub>Web interface login and password setup</sub><br>
- **[Manage automated tasks](#manage-automated-tasks)**<br><sub>Cron jobs and gravity updates</sub><br>
- **[Next steps](#next-steps)**<br><sub>Additional guides and resources</sub><br>

</details>

---

<a name="key-terms-and-technologies"></a>
## Key terms and technologies

If you are new to Ubuntu LTS, Ubuntu Core, snaps, or networking, here are the main concepts and tools you will encounter in this tutorial:

* **[Snap](https://snapcraft.io/store)**

   A secure, confined software package that bundles an application and all its dependencies, ensuring consistent behavior across Linux distributions (see the official [Snapcraft overview](https://snapcraft.io/docs/snapcraft-overview)).
* **Pi-hole**

   A network-wide ad-blocking DNS sinkhole that blocks advertisements and tracking scripts by intercepting DNS queries.
* **DNS (Domain Name System)**

   The service that translates human-readable web addresses (like `example.com`) into computer-readable IP addresses.
* **Port 53**

   The standard virtual communication channel reserved for network DNS queries.
* **Confinement and interfaces**

   A security sandbox that isolates the snap. Snaps use "plugs" (requests) and "slots" (permissions) to securely interact with the host system via [interfaces](https://snapcraft.io/docs/interface-management).
* **systemd-resolved**

   The local DNS resolver service on modern Ubuntu LTS systems (Ubuntu Core has this disabled/unconfigured by default) that occupies port 53 by default and must be disabled to allow Pi-hole to run.

---

<a name="prerequisites"></a>
## Prerequisites

Before starting, ensure the following requirements are met:
- A computer running Ubuntu LTS (Server or Desktop) or Ubuntu Core.
- Access to a terminal with administrative privileges.
- An active internet connection.

---

<a name="install-the-snap"></a>
## Install the snap

Install the snap package from the Snap Store:

```bash
sudo snap install pihole-by-rajannpatel
```

### Understanding the installation command

- **`sudo`**

   Stands for "superuser do". It executes the command with root administrative privileges, which are required to modify system software.
- **`snap`**

   The command-line tool used to manage snap packages. Snaps are containerized software packages that bundle an application and all its dependencies, ensuring they run consistently across different Linux distributions.
- **`install`**

   The sub-command that tells snap to download and install a package.
- **`pihole-by-rajannpatel`**

   The unique identifier of the Pi-hole snap in the Snap Store.

### Configure aliases

Because the snap is published under the developer namespace `pihole-by-rajannpatel` rather than the generic `pihole` name, commands are prefixed to prevent naming conflicts. To use the standard `pihole` commands, map the [alias](https://snapcraft.io/docs/commands-and-aliases) manually:

```bash
sudo snap alias pihole-by-rajannpatel.pihole pihole
```

- **`snap alias`**

   Associates a command from a snap package with a shorter, more convenient command name on the host system.

---

<a name="free-up-port-53"></a>
## Free up port 53

Pi-hole acts as a Domain Name System (DNS) resolver. DNS is the system that translates human-readable domain names (like `example.com`) into computer-readable IP addresses. DNS servers run on port 53, which is a virtual communication channel reserved for network traffic.

On modern Ubuntu LTS systems, the local DNS resolver service `systemd-resolved` binds to port 53 by default. To allow Pi-hole to receive DNS queries, disable the local resolver:

```bash
sudo mkdir -p /etc/systemd/resolved.conf.d
printf '[Resolve]\nDNS=127.0.0.1\nDNSStubListener=no\n' | sudo tee /etc/systemd/resolved.conf.d/pihole.conf
sudo systemctl restart systemd-resolved
```

### Understanding the configuration commands

- **`mkdir -p`**

   Creates a directory. The `-p` flag ensures that any parent directories in the path are created if they do not exist.
- **`/etc/systemd/resolved.conf.d`**

   The directory where configuration overrides for the `systemd-resolved` service are stored.
- **`printf`**

   Formats and prints text to the terminal.
- **`[Resolve]\nDNSStubListener=no\n`**

   The configuration directive that tells the system resolver not to listen on port 53.
- **`tee`**

   Reads from standard input and writes to both standard output and a file. This allows writing to a system file while running with administrative privileges.
- **`systemctl restart`**

   Restarts a background service to apply the configuration changes.

---

<a name="connect-interfaces"></a>
## Connect interfaces

Snaps are [strictly confined](https://snapcraft.io/docs/snap-confinement) to protect system security. By default, a confined snap cannot access host resources like network sockets, hardware information, or system files. Access is granted by connecting snap [interfaces](https://snapcraft.io/docs/supported-interfaces), which consist of plugs (on the snap side) and slots (on the host system side).

### Default networking interfaces

The following [interfaces](https://snapcraft.io/docs/supported-interfaces) are expected for normal DNS and dashboard operation. Store installs usually connect them automatically, but verify the real state with [`snap connections`](https://snapcraft.io/docs/interface-management) `pihole-by-rajannpatel`, especially after local `--dangerous` installs or manual disconnections:
* **`network`**

   Allows Pi-hole to make outbound connections (e.g. forwarding queries to upstream DNS).
* **`network-bind`**

   Allows Pi-hole to bind to ports on physical interfaces to serve inbound DNS and Admin Console traffic.
* **`network-observe`**

   Allows the snap to query host network status, identify active network adapters, and inspect local sockets/routing tables for configuration and diagnostics.

### Feature-specific interface connections

Connect additional host-reaching permissions only for the deployment features that require them:

```bash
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

### Understanding the interfaces

- **`network`**
   
   This interface is normally connected for store installs. Verify with `snap connections`.

   Allows the snap to make outbound connections to resolve domains.
- **`network-bind`**
   
   This interface is normally connected for store installs. Verify with `snap connections`.

   Allows the snap to bind to privileged network ports on the host. These ports include port 53 for DNS query handling, port 80 for HTTP dashboard access, and port 443 for secure HTTPS dashboard access.
- **`network-observe`**
   
   This interface is normally connected for store installs. Verify with `snap connections`.

   Allows the snap to query host network status, identify active network adapters (like Ethernet or Wi-Fi), and fetch local routing tables. Pi-hole uses this to determine how to route queries back to local clients and run diagnostics.
- **`time-control`**
   
   This interface is optional.

   Allows the snap to verify and adjust system time. This is critical if Domain Name System Security Extensions (DNSSEC) are enabled. DNSSEC validates digital signatures on DNS records; if the system clock drifts, validation fails and resolves normal domains as invalid.
- **`process-control`**
   
   This interface is optional.

   Allows the snap to modify process scheduling. Pi-hole uses this to elevate its DNS resolution threads to real-time priority, reducing response latency under heavy query loads.
- **`system-observe`**
   
   This interface is optional.

   Allows the snap to read general system status, including process lists and CPU usage. The Pi-hole web dashboard displays these stats on the login page.
- **`hardware-observe`**
   
   This interface is optional.

   Allows the snap to retrieve hardware telemetry from the host machine, such as RAM utilization and processor temperatures, to display in the dashboard resource monitor.
- **`mount-observe`**
   
   This interface is optional.

   Allows the snap to inspect active filesystems and storage mounts. The dashboard uses this to report disk storage usage.
- **`network-control`**
   
   This interface is optional.

   Grants the snap permission to broadcast DHCP packets. DHCP servers allocate local IP addresses to devices on a network; doing so requires sending packets to all clients before they have assigned IP addresses.
- **`firewall-control`**
   
   This interface is optional.

   Allows the snap to modify the system firewall (such as `iptables` rules). This is necessary to route DHCP packets and handle packet filtering.

---

<a name="start-the-daemon"></a>
## Start the daemon

Enable and start the Pi-hole background service:

```bash
sudo snap start --enable pihole-by-rajannpatel.pihole-ftl
```

For details, refer to the Snapcraft [services and daemons guide](https://snapcraft.io/docs/services-and-daemons).

> [!NOTE]
> **Why does the snap daemon install in a disabled state?**
> The service is intentionally disabled on initial installation (`install-mode: disable`) rather than starting automatically. This ensures:
> 1. **Port 53 Collision Prevention**: It prevents the daemon from crash-looping on hosts where `systemd-resolved` or another local resolver is already binding port 53.
> 2. **Sandbox Interface Configuration**: It allows the operator to configure manual interface connections (such as `system-observe` or `network-control`) before the daemon boots.
> 3. **Web Dashboard Security**: It allows the administrator to set the web admin password (`sudo pihole setpassword`) before the web server is exposed to the local network.

### Understanding the start command

- **`snap start`**

   Launches the background service defined by the snap.
- **`--enable`**

   Configures the service to start automatically whenever the host system boots.
- **`pihole-ftl`**

   The name of the DNS engine daemon that handles DNS resolution and domain blocking.

---

<a name="verify-port-availability"></a>
## Verify port availability

To verify that port 53 and port 80 are available for Pi-hole, run the built-in diagnostic tool:

```bash
sudo pihole snap-check
```

This utility scans the system ports, identifies any applications blocking the required ports, and provides remediation commands.

---

<a name="access-the-dashboard"></a>
## Access the dashboard

Open a web browser and navigate to `http://<machine-ip>/admin`, replacing `<machine-ip>` with the actual IP address of the Ubuntu LTS or Ubuntu Core host.

To begin blocking advertisements across the network, configure the local router or individual client devices to use the IP address of the Ubuntu LTS or Ubuntu Core host as the primary DNS server.

---

<a name="manage-automated-tasks"></a>
## Manage automated tasks

The Pi-hole snap manages maintenance tasks automatically in the background.

### Database updates

The snap updates the gravity domain blocklist database weekly, executing every Sunday between 3:00 AM and 5:00 AM. To run a manual update of the blocklist database, execute the following command:

```bash
sudo pihole -g
```

### Automatic upgrades

The snap daemon automatically retrieves and installs updates in the background. Upgrades are transactional. If a configuration migration or health check fails during an upgrade, the update aborts and the service rolls back to the previous working version, ensuring continuous DNS availability.

---

<a name="next-steps"></a>
## Next steps

Now that you have your Pi-hole snap up and running on a standard Ubuntu LTS or Ubuntu Core machine, you might want to explore dedicated or production-grade deployment patterns:

* **Deploy on a dedicated appliance with [Ubuntu Core](https://ubuntu.com/core)**
  
   If you want to run Pi-hole as a secure, transaction-safe, read-only appliance on embedded hardware (like a Raspberry Pi), use a pre-built Ubuntu Core image, flash it to the device, and then install the Pi-hole snap. If you prefer to customize the setup, you can learn how to build your own custom, production-ready Ubuntu Core system image by following the official [Ubuntu Core: Build your first image](https://documentation.ubuntu.com/core/tutorials/build-your-first-image/) tutorial.

* **Advanced Deployments**
  
   Learn how to automate provisioning using [cloud-init](https://canonical.com/cloud-init), run within lightweight [LXD](https://canonical.com/lxd) containers, or migrate settings from an existing Pi-hole server by exploring the [[How-To Guides|How-to:-supported-deployment-patterns]].
