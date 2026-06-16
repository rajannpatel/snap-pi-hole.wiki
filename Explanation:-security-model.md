This page outlines the strict security architecture of the [Pi-hole snap](https://snapcraft.io/pihole-by-rajannpatel), detailing how [AppArmor and seccomp](https://snapcraft.io/docs/explanation/security/security-policies), and [interface plugs](https://snapcraft.io/docs/supported-interfaces) isolate the daemon from your host OS.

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
Unlike traditional `apt` installations or Docker containers running with `--net=host` and `--privileged`, the Pi-hole [snap](https://snapcraft.io/store) runs under [`strict` confinement](https://snapcraft.io/docs/snap-confinement). This means host access is denied by default and must be granted through explicit snap interfaces. For the operational design and comparisons to standard host mutations, see [why a snap](Explanation:-architecture-and-rationale#why-a-snap).

### General merits of a snap package

Confinement and containerization in snapd offer several distinct security and management merits:

* **Security by design**

   Snaps run in a sandboxed environment, and system access is denied by default. The application is strictly [confined](https://snapcraft.io/docs/snap-confinement), and has granular access only to the areas of the system that are essential for its function, through pre-defined snap interfaces. For example, Canonical's own Livepatch snap application is strictly confined in this manner.

* **Tamper-proof and immutable**

   Snap packages are tamper-proof, GPG-signed, compressed, and read-only filesystems. 

* **Safe self-updating**

   The self-updating functionality is clever enough to roll back to the previous version if the upgrade fails. 

* **Granular administrative control**

   After installing a snap, the root user can optionally grant additional system access the software may require through pre-defined snap [interfaces](https://snapcraft.io/docs/interface-management) by running a single command. Snaps can also be pinned to a revision on a per-machine basis with one command. Both [Landscape](https://ubuntu.com/landscape) and the Enterprise [Brand Store](https://ubuntu.com/core/services/brand-store) can independently provide granular control over this self-updating functionality.

* **Industry adoption**

   Forward-thinking software publishers have made their applications available as snap packages. Notable software titles like Microsoft's PowerShell, HashiCorp Vault and Terraform, Docker, and Google, AWS, and Azure SDKs are installable as snap packages.

### Vulnerabilities as confined mitigation

Under strict confinement, vulnerability management has a narrower blast radius. Unresolved or unpatched upstream vulnerabilities (for which no official Ubuntu Security Notice (USN) or library patch is currently available) are assessed as **confined mitigation** only when the affected code is contained by the snap's real runtime boundary. The sandbox restricts process capabilities and host interactions, but it does not make every finding harmless. Availability issues, DNS cache/correctness issues, data growth, and vulnerabilities reachable from apps holding host-reaching interfaces can still be residual risk and are tracked separately in the vulnerability report.

<a name="apparmor-and-seccomp"></a>
## AppArmor and seccomp
When the snap is installed, [`snapd`](https://snapcraft.io/docs/tutorials/install-the-daemon) automatically generates a bespoke [AppArmor profile and seccomp system-call filter](https://snapcraft.io/docs/explanation/security/security-policies) specifically for Pi-hole.
- **AppArmor**

   Denies read/write access outside the paths and interfaces granted to the snap. The snap can write its own data under `/var/snap/pihole-by-rajannpatel/`, and interface connections may permit specific host observations or controls. Without an interface granting host filesystem access, a compromised daemon cannot read arbitrary host files such as `/etc/shadow`.
- **Seccomp**

   Drops potentially dangerous kernel system calls (like `ptrace` or raw socket creation beyond what is explicitly permitted by the `network` plug), neutralizing many exploit chains before they reach the kernel.

### CI/CD smoke test validation & benign exceptions

To prevent regression, the automated CI/CD pipeline runs a zero-tolerance smoke test validating that no unexpected AppArmor security denials (`apparmor="DENIED"`) are generated by the snap during deployment. However, a small list of known benign denials, triggered by system commands gracefully probing optional resources or by the host’s read-only `snapd` packaging supervisor itself, are filtered out using precise, targeted regular expressions to avoid false alarms:

* **Supervisor cgroup and namespace probes (`snap-exec` and `snapctl`)**

   On newer distributions (such as Ubuntu 26.04 LTS) and cgroups v2-enabled kernels, the internal `snapd` bootstrap launchers and systemd service unit wrappers query cgroup limits (`/sys/fs/cgroup/.../cpu.max` under both `.scope` and `.service` slices) and container mount info (`/proc/.../mountinfo`). AppArmor denies these accesses because they are not declared in the application's runtime profile. Since these requests are handled by the host’s read-only supervisor binaries and fail gracefully without affecting payload functions, they are filtered out. To prevent security blind spots, the filters strictly match only these specific files when requested by the `snap-exec` or `snapctl` commands.

* **Standard DAC permission fallbacks (`dac_read_search`, `dac_override`)**

   Requested broadly by shell interpreters (`bash`) and common Unix core utilities during startup or directory scanning before they gracefully drop back to standard permissions.

* **Socket and network queue diagnostics (`net_admin`)**

   Requested by the staged socket statistics utility (`ss`) during internal port-binding health checks. When `net_admin` is denied, `ss` successfully falls back to standard unprivileged socket polling.

* **Library configuration probes (`/etc/ldap/ldap.conf`)**

   Probed by `curl` on startup during plugin discovery, even when making standard HTTPS queries. If denied, `curl` continues normally.


<a name="interface-plugs"></a>
## Interface plugs
To function, the Pi-hole snap requests specific "plugs" to punch auditable holes through the AppArmor sandbox. Some interfaces are routine networking permissions, while others are broad host-reaching permissions that should be connected only for the features that need them. Store auto-connection policy can differ from local `--dangerous` installs, so operators and maintainers should verify real state with `snap connections pihole-by-rajannpatel`.

| Plug | Purpose | Connection guidance |
|------|---------|---------------------|
| [`network`](https://snapcraft.io/docs/network-interface) | Allows outbound connections and normal network access. | Core DNS and web functionality. |
| [`network-bind`](https://snapcraft.io/docs/network-bind-interface) | Allows binding to host interfaces for inbound DNS and web traffic. | Core DNS and web functionality. |
| [`network-observe`](https://snapcraft.io/docs/network-observe-interface) | Allows observing network interfaces, routes, and sockets. | Required for diagnostics and fuller network/client views. |
| [`system-observe`](https://snapcraft.io/docs/system-observe-interface) | Allows reading system-level status such as memory/CPU data and `dmesg` for diagnostics. | Optional diagnostics/dashboard feature. |
| [`hardware-observe`](https://snapcraft.io/docs/hardware-observe-interface) | Allows reading hardware and sensor information. | Optional dashboard/diagnostic feature. |
| [`mount-observe`](https://snapcraft.io/docs/mount-observe-interface) | Allows observing mount and disk usage information. | Optional dashboard/diagnostic feature. |
| [`shared-memory`](https://snapcraft.io/docs/shared-memory-interface) | Gives FTL a private `/dev/shm` namespace for lock files and shared-memory state. | Declared as `private: true`; should not be treated as broad host shared-memory write access. |
| [`time-control`](https://snapcraft.io/docs/time-control-interface) | Allows FTL's NTP-related functionality to manage host time. | Broad host-reaching permission; connect only when that feature is required. |
| [`process-control`](https://snapcraft.io/docs/process-control-interface) | Allows process-control operations such as scheduler/priority changes. | Broad host-reaching permission; connect only when operationally justified. |
| [`network-control`](https://snapcraft.io/docs/network-control-interface) | Allows host network configuration operations. | DHCP server mode only. |
| [`firewall-control`](https://snapcraft.io/docs/firewall-control-interface) | Allows host firewall rule management. | DHCP server mode only. |

### Application-level plug assignment

Interface connections are established at the snap level, but permissions must be explicitly passed down to individual snap applications (commands) that need them. 
To support diagnostic and status tools (like `pihole status`, `pihole snap-check`, and `pihole snap-debug`), the `network-observe` and `system-observe` plugs are declared on both the service daemon and these specific CLI apps. This permits tools like `ss` (part of the staged `iproute2` package) to open Netlink routing sockets (`AF_NETLINK`/`NETLINK_ROUTE`) and read system logs without sandbox policy violations.

The disconnection of these plugs has direct operational consequences for both the administrative dashboard and diagnostic tools:

* **Client MAC and Vendor Discovery**

   The `pihole-FTL` daemon continuously monitors the local network's ARP cache (by reading `/proc/net/arp` and utilizing Netlink sockets) to map client IP addresses to their corresponding hardware MAC addresses and vendor names. Without the `network-observe` plug connected, `pihole-FTL` is denied access to this mapping. As a result, the Network tab in the Pi-hole Admin Console will not fully populate, and you will be unable to group, filter, or identify clients by their MAC addresses.

* **Diagnostic Port and Socket Verification**

   Diagnostic commands bundled with the snap (including `pihole status`, `pihole snap-check`, and `pihole snap-debug`) query active network socket states by scanning `/proc/net/tcp` and `/proc/net/udp` to verify whether DNS (port 53) or HTTP (ports 80/8123) services are properly bound and listening. If `network-observe` is not connected, the kernel's AppArmor confinement will immediately block these socket scans and trigger security denials, causing the diagnostic commands to report failures or abort.


<a name="read-only-squashfs"></a>
## Read-only SquashFS
The Pi-hole binaries and runtime scripts are shipped as a compressed `.squashfs` image. This image is mounted **read-only** by the kernel. 
Even as the root user, it is physically impossible to modify the `pihole-FTL` binary or inject malware into the application code on disk. The only writable locations are the specific data directories mapped to `/var/snap/pihole-by-rajannpatel/common/` (for logs) and `/var/snap/pihole-by-rajannpatel/current/` (for databases and config).

<a name="vulnerability-scanning-and-updates"></a>
## Vulnerability scanning and updates
To maintain a secure and auditable packaging pipeline, the Pi-hole snap generates SBOMs, runs vulnerability scans for the GitHub-built artifacts, and publishes the results to the live [Vulnerability Report](https://rajannpatel.github.io/snap-pi-hole/vulnerabilities/).

- **Automatic Security Updates at Compile Time**
   
   During compilation, staged packages are resolved from Ubuntu package archives for the selected `core26` build environment, with `ua-services: [esm-apps]` enabling Ubuntu Pro/ESM application packages where configured in the build environment. This is a build-time supply-chain control; it is not runtime package management inside the installed snap.

- **Comprehensive Vulnerability Tracking**
   
   Vulnerability tracking is performed by running Google's `osv-scanner` on the generated Software Bill of Materials (SBOM) for the GitHub-built artifacts. The reporting system runs a custom Python utility that performs a detailed **Confinement Mitigation Analysis** for each CVE:
   
   - **Software Bill of Materials (SBOM)**
     
     The main CI workflow builds CycloneDX SBOMs for the GitHub-built `amd64` and `arm64` artifacts using `syft` and enriches them. Launchpad builds for `armhf`, `ppc64el`, `riscv64`, and `s390x` also emit SBOM artifacts, but the main OSV gate is intentionally scoped to the GitHub-built SBOMs.
   - **OSV-Scanner**
     
     The SBOMs are scanned against the Open Source Vulnerability (OSV) database. Known vulnerability matches are treated as reportable warnings; scanner execution failures fail the job.
   - **AI-Assisted Confinement Auditing**
     
     The scanner's results are analyzed by a Python utility that can use configured LLM providers, currently Gemini and GitHub Models, with cached or fallback confinement explanations when credentials are unavailable. To keep the analysis grounded, the prompt includes verifiable facts about the build toolchain, target architectures, base OS, and the exact snap interfaces declared in `snapcraft.yaml`. The utility also scans the snap's custom hooks, patches, and wrapper scripts for direct call sites of affected packages.
   - **CycloneDX 1.5 VEX Export**
     
     The confinement justifications are compiled into machine-readable CycloneDX 1.5 VEX (Vulnerability Exploitability eXchange) documents for scanned channel/architecture pairs (`vex-<channel>-<arch>.cdx.json`). Using deterministic UUID serial numbers based on the product name, target architecture, and timestamp, the generator writes the exploitability status of each finding to allow automated auditing tools to ingest the results.

- **Confinement and Actionability Policy**
   
   Vulnerabilities are categorised based on the availability of patches and their containment, mapping directly to standardized VEX states:
   
   - **Actionable Vulnerabilities (USN Available)**
     
     Those backed by an official Ubuntu Security Notice (USN). Staged packages are resolved from the Ubuntu archives, including enabled security and ESM sources where configured, at build time. A new snap revision must still be built, scanned, published, and refreshed onto hosts before those fixes reach installed systems.
     * *VEX Mapping*: Marked as `exploitable` with a response of `update`.
   - **Confined Mitigation (No USN Available or Sandbox-Contained)**
     
     Upstream security matches for which no official USN or system library patch is currently available, or matches whose reachable impact is contained by the actual snap app and interfaces involved. For these, the interactive report details the AppArmor, seccomp, read-only SquashFS, and interface-boundary reasons that reduce or contain the risk.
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
