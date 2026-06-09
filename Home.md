<details>
<summary>&ensp;TABLE OF CONTENTS<br><sup>&emsp;&ensp;&thinsp;&thinsp;CLICK TO EXPAND</sup><br></summary>

- **[What is the Pi-hole snap?](#what-is-the-pi-hole-snap)**<br><sub>Immutable network ad blocker</sub><br>
- **[Choose your journey](#choose-your-journey)**<br><sub>Tutorials, how-to guides, and reference</sub><br>
- **[How does it work?](#how-does-it-work)**<br><sub>Strict confinement and system integration</sub><br>
- **[Who is it for?](#who-is-it-for)**<br><sub>Home labs and enterprise edge deployments</sub><br>
- **[Why choose the Pi-hole snap?](#why-choose-the-pi-hole-snap)**<br><sub>Automatic updates and security</sub><br>

</details>

---

<a name="what-is-the-pi-hole-snap"></a>
## What is the Pi-hole snap?

It is a strictly confined, native [snap](https://snapcraft.io/store) package for [Pi-hole](https://pi-hole.net), the network-wide ad-blocking DNS sinkhole. It packages Pi-hole's DNS resolver, DHCP server, and web admin interface into a single, immutable package.

<a name="choose-your-journey"></a>
## Choose your journey

<a name="mascot-journey"><img alt="machine" width="250" src="./images/choose-journey.png" /></a>

The lifecycle of your Pi-hole deployment is organized into three phases: Day 0, Day 1, and Day 2. Whether you are an **Infrastructure as Code (IaC) engineer**, a **security-focused professional**, or an **Ubuntu administrator**, this framework guides you from initial design to long-term maintenance.

### 🌅 Day 0: Design and architecture

Day 0 focuses on planning, architecture, and selecting the right environment for your deployment goals. 

* **Public cloud deployments**
   
   Cost sensitive users that don't want to buy their own hardware or self host will want to use Google Cloud Platform's Free Tier for enterprise-grade service on a budget of $0. Other benefits include, stringent security compliance, zero hardware costs, and high-performance global networks with ultra-low latency to public DNS resolvers.
* **Edge and home lab deployments**
   
   Ubuntu LTS and Ubuntu Core users might prefer on-premise hardware like Raspberry Pis or local LXD containers for complete control, dedicated host networking, and data sovereignty.
* **Tinkering and learning**
   
   Administrators testing the waters can choose a local virtual environment managed by Multipass. This is ideal for quickly learning about Pi-hole without altering your network.

### 🚀 Day 1: Deploy and provision

Day 1 is about executing your deployment strategy. Select the guide that matches your Day 0 decisions:

- **Automated cloud deployment**

   [[Install using cloud-init|How-to:-install-using-cloud-init]] for IaC-driven provisioning on public clouds or other virtualization environments.
- **Direct host deployment**

   [[Install on Linux|How-to:-install-on-Linux]] for dedicated hardware.
- **Ubuntu Core deployment**

   [[Install on Ubuntu Core|How-to:-install-on-Ubuntu-Core]] for IoT and edge devices.
- **Isolated container deployment**

   [[Install in a LXD container|How-to:-install-in-a-LXD-container]] for secure separation.
- **Local virtual environment**

   [[Install using Multipass|How-to:-install-using-Multipass]] for development and testing.

### ⚙️ Day 2: Operations and maintenance

Day 2 encompasses the ongoing, day-to-day management of your Pi-hole service. 

Because the Pi-hole snap provides automatic, transactional background updates with built-in rollbacks, the burden of OS-level dependency conflicts and manual software updates is largely eliminated. This allows administrators to focus on higher-level operations:

- Securing the web interface with SSL/TLS (Caddy)
- Configuring DHCP settings
- Monitoring the operator `runbook` and system telemetry
- Executing routine backups and restores
- Integrating custom configurations

<a name="how-does-it-work"></a>
## How does it work?

<a name="mascot-how-works"><img alt="machine" width="250" src="./images/how-works.png" /></a>

The Pi-hole snap packages the `pihole-FTL` DNS engine, the web admin interface, and all dependencies into a single, immutable filesystem. The snap daemon (`snapd`) manages the deployment, isolating the application from the host operating system.

### Background services

The snap package defines the primary components of Pi-hole as systemd-managed snap services:

* **`pihole-FTL`**

   Resolves DNS queries and executes domain blocking.
* **Web server**

   Serves the administrative dashboard.

When you install the snap, `snapd` registers these services. The services start automatically on boot and restart upon failure.

### Confinement and interfaces

The Pi-hole snap operates under strict confinement. It cannot read from or write to the host operating system without explicit permission. The snap uses interfaces (plugs and slots) to access necessary system resources, categorized into auto-connected and manually connected interfaces:

* **Auto-Connected Interfaces (No Administrator Action Required)**

   - **`network`**

      Allows the snap to function as a network client, forwarding unresolved DNS queries to upstream DNS servers.
   - **`network-bind`**

      Allows the `pihole-FTL` daemon to bind to host network interfaces to listen for inbound DNS (port 53) and web dashboard (port 80/443) traffic.
   - **`network-observe`**

      Required for primary CLI diagnostics. Allows status reporting commands (like `pihole status`) to query network ports and interface state.

* **Manual Interface Connections (Action Required by Administrator)**

   - **`system-observe` / `hardware-observe` / `mount-observe`**

      Optional telemetry. Allows the web dashboard to query host memory, CPU load, and disk statistics.
   - **`time-control` / `process-control`**

      Optional performance enhancements. Used for NTP clock syncing (DNSSEC validation) and elevating DNS thread scheduler priority.
   - **`network-control` / `firewall-control`**

      Optional DHCP features. Permits `pihole-FTL` to manage IP leases, broadcast DHCP packets, and set firewall rules.

Because the snap is strictly confined, administrators must resolve host-level port conflicts (such as `systemd-resolved` occupying port 53) before DNS traffic can reach the Pi-hole snap.

### Filesystem layout

The snap daemon mounts the snap (`$SNAP`) as a read-only filesystem. Consequently, Pi-hole does not write data to traditional directories like `/etc/pihole` or `/var/log`.

* **Immutable binaries**

   Executables and default configurations reside in the read-only `/snap/pi-hole/current/` directory.
* **Persistent state**

   Writable data, including the `gravity.db` blocklist database, user configurations, and FTL logs, resides in `$SNAP_DATA`. This maps to `/var/snap/pihole-by-rajannpatel/current/` on the host system.

### Command-line execution

The snap exposes standard Pi-hole commands to the host system as snap applications. Executing a command such as `pihole -g` (to update the gravity database) invokes a wrapper script. This wrapper routes the command securely into the confined snap environment, ensuring it interacts only with authorized files in `$SNAP_DATA`.

### Transactional updates

The `snapd` service manages updates `transactionally` in the background. If a snap update fails or disrupts the service, the system automatically rolls back to the previous known-good version. This mechanism maintains DNS uptime without requiring manual intervention or manual execution of update scripts.

<a name="who-is-it-for"></a>
## Who is it for?

* **[Ubuntu LTS (Server/Desktop)](https://ubuntu.com/) and [Ubuntu Core](https://ubuntu.com/core) administrators**

   The snap provides a native deployment method for Ubuntu LTS and Ubuntu Core. Because Ubuntu Core relies exclusively on snaps, this package serves as the primary method for running Pi-hole natively on those edge devices.
* **Infrastructure as Code (IaC) engineers**

   Deploying the snap simplifies server provisioning when using cloud-init or other automation tools. It reduces deployment to a single command (`snap install pihole-by-rajannpatel`), avoids interactive prompts, and guarantees a consistent filesystem state across all instances.
* **Administrators requiring automated maintenance**

   The `snapd` daemon updates the software `transactionally` in the background. It includes built-in rollback capabilities if an update fails. This eliminates the need to manually execute `pihole -up` and prevents OS-level dependency conflicts.
* **Security-focused engineers**

   The snap operates under strict confinement. AppArmor and `cgroups` sandbox the application, ensuring that vulnerabilities within the Pi-hole web interface or DNS engine cannot compromise the host operating system. A live, interactive [Vulnerability Report](https://rajannpatel.github.io/snap-pi-hole/vulnerabilities/) is generated for every build, providing detailed confinement mitigation justifications for all detected CVEs.

<a name="why-choose-the-pi-hole-snap"></a>
## Why choose the Pi-hole snap?

Snaps provide a comprehensive, multi-layered approach to software distribution that extends from basic application delivery to full system management. The Pi-hole snap leverages these capabilities to provide a superior deployment experience:

- **System Integrity**

   The snap is a tamper-proof, GPG-signed, and compressed read-only filesystem image. Unlike traditional packages, it is mounted rather than unpacked on disk, preventing accidental mutations to the packaged binaries.
- **Safe & Reliable Updates**

   Updates are fully transactional. If a Pi-hole update breaks your network's DNS, you have clear rollback capabilities to safely return to the previous stable state (`snap revert pihole-by-rajannpatel`).
- **Security by Design**

   The snap security model follows a "deny by default" principle. Pi-hole runs in an isolated AppArmor sandbox, with system access mediated through pre-defined interfaces explicitly controlled by the administrator. Detected vulnerabilities are continuously audited against these sandbox controls and published in the live [Vulnerability Reports](https://rajannpatel.github.io/snap-pi-hole/vulnerabilities/).
- **Long-Term Maintainability**

   Snapping Pi-hole decouples it from your underlying OS library versions, effectively solving dependency conflicts "forever in the future" and keeping your host operating system clean.
- **Built-in Data Protection**

   Snaps include a native backup and restore mechanism (`snap save pihole-by-rajannpatel`). Pre-refresh hooks also automatically back up your Pi-hole configuration and blocklists to ensure your user state is perfectly preserved during updates or rollbacks.
