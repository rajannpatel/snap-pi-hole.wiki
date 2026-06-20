This page explains the security model of the Pi-hole snap. It focuses on strict confinement, kernel policy, snap interfaces, immutable packaging, and vulnerability handling.

<details>
<summary>&ensp;TABLE OF CONTENTS<br><sup>&emsp;&ensp;&thinsp;&thinsp;CLICK TO EXPAND</sup><br></summary>

- **[Use strict confinement](#use-strict-confinement)**<br><sub>Limit host access by default</sub><br>
- **[Apply kernel policy](#apply-kernel-policy)**<br><sub>Use AppArmor and seccomp controls</sub><br>
- **[Grant access through interfaces](#grant-access-through-interfaces)**<br><sub>Expose host resources explicitly</sub><br>
- **[Protect packaged files](#protect-packaged-files)**<br><sub>Use a read-only SquashFS payload</sub><br>
- **[Handle vulnerability findings](#handle-vulnerability-findings)**<br><sub>Assess sandbox reachability and update paths</sub><br>

</details>

---

<a name="use-strict-confinement"></a>

## Use strict confinement

The Pi-hole snap uses snapd's `strict` confinement model. Under this model, the application is denied host access by default and receives only the permissions declared by its snap interfaces.

This differs from a traditional host installation. A host package or installer script can write directly to system paths, manage services, and change resolver configuration. The snap package keeps Pi-hole inside a mount namespace with explicit writable locations and a generated security profile.

Strict confinement does not make Pi-hole risk-free. It reduces the impact of many host compromise paths, but DNS availability, DNS correctness, resource exhaustion, and host-reaching interface permissions remain relevant security concerns.

---

<a name="apply-kernel-policy"></a>

## Apply kernel policy

Snapd generates AppArmor and seccomp policy for the snap. These controls are applied by the kernel when the daemon and CLI commands run.

AppArmor controls file access, process interaction, and many resource boundaries. Without a declared interface or a snap-managed data path, the Pi-hole snap cannot read or write arbitrary host files. For example, persistent Pi-hole configuration belongs under `/var/snap/pihole-by-rajannpatel/`, not under the host's global `/etc` tree.

Seccomp limits the system calls available to confined processes. This reduces the set of kernel operations available to exploit chains and keeps the runtime closer to the permissions required by the DNS and web service.

Some denials can be benign. System utilities sometimes probe optional kernel or filesystem paths and then fall back to less privileged behavior. CI smoke tests distinguish expected denials from unexpected access attempts so confinement regressions remain visible.

---

<a name="grant-access-through-interfaces"></a>

## Grant access through interfaces

Snap interfaces define the host resources the Pi-hole snap can use. Each interface represents a specific class of access, such as outbound networking, binding to network ports, observing sockets, or controlling network state for DHCP.

Core DNS and web operation use routine networking interfaces:

- `network`

   Allows outbound network access, including forwarding DNS queries to upstream resolvers.

- `network-bind`

   Allows FTL to listen for inbound DNS and web traffic.

- `network-observe`

   Allows diagnostics and status commands to inspect network interfaces, routes, and sockets.

Some interfaces are optional and should match the deployment role:

- `system-observe`, `hardware-observe`, and `mount-observe`

   Support host telemetry and diagnostic views.

- `time-control` and `process-control`

   Permit broader host operations for time handling and process scheduling.

- `network-control` and `firewall-control`

   Support DHCP server mode and should be connected only when Pi-hole provides leases.

Store auto-connection policy and local `--dangerous` installs can produce different interface states. Operational guides therefore ask administrators to verify real connections before enabling features.

---

<a name="protect-packaged-files"></a>

## Protect packaged files

Snap packages are mounted as compressed SquashFS images. The active application payload under `/snap/pihole-by-rajannpatel/current/` is read-only, including binaries, scripts, and web assets.

Writable state is separated from packaged files. Configuration, databases, and logs are stored under `/var/snap/pihole-by-rajannpatel/`. This separation supports transactional updates: a refresh replaces the mounted package revision without partially overwriting application files.

The read-only payload also changes the threat model for local tampering. An attacker with access only to the snap's normal writable state cannot modify the packaged `pihole-FTL` binary in place. Runtime state still needs normal operational protection because configuration and databases remain writable by the service.

---

<a name="handle-vulnerability-findings"></a>

## Handle vulnerability findings

The project generates Software Bill of Materials artifacts and scans them for known vulnerabilities. Findings are evaluated against the actual snap runtime boundary, including AppArmor policy, seccomp policy, read-only packaging, and connected interfaces.

A vulnerability can be considered mitigated by confinement only when the affected code path is contained by the snap's runtime boundary. Findings that affect DNS availability, cache correctness, exposed network parsers, or apps with host-reaching interfaces remain residual risks even when the package is strictly confined.

When an Ubuntu Security Notice or upstream fix is available for a staged dependency, the fix still needs a new snap revision. The updated revision must be built, scanned, published, and refreshed onto installed systems before users receive it.

For artifact details and VEX output, see [SBOM and VEX artifacts](./Reference:-SBOM-and-VEX-artifacts). For the broader generation pipeline, see [Software Bill of Materials](./Explanation:-software-bill-of-materials).
