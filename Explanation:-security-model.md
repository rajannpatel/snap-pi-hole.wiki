This page outlines the strict security architecture of the [Pi-hole snap](https://snapcraft.io/pihole-by-rajannpatel), detailing how AppArmor, seccomp filters, and interface plugs isolate the daemon from your host OS.

<details>
<summary>&ensp;TABLE OF CONTENTS<br><sup>&emsp;&ensp;&thinsp;&thinsp;CLICK TO EXPAND</sup><br></summary>

- **[Strict confinement](#strict-confinement)**<br><sub>Security boundaries and isolation</sub><br>
- **[AppArmor and seccomp](#apparmor-and-seccomp)**<br><sub>Kernel-level controls and system calls</sub><br>
- **[Interface plugs](#interface-plugs)**<br><sub>Connecting services to the host os</sub><br>
- **[Read-only SquashFS](#read-only-squashfs)**<br><sub>Immutable filesystem protection</sub><br>
- **[Vulnerability scanning and updates](#vulnerability-scanning-and-updates)**<br><sub>Automated tracking and patching policy</sub><br>

</details>

---

<a name="strict-confinement"></a>
## Strict confinement
Unlike traditional `apt` installations or Docker containers running with `--net=host` and `--privileged`, the Pi-hole [snap](https://snapcraft.io/store) runs under `strict` confinement. This means the daemon has **zero access** to the host filesystem, host processes, or host hardware unless explicitly granted via a plug. For the operational design and comparisons to standard host mutations, see [why a snap](Explanation:-architecture-and-rationale#why-a-snap).

### General merits of a snap package

Confinement and containerization in snapd offer several distinct security and management merits:

* **Security by design**

   Snaps run in a sandboxed environment, and system access is denied by default. The application is strictly confined, and has granular access only to the areas of the system that are essential for its function, through pre-defined snap interfaces. For example, Canonical's own Livepatch snap application is strictly confined in this manner.

* **Tamper-proof and immutable**

   Snap packages are tamper-proof, GPG-signed, compressed, and read-only filesystems. 

* **Safe self-updating**

   The self-updating functionality is clever enough to roll back to the previous version if the upgrade fails. 

* **Granular administrative control**

   After installing a snap, the root user can optionally grant additional system access the software may require through pre-defined snap interfaces by running a single command. Snaps can also be pinned to a revision on a per-machine basis with one command. Both Landscape and the Enterprise Store can independently provide granular control over this self-updating functionality.

* **Industry adoption**

   Forward-thinking software publishers have made their applications available as snap packages. Notable software titles like Microsoft's PowerShell, HashiCorp Vault and Terraform, Docker, and Google, AWS, and Azure SDKs are installable as snap packages.

### Vulnerabilities as confined mitigation

Under strict confinement, vulnerability management is fundamentally safer. Unresolved or unpatched upstream vulnerabilities (for which no official Ubuntu Security Notice (USN) or library patch is currently available) are effectively neutralized. Instead of presenting an immediate threat to the host system, they are treated as a **confined mitigation**: the sandbox restricts process capabilities and host interactions, ensuring that even if a vulnerable component is compromised, the attacker cannot access host resources, execute arbitrary system calls, or escape the sandbox boundary.

<a name="apparmor-and-seccomp"></a>
## AppArmor and seccomp
When the snap is installed, `snapd` automatically generates a bespoke AppArmor profile and a seccomp system-call filter specifically for Pi-hole.
- **AppArmor**

   Denies read/write access to everything outside of `/var/snap/pihole-by-rajannpatel/`. If Pi-hole is compromised, the attacker cannot read `/etc/shadow` or pivot to the host OS.
- **Seccomp**

   Drops potentially dangerous kernel system calls (like `ptrace` or raw socket creation beyond what is explicitly permitted by the `network` plug), neutralizing many exploit chains before they reach the kernel.

<a name="interface-plugs"></a>
## Interface plugs
To function, the Pi-hole snap requests specific "plugs" to punch tiny, auditable holes through the AppArmor sandbox. These are divided into two main categories:
1. **Auto-Connected Plugs (System Managed)**

   These are connected automatically by `snapd` upon installation. The system administrator does not need to run manual connection commands.
2. **Manual Plugs (Operator Managed)**

   These remain disconnected by default. The administrator must explicitly issue `snap connect` commands to grant these permissions depending on which features are desired.

| Plug | Purpose | Auto-Connected? |
|------|---------|-----------------|
| `network` | Allows binding to loopback and establishing outbound connections (upstream DNS). | Yes |
| `network-bind` | Allows binding to physical host network interfaces to listen for inbound port 53/80 traffic. | Yes |
| `network-observe` | Allows Pi-hole to observe system network interfaces, routing tables, and query socket info (critical for diagnostics). | Yes |
| `system-observe` | Allows the Pi-hole dashboard to read total system memory/CPU stats, and allows the diagnostic tool to read `dmesg`. | No |
| `hardware-observe` | Allows the Pi-hole dashboard to read CPU metrics and hardware temperature sensors. | No |
| `mount-observe` | Allows the Pi-hole dashboard to display accurate disk space usage for the root filesystem. | No |
| `time-control` | Allows Pi-hole's embedded NTP client to actively manage and sync the host's system clock (critical for DNSSEC). | No |
| `process-control` | Allows the FTL daemon to set its own scheduler priority to `-10` for faster DNS resolution under high load. | No |
| `network-control` | Required only if enabling Pi-hole's DHCP server. Allows configuring network routes and IPs. | No |
| `firewall-control` | Required only if enabling Pi-hole's DHCP server. Allows configuring iptables/nftables for DHCP. | No |

### Application-level plug assignment

Interface connections are established at the snap level, but permissions must be explicitly passed down to individual snap applications (commands) that need them. 
To support diagnostic and status tools (like `pihole status`, `pihole snap-check`, and `pihole snap-debug`), the `network-observe` and `system-observe` plugs are declared on both the service daemon and these specific CLI apps. This permits tools like `ss` (part of the staged `iproute2` package) to open Netlink routing sockets (`AF_NETLINK`/`NETLINK_ROUTE`) and read system logs without sandbox policy violations.

The disconnection of these plugs has direct operational consequences for both the administrative dashboard and diagnostic tools:

* **Client MAC and Vendor Discovery**

   The `pihole-FTL` daemon continuously monitors the local network's ARP cache (by reading `/proc/net/arp` and utilizing Netlink sockets) to map client IP addresses to their corresponding hardware MAC addresses and vendor names. Without the `network-observe` plug connected, `pihole-FTL` is denied access to this mapping. As a result, the Network tab in the Pi-hole Admin Console will not fully populate, and you will be unable to group, filter, or identify clients by their MAC addresses.

* **Diagnostic Port and Socket Verification**

   Diagnostic commands bundled with the snap—including `pihole status`, `pihole snap-check`, and `pihole snap-debug`—query active network socket states by scanning `/proc/net/tcp` and `/proc/net/udp` to verify whether DNS (port 53) or HTTP (ports 80/8123) services are properly bound and listening. If `network-observe` is not connected, the kernel's AppArmor confinement will immediately block these socket scans and trigger security denials, causing the diagnostic commands to report failures or abort.


<a name="read-only-squashfs"></a>
## Read-only SquashFS
The Pi-hole binaries and runtime scripts are shipped as a compressed `.squashfs` image. This image is mounted **read-only** by the kernel. 
Even as the root user, it is physically impossible to modify the `pihole-FTL` binary or inject malware into the application code on disk. The only writable locations are the specific data directories mapped to `/var/snap/pihole-by-rajannpatel/common/` (for logs) and `/var/snap/pihole-by-rajannpatel/current/` (for databases and config).

<a name="vulnerability-scanning-and-updates"></a>
## Vulnerability scanning and updates
To maintain a secure and auditable packaging pipeline, the Pi-hole snap enforces automated security updates and runs continuous vulnerability scans on every build, publishing the results to the live [Vulnerability Report](https://rajannpatel.github.io/snap-pi-hole/vulnerabilities/).

- **Automatic Security Updates at Compile Time**
   
   During the compilation of each snap revision, the build system automatically pulls the latest security patches from the Ubuntu security archives. This ensures that all underlying staged libraries are kept up-to-date at the time of release.

- **Comprehensive Vulnerability Tracking**
   
   Vulnerability tracking is performed by running Google's `osv-scanner` on the generated Software Bill of Materials (SBOM) for each release. The reporting system runs a custom Python utility that performs a detailed **Confinement Mitigation Analysis** for each CVE:
   
   - **Software Bill of Materials (SBOM)**
     
     Every release builds CycloneDX SBOMs for the `amd64` and `arm64` architectures using `syft` and enriches them.
   - **OSV-Scanner**
     
     The SBOM is scanned against the Open Source Vulnerability (OSV) database.
   - **AI-Assisted Confinement Auditing**
     
     The scanner's results are analyzed by a Python utility that requests an audit from a Gemini model (via GitHub Models). To ensure the analysis is accurate and grounded, the model is provided with verifiable facts about the build toolchain (GCC compilation, target architectures, base OS) and the exact snap interfaces (plugs) declared in the `snapcraft.yaml` configuration. The utility also scans the snap's custom hooks, patches, and wrapper scripts for any direct call sites of the affected packages, giving the model concrete usage context.
   - **CycloneDX 1.5 VEX Export**
     
     The confinement justifications are compiled into a machine-readable CycloneDX 1.5 VEX (Vulnerability Exploitability eXchange) document per architecture (`vex-<arch>.cdx.json`). Using deterministic UUID serial numbers based on the product name, target architecture, and timestamp, the generator writes the exploitability status of each finding to allow automated auditing tools to ingest the results.

- **Confinement and Actionability Policy**
   
   Vulnerabilities are categorised based on the availability of patches and their containment, mapping directly to standardized VEX states:
   
   - **Actionable Vulnerabilities (USN Available)**
     
     Those backed by an official Ubuntu Security Notice (USN). Because all available OS security updates are automatically pulled from the Ubuntu security archives and applied at compile time, new snap releases resolve these vulnerabilities. 
     * *VEX Mapping*: Marked as `exploitable` with a response of `update`.
   - **Confined Mitigation (No USN Available or Sandbox-Contained)**
     
     Upstream security matches for which no official USN or system library patch is currently available. While these cannot be patched immediately, **strict snap confinement** mitigates the threat. The daemon is completely sandboxed by custom AppArmor profiles and seccomp filters, and the application filesystem is read-only SquashFS. Even if an unpatched component is compromised, the attacker cannot access the host OS filesystem, invoke arbitrary kernel system calls, or pivot to other system resources. For these, the interactive report details exactly how the snap's confinement mitigates the risk.
     * *VEX Mapping*: Marked as `not_affected` with the canonical justification `protected_at_runtime`, accompanied by the detailed AppArmor/seccomp mitigation case in the description detail.
   - **Residual Risks**
     
     Vulnerabilities that present a real, sandbox-escaping, or availability risk (such as DNS engine crashes, cache poisoning, host disk exhaustion, or abuse of host-reaching interfaces like `network-control`).
     * *VEX Mapping*: Marked as `exploitable` with a response of `update` (if a USN is available) or `can_not_fix` (if no fix exists upstream).
   - **Triage / Lookup Failures**
     
     Any vulnerability with an empty analysis or a failed LLM lookup (e.g. due to API rate limits or transient outages) defaults to a safe fallback.
     * *VEX Mapping*: Marked as `in_triage`. The reporting system never silently claims containment or safety for vulnerabilities without active analysis.

> [!WARNING]
> **Limitations of Automated, AI-Assisted VEX Documents**
> - **Inherent AI Risks & Fail-Safe Bias**: Confinement mitigation claims are evaluated using an LLM. While there is a risk of classification errors, the prompt is explicitly structured with negative constraints to **fail-safe**: when in doubt, or if a component runs inside a daemon holding host-reaching interfaces, the system defaults to marking findings as `exploitable` or `in_triage`. Thus, while false safety claims (`not_affected`) are highly unlikely, users may see conservative false positives.
> - **Context-Bound Scope**: The reachability assessment is bounded by the context supplied to the LLM (e.g. snap wrapper scripts, hooks, and build-time variables). It does not perform deep static analysis of the entire compiled upstream C source code tree of the `pihole-FTL` daemon, relying instead on process interface boundaries to establish safety bounds.
> - **No Human Sign-Off**: Because VEX files are emitted and published automatically during the CI/CD pipeline, they are advisory in nature. They should be used as secondary security context rather than legally-binding or human-verified compliance assertions.
