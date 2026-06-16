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

> [!NOTE]
> Most command examples in this wiki use Bash syntax. On Windows, install
> [Git for Windows](https://git-scm.com/download/win), open Git Bash, and run
> host-side commands there unless a guide explicitly labels a command block as
> `powershell`. Use the Ubuntu WSL terminal for commands that a guide says to
> run inside WSL2.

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

   [[Install using Multipass|How-to:-install-using-Multipass]] for learning and isolated runtime testing.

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

The Pi-hole snap packages the `pihole-FTL` DNS engine, the web admin interface, and all dependencies into a single, immutable filesystem. The snap daemon ([`snapd`](https://snapcraft.io/docs/tutorials/install-the-daemon)) manages the deployment, isolating the application from the host operating system.

### Background services

The snap package defines the primary components of Pi-hole as systemd-managed snap services:

* **`pihole-FTL`**

   Resolves DNS queries and executes domain blocking.
* **Web server**

   Serves the administrative dashboard.

When you install the snap, `snapd` registers these services. The services start automatically on boot and restart upon failure.

### Confinement and interfaces

The Pi-hole snap operates under [strict confinement](https://snapcraft.io/docs/snap-confinement). Host access is denied by default except for snap data directories and permissions granted through connected interfaces. The snap declares [interfaces](https://snapcraft.io/docs/interface-management) (plugs and slots) for necessary system resources; operators should verify the actual connection state with `snap connections pihole-by-rajannpatel` because store installs and local `--dangerous` installs can differ.

* **Expected default networking interfaces**

   - **`network`**

      Allows the snap to function as a network client, forwarding unresolved DNS queries to upstream DNS servers.
   - **`network-bind`**

      Allows the `pihole-FTL` daemon to bind to host network interfaces to listen for inbound DNS and web dashboard traffic.
   - **`network-observe`**

      Required for primary CLI diagnostics. Allows status reporting commands (like `pihole status`) to query network ports and interface state.

* **Feature-specific interface connections**

   - **`system-observe` / `hardware-observe` / `mount-observe`**

      Optional telemetry. Allows the web dashboard to query host memory, CPU load, and disk statistics.
   - **`time-control` / `process-control`**

      Optional performance enhancements. Used for NTP clock syncing (DNSSEC validation) and elevating DNS thread scheduler priority.
   - **`network-control` / `firewall-control`**

      Optional DHCP features. Permits `pihole-FTL` to manage IP leases, broadcast DHCP packets, and set firewall rules.

Because the snap is [strictly confined](https://snapcraft.io/docs/snap-confinement), administrators must resolve host-level port conflicts (such as `systemd-resolved` occupying port 53) before DNS traffic can reach the Pi-hole snap.

### Filesystem layout

The snap daemon mounts the snap (`$SNAP`) as a read-only filesystem. Pi-hole still uses traditional paths inside its mount namespace, but snapd layouts redirect writes to snap-owned data locations on the host.

* **Immutable binaries**

   Executables and default configurations reside in the read-only current snap mount, typically `/snap/pihole-by-rajannpatel/current/` for the published package.
* **Persistent state**

   Writable configuration and state, including `pihole.toml`, `gravity.db`, and `pihole-FTL.db`, reside in `$SNAP_DATA/etc/pihole`, which maps to `/var/snap/pihole-by-rajannpatel/current/etc/pihole/` on the host. Log files under `/var/log/pihole` are [layout](https://snapcraft.io/docs/snap-layouts)-mounted to `$SNAP_COMMON/var/log/pihole`, which maps to `/var/snap/pihole-by-rajannpatel/common/var/log/pihole/`.

### Command-line execution

The snap exposes standard Pi-hole commands to the host system as snap applications. Executing a command such as `pihole -g` (to update the gravity database) invokes a wrapper script. This wrapper routes the command securely into the confined snap environment, ensuring it interacts only with authorized snap data and connected host resources.

### Transactional updates

The [`snapd`](https://snapcraft.io/docs/tutorials/install-the-daemon) service manages [updates](https://snapcraft.io/docs/managing-updates) transactionally in the background. The snap uses refresh hooks, configuration validation, DNS health checks, and [`refresh-mode: endure`](https://snapcraft.io/docs/services-and-daemons) to reduce DNS disruption during refreshes. If the configure hook fails, or DNS validation fails while FTL is active, snapd aborts the refresh and rolls back the revision; transient gravity update failures are warning-only rather than rollback triggers.

<a name="who-is-it-for"></a>
## Who is it for?

* **[Ubuntu LTS (Server/Desktop)](https://ubuntu.com/) and [Ubuntu Core](https://ubuntu.com/core) administrators** (Ubuntu Core relies exclusively on snaps)

   The snap provides a native deployment method for Ubuntu LTS and Ubuntu Core. Because Ubuntu Core relies exclusively on snaps, this package serves as the primary method for running Pi-hole natively on those edge devices.
* **Infrastructure as Code (IaC) engineers**

   Deploying the snap simplifies server provisioning when using cloud-init or other automation tools. It reduces deployment to a single command (`snap install pihole-by-rajannpatel`), avoids interactive prompts, and standardizes filesystem state across instances.
* **Administrators requiring automated maintenance**

   The `snapd` daemon updates the software transactionally in the background, with rollback paths for failed refresh validation. This eliminates the need to manually execute `pihole -up` and reduces OS-level dependency conflicts by shipping the runtime payload inside the snap.
* **Security-focused engineers**

   The snap operates under strict confinement. AppArmor, seccomp, cgroups, read-only SquashFS, and explicit snap interfaces reduce the blast radius of vulnerabilities in the Pi-hole web interface or DNS engine, while still leaving residual risks such as availability bugs or host-reaching interface abuse to be reviewed. The live [Vulnerability Report](https://rajannpatel.github.io/snap-pi-hole/vulnerabilities/) publishes SBOM-backed OSV scan results and confinement analysis for the GitHub-built artifacts covered by the main security gate.

<a name="why-choose-the-pi-hole-snap"></a>
## Why choose the Pi-hole snap?

Snaps provide a comprehensive, multi-layered approach to software distribution that extends from basic application delivery to full system management. The Pi-hole snap leverages these capabilities to provide a superior deployment experience:

- **System Integrity**

   The snap is a tamper-proof, GPG-signed, and compressed read-only filesystem image. Unlike traditional packages, it is mounted rather than unpacked on disk, preventing accidental mutations to the packaged binaries.
- **Safe & Reliable Updates**

   Updates are fully transactional. If a Pi-hole update breaks your network's DNS, you have clear rollback capabilities to safely return to the previous stable state ([`snap revert`](https://snapcraft.io/docs/managing-updates) `pihole-by-rajannpatel`).
- **Security by Design**

   The snap security model follows a "deny by default" principle. Pi-hole runs in an isolated AppArmor sandbox, with system access mediated through pre-defined interfaces explicitly controlled by the administrator. Detected vulnerabilities are continuously audited against these sandbox controls and published in the live [Vulnerability Reports](https://rajannpatel.github.io/snap-pi-hole/vulnerabilities/).
- **Long-Term Maintainability**

   Snapping Pi-hole decouples much of the runtime from the host OS library set. Maintainers still need to rebuild and publish new snap revisions when staged dependencies, the `core26` base, or upstream Pi-hole components require security or compatibility updates.
- **Built-in Data Protection**

   Snaps include a native backup and restore mechanism ([`snap save`](https://snapcraft.io/docs/snapshots) `pihole-by-rajannpatel`). Pre-refresh hooks also back up Pi-hole configuration and blocklists under `$SNAP_COMMON/snapshots/`, excluding large operational query-history data such as `pihole-FTL.db`.
