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

<a name="mascot-sinkhole"><img alt="machine" width="250" src="./images/ad-sinkhole.png" /></a>

It is a strictly confined, native [snap](https://snapcraft.io/store) package for [Pi-hole](https://pi-hole.net), the network-wide ad-blocking DNS sinkhole. It packages Pi-hole's DNS resolver, DHCP server, and web admin interface into a single, immutable package.

<a name="choose-your-journey"></a>
## Choose your journey

<a name="mascot-journey"><img alt="machine" width="250" src="./images/choose-journey.png" /></a>

Select the deployment guide that matches your goals and environment:

- **Tinkering, learning, and experimenting**

   If you are learning about Pi-hole, testing snaps, or experimenting with configuration options in a local virtual environment managed by [Multipass](https://multipass.run/), follow the [[Install using Multipass|How-to:-install-using-Multipass]] guide. This setup is optimized for local desktop environments (macOS, Windows, or Linux) and is not intended for running a production network service.

- **Uptime and enterprise-grade service**

   If you are deploying Pi-hole as a persistent, high-availability DNS service for your network, select one of the following production-ready methods:
  - **Direct host deployment**

     Install the snap directly on a dedicated server (such as a Raspberry Pi or server instance) for the most straightforward networking configuration. Refer to the [[Install on Linux|How-to:-install-on-Linux]] guide.
  - **Ubuntu Core deployment**

     Install the snap on Ubuntu Core, a minimal, transaction-based operating system designed for IoT and edge devices. Refer to the [[Install on Ubuntu Core|How-to:-install-on-Ubuntu-Core]] guide.
  - **Isolated container deployment**

     Install the snap inside an [LXD](https://canonical.com/lxd) container to isolate the environment from the host operating system while maintaining native performance. Refer to the [[Install in a LXD container|How-to:-install-in-a-LXD-container]] guide.
  - **Automated cloud deployment**

     Automate the provisioning of your instance on public cloud providers (such as AWS, Azure, or GCP) or local virtualization environments using [cloud-init](https://canonical.com/cloud-init). Refer to the [[Install using cloud-init|How-to:-install-using-cloud-init]] guide.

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

* **Manual Interface Connections (Action Required by Administrator)**

   - **`network-observe`**

      Required for primary CLI diagnostics. Allows status reporting commands (like `pihole status`) to query network ports and interface state.
   - **`system-observe` / `hardware-observe` / `mount-observe`**

      Optional telemetry. Allows the web dashboard to query host memory, CPU load, and disk statistics.
   - **`time-control` / `process-control`**

      Optional performance enhancements. Used for NTP clock syncing (DNSSEC validation) and elevating DNS thread scheduler priority.
   - **`network-control` / `firewall-control`**

      Optional DHCP features. Permits `pihole-FTL` to manage IP leases, broadcast DHCP packets, and set firewall rules.

Because the snap is strictly confined, administrators must resolve host-level port conflicts (such as `systemd-resolved` occupying port 53) before DNS traffic can reach the Pi-hole snap.

### Filesystem layout

The snap daemon mounts the snap daemon mounts the snap (`$SNAP`) as a read-only filesystem. Consequently, Pi-hole does not write data to traditional directories like `/etc/pihole` or `/var/log`.

* **Immutable binaries**

   Executables and default configurations reside in the read-only `/snap/pi-hole/current/` directory.
* **Persistent state**

   Writable data, including the `gravity.db` blocklist database, user configurations, and FTL logs, resides in `$SNAP_DATA`. This maps to `/var/snap/pi-hole/current/` on the host system.

### Command-line execution

The snap exposes standard Pi-hole commands to the host system as snap applications. Executing a command such as `pihole -g` (to update the gravity database) invokes a wrapper script. This wrapper routes the command securely into the confined snap environment, ensuring it interacts only with authorized files in `$SNAP_DATA`.

### Transactional updates

The `snapd` service manages updates transactionally in the background. If a snap update fails or disrupts the service, the system automatically rolls back to the previous known-good version. This mechanism maintains DNS uptime without requiring manual intervention or manual execution of update scripts.

<a name="who-is-it-for"></a>
## Who is it for?

* **[Ubuntu LTS (Server/Desktop)](https://ubuntu.com/) and [Ubuntu Core](https://ubuntu.com/core) administrators**

   The snap provides a native deployment method for Ubuntu LTS and Ubuntu Core. Because Ubuntu Core relies exclusively on snaps, this package serves as the primary method for running Pi-hole natively on those edge devices.
* **Infrastructure as Code (IaC) engineers**

   Deploying the snap simplifies server provisioning when using cloud-init or other automation tools. It reduces deployment to a single command (`snap install pi-hole`), avoids interactive prompts, and guarantees a consistent filesystem state across all instances.
* **Administrators requiring automated maintenance**

   The `snapd` daemon updates the software transactionally in the background. It includes built-in rollback capabilities if an update fails. This eliminates the need to manually execute `pihole -up` and prevents OS-level dependency conflicts.
* **Security-focused engineers**

   The snap operates under strict confinement. AppArmor and cgroups sandbox the application, ensuring that vulnerabilities within the Pi-hole web interface or DNS engine cannot compromise the host operating system.

<a name="why-choose-the-pi-hole-snap"></a>
## Why choose the Pi-hole snap?

Snaps provide a comprehensive, multi-layered approach to software distribution that extends from basic application delivery to full system management. The Pi-hole snap leverages these capabilities to provide a superior deployment experience:

- **System Integrity**

   The snap is a tamper-proof, GPG-signed, and compressed read-only filesystem image. Unlike traditional packages, it is mounted rather than unpacked on disk, preventing accidental mutations to the packaged binaries.
- **Safe & Reliable Updates**

   Updates are fully transactional. If a Pi-hole update breaks your network's DNS, you have clear rollback capabilities to safely return to the previous stable state (`snap revert pihole`).
- **Security by Design**

   The snap security model follows a "deny by default" principle. Pi-hole runs in an isolated AppArmor sandbox, with system access mediated through pre-defined interfaces explicitly controlled by the administrator.
- **Long-Term Maintainability**

   Snapping Pi-hole decouples it from your underlying OS library versions, effectively solving dependency conflicts "forever in the future" and keeping your host operating system clean.
- **Built-in Data Protection**

   Snaps include a native backup and restore mechanism (`snap save pihole`). Pre-refresh hooks also automatically back up your Pi-hole configuration and blocklists to ensure your user state is perfectly preserved during updates or rollbacks.
