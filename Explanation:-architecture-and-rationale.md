
<details>
<summary>&ensp;TABLE OF CONTENTS<br><sup>&emsp;&ensp;&thinsp;&thinsp;CLICK TO EXPAND</sup><br></summary>

- **[Why a snap?](#why-a-snap)**<br><sub>Benefits of immutability and easy rollbacks</sub><br>
- **[Architecture](#architecture)**<br><sub>Confinement paths and logical component flow</sub><br>
- **[Remaining work and out of scope](#remaining-work-and-out-of-scope)**<br><sub>Planned enhancements and exclusions</sub><br>

</details>

---


<a name="why-a-snap"></a>
## Why a snap?

The official upstream Pi-hole install path is `curl … | bash`. While convenient, this script mutates the host machine extensively: it adds new users, edits `/etc/resolv.conf`, drops files all over `/etc` and `/opt`, installs a long list of distro-level package dependencies, and configures raw `systemd` units. Uninstalling it reliably is notoriously hard, upgrades occasionally break, and the blast radius if anything in the script misbehaves is the whole system.

A [snap](https://snapcraft.io/store) fixes most of that:

- **Atomic install and rollback**

   Installing and rolling back the snap require only a single command each. If an update breaks your DNS, rolling back takes seconds.
- **Confined runtime**

   Pi-hole only sees its own data directories and the network. It strictly cannot write to your host's `/etc/resolv.conf` behind your back. For a detailed breakdown of the confinement mechanics, see the security model's [Strict Confinement](Explanation:-security-model#strict-confinement).
- **Confined vulnerability mitigation**

   Even if a bundled library contains an unpatched upstream vulnerability, strict [snap confinement](https://snapcraft.io/docs/snap-confinement) reduces the blast radius. The daemon operates inside an isolated sandbox with restricted filesystem and process privileges, so many conventional host-compromise paths are blocked. This is not a blanket safety claim: availability bugs, DNS correctness bugs, and bugs reachable from apps holding host-reaching interfaces can still carry residual risk. For more on how these are tracked, see [Vulnerabilities as confined mitigation](Explanation:-security-model#vulnerabilities-as-confined-mitigation).
- **Auditable interfaces**

   Privileges (like port binding, DHCP network control, and firewall control) are explicit `plugs` that the operator explicitly connects, not implicit side effects of an install script.
- **Safe Installation (No Auto-Start)**

   The upstream Pi-hole script interactively disables host services (like the `systemd-resolved` local DNS resolver service or `dnsmasq`) to free up port 53. Because a strictly confined snap cannot safely modify the host OS to stop these services, the snap daemon is explicitly configured with `install-mode: disable`. This forces the network operator to gracefully disable conflicting services and manually start the daemon (`sudo snap start --enable pihole-by-rajannpatel.pihole-ftl`), guaranteeing the DNS server never enters a crash-loop out-of-the-box due to an `EADDRINUSE` port collision.

<a name="architecture"></a>
## Architecture

Pi-hole v6 collapsed its old multi-process architecture (FTL + lighttpd + PHP + cron) into a single, unified binary: `pihole-FTL`. This binary now serves DNS, DHCP, the HTTP API, and the embedded web admin UI. That single-binary design is precisely what makes a strictly-confined snap realistic and stable.

The snap consists of four build parts defined in `snapcraft.yaml`:

1. **`ftl`**
   
   Clones the `pi-hole/FTL` repository and builds the DNS daemon natively using CMake.
2. **`pi_hole`**
   
   Pulls the `pi-hole/pi-hole` repository (the `pihole` CLI and supporting bash scripts) and stages it under `/opt/pihole`. Source-level patches applied during the build adapt internal commands for strict confinement, swapping out host-level daemon/service commands (`service`/`systemctl`), redirecting PID files to writable directories, neutralizing unauthorized `chown` calls, and replacing local git version reads with generated version metadata.
3. **`web`**
   
   Pulls the `pi-hole/web` repository into `$SNAP/var/www/html/admin`, which is then served by FTL's embedded CivetWeb server instance.
4. **`wrappers`**
   
   Copies the custom launcher scripts (`launcher-ftl` and `launcher-pihole`) into the snap.

### Path remapping

Most path compatibility is handled by snapd via a [`layout:`](https://snapcraft.io/docs/snap-layouts) block in `snapcraft.yaml`. This block bind-mounts upstream-hardcoded paths (like `/etc/pihole`) onto writable directories within the snap's mount namespace (`$SNAP_DATA/etc/pihole`). That keeps the C code and bash scripts using their original filesystem paths for configuration, logs, web assets, helper scripts, and repository templates.

Layouts are not the whole adaptation story. Upstream still needs targeted source patches for behavior that cannot be fixed with mount points alone, including PID paths under `/run`, daemon control through `service`/`systemctl`, missing host users, dnsmasq privilege-dropping assumptions, and mbedTLS 3.x API changes. Maintainers should treat the layout block and the patch set as complementary parts of the confinement port.

One important layout edge case is `/usr/local/bin/pihole`. FTL's embedded web API invokes that hardcoded path for dashboard-triggered gravity updates. The snap maps it with `bind-file` rather than `symlink` because `/usr/local` is blocked by snapd's default [AppArmor policy](https://snapcraft.io/docs/explanation/security/security-policies); `bind-file` causes snapd to generate the needed read/execute rules for the mapped launcher.

### The `launcher-ftl` wrapper

Before executing the daemon, the `launcher-ftl` script performs two critical runtime tasks:
1. **Configuration Seeding**

   On first start it seeds a default `pihole.toml` into the data directory with upstream DNS servers already configured, so FTL can resolve adlist domains during the initial Gravity sync. On a fresh install it also seeds the default Steven Black blocklist and builds Gravity once FTL is answering queries.
2. **Configuration Sync**

   It runs `config-sync` to push the contents of `pihole.toml` back into the `snapctl` property store, keeping `pihole.toml` the single source of truth (see [Native snap configuration](Reference:-native-configuration#native-snap-configuration)).

The launcher does **not** pre-flight port 53. If the port is occupied FTL logs a clear `EADDRINUSE` error visible via `snap logs`; the `pihole snap-check` diagnostic separately reports `systemd-resolved` stub-listener conflicts and prints a copy-pasteable fix.

<a name="remaining-work-and-out-of-scope"></a>
## Remaining work and out of scope

The following items are officially out of scope for this snap package:
- **The Pi-hole installer script itself**

   This snap is an alternative to the script, not a wrapper around it.
- **HTTPS for the admin UI**

   [Use a reverse proxy like Caddy](How-to:-SSL-for-web-interface-using-Caddy) or nginx on the host. While FTL's embedded server handles HTTPS in v6, managing certificates directly inside a strictly confined snap introduces friction that is ultimately not worth it.

**Remaining project milestones**
- [ ] **Republish pihole-by-rajannpatel to pihole in [snapcraft.io](https://snapcraft.io/), once the name dispute is resolved**
- [ ] **End-to-end LAN verification.** Run the snap against a [Ubuntu LTS](https://ubuntu.com/) and [Ubuntu Core](https://ubuntu.com/core) on a populated network for a week before flipping the `snapcraft.yaml` grade to `stable`.
- [ ] **Subcommand verification by execution.** Extend the CI smoke test to execute every single `pihole` subcommand and verify its output. Only a subset of commands have been included today.
