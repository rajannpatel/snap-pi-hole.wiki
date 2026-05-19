This tutorial guides through the process of configuring a fresh Ubuntu machine as a network-wide ad blocker using the Pi-hole snap.

> [!NOTE]
> **Pre-release status.** This snap is currently in pre-release and is available in the `edge` channel of the Snap Store.

<details>
<summary>&ensp;TABLE OF CONTENTS<br><sup>&emsp;&ensp;&thinsp;&thinsp;CLICK TO EXPAND</sup><br></summary>

- **[PREREQUISITES](#prerequisites)**
- **[INSTALL THE SNAP](#install-the-snap)**
- **[FREE UP PORT 53](#free-up-port-53)**
- **[VERIFY PORT AVAILABILITY](#verify-port-availability)**
- **[CONNECT INTERFACES](#connect-interfaces)**
- **[START THE DAEMON](#start-the-daemon)**
- **[ACCESS THE DASHBOARD](#access-the-dashboard)**
- **[MANAGE AUTOMATED TASKS](#manage-automated-tasks)**

</details>

---

<a name="prerequisites"></a>
## Prerequisites

Before starting, ensure the following requirements are met:
- A computer running Ubuntu Server or Ubuntu Desktop.
- Access to a terminal with administrative privileges.
- An active internet connection.

---

<a name="install-the-snap"></a>
## Install the snap

Install the snap package from the Snap Store:

```bash
sudo snap install pihole-by-rajannpatel --edge
```

### Understanding the installation command

- **`sudo`**: Stands for "superuser do". It executes the command with root administrative privileges, which are required to modify system software.
- **`snap`**: The command-line tool used to manage snap packages. Snaps are containerized software packages that bundle an application and all its dependencies, ensuring they run consistently across different Linux distributions.
- **`install`**: The sub-command that tells snap to download and install a package.
- **`pihole-by-rajannpatel`**: The unique identifier of the Pi-hole snap in the Snap Store.
- **`--edge`**: Specifies the release channel. Channels control which version of the snap is installed. The `edge` channel contains the latest development builds.

### Configure aliases

Because the snap is published under the developer namespace `pihole-by-rajannpatel` rather than the generic `pihole` name, commands are prefixed to prevent naming conflicts. To use the standard `pihole` commands, map the aliases manually:

```bash
sudo snap alias pihole-by-rajannpatel.pihole pihole
sudo snap alias pihole-by-rajannpatel.check-system pihole.check-system
sudo snap alias pihole-by-rajannpatel.health pihole.health
sudo snap alias pihole-by-rajannpatel.status pihole.status
sudo snap alias pihole-by-rajannpatel.debug pihole.debug
sudo snap alias pihole-by-rajannpatel.snapdebug pihole.snapdebug
```

- **`snap alias`**: Associates a command from a snap package with a shorter, more convenient command name on the host system.

---

<a name="free-up-port-53"></a>
## Free up port 53

Pi-hole acts as a Domain Name System (DNS) resolver. DNS is the system that translates human-readable domain names (like `example.com`) into computer-readable IP addresses. DNS servers run on port 53, which is a virtual communication channel reserved for network traffic.

On modern Ubuntu systems, the local DNS resolver service `systemd-resolved` binds to port 53 by default. To allow Pi-hole to receive DNS queries, disable the local resolver:

```bash
sudo mkdir -p /etc/systemd/resolved.conf.d
printf '[Resolve]\nDNSStubListener=no\n' | sudo tee /etc/systemd/resolved.conf.d/pihole.conf
sudo systemctl restart systemd-resolved
```

### Understanding the configuration commands

- **`mkdir -p`**: Creates a directory. The `-p` flag ensures that any parent directories in the path are created if they do not exist.
- **`/etc/systemd/resolved.conf.d`**: The directory where configuration overrides for the `systemd-resolved` service are stored.
- **`printf`**: Formats and prints text to the terminal.
- **`[Resolve]\nDNSStubListener=no\n`**: The configuration directive that tells the system resolver not to listen on port 53.
- **`tee`**: Reads from standard input and writes to both standard output and a file. This allows writing to a system file while running with administrative privileges.
- **`systemctl restart`**: Restarts a background service to apply the configuration changes.

---

<a name="verify-port-availability"></a>
## Verify port availability

To verify that port 53 and port 80 are available for Pi-hole, run the built-in diagnostic tool:

```bash
sudo pihole.check-system
```

This utility scans the system ports, identifies any applications blocking the required ports, and provides remediation commands.

---

<a name="connect-interfaces"></a>
## Connect interfaces

Snaps are strictly confined to protect system security. By default, a confined snap cannot access host resources like network sockets, hardware information, or system files. Access is granted by connecting snap interfaces, which consist of plugs (on the snap side) and slots (on the host system side).

Connect the required interfaces to grant Pi-hole the necessary permissions:

```bash
sudo snap connect pihole-by-rajannpatel:network-bind
sudo snap connect pihole-by-rajannpatel:network-observe
```

### Understanding the interface commands

- **`snap connect`**: Connects a snap plug to a host slot to grant a specific permission.
- **`network-bind`**: A required interface that allows the snap to bind to privileged network ports on the host, such as port 53 (DNS) and port 80 (HTTP).
- **`network-observe`**: A required interface that allows the snap to query host network status and interfaces.

### Connect optional interfaces

Depending on the deployment requirements, connecting optional interfaces can enable additional features:

```bash
sudo snap connect pihole-by-rajannpatel:time-control
sudo snap connect pihole-by-rajannpatel:process-control
sudo snap connect pihole-by-rajannpatel:system-observe
sudo snap connect pihole-by-rajannpatel:hardware-observe
sudo snap connect pihole-by-rajannpatel:mount-observe
```

- **`time-control`**: Allows the snap to verify and synchronize the host system time, which is required for DNS Security Extensions (DNSSEC) validation.
- **`process-control`**: Allows the snap to adjust thread priorities for faster DNS resolution.
- **`system-observe`**, **`hardware-observe`**, and **`mount-observe`**: Allow the Pi-hole web dashboard to retrieve and display system resource utilization, such as CPU, RAM, and disk space.

If the instance acts as the network DHCP server, connect the networking control interfaces:

```bash
sudo snap connect pihole-by-rajannpatel:network-control
sudo snap connect pihole-by-rajannpatel:firewall-control
```

- **`network-control`**: Allows the snap to broadcast DHCP packets.
- **`firewall-control`**: Allows the snap to manage firewall rules for packet routing.

---

<a name="start-the-daemon"></a>
## Start the daemon

Enable and start the Pi-hole background service:

```bash
sudo snap start --enable pihole-by-rajannpatel.pihole-ftl
```

### Understanding the start command

- **`snap start`**: Launches the background service defined by the snap.
- **`--enable`**: Configures the service to start automatically whenever the host system boots.
- **`pihole-ftl`**: The name of the DNS engine daemon that handles DNS resolution and domain blocking.

---

<a name="access-the-dashboard"></a>
## Access the dashboard

Open a web browser and navigate to `http://<machine-ip>/admin`, replacing `<machine-ip>` with the actual IP address of the Ubuntu host.

To begin blocking advertisements across the network, configure the local router or individual client devices to use the IP address of the Ubuntu host as the primary DNS server.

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
