This page explains why the Pi-hole snap exists, how its main components fit together, and which responsibilities remain outside the snap package.

<details>
<summary>&ensp;TABLE OF CONTENTS<br><sup>&emsp;&ensp;&thinsp;&thinsp;CLICK TO EXPAND</sup><br></summary>

- **[Why package Pi-hole as a snap?](#why-package-pi-hole-as-a-snap)**<br><sub>Confinement, updates, and host isolation</sub><br>
- **[Package the Pi-hole components](#package-the-pi-hole-components)**<br><sub>FTL, web assets, CLI scripts, and wrappers</sub><br>
- **[Adapt upstream paths](#adapt-upstream-paths)**<br><sub>Layouts, writable data, and wrapper behavior</sub><br>
- **[Define project boundaries](#define-project-boundaries)**<br><sub>Responsibilities kept outside the snap</sub><br>

</details>

---

<a name="why-package-pi-hole-as-a-snap"></a>

## Why package Pi-hole as a snap?

The upstream Pi-hole installer modifies the host operating system directly. It installs distribution packages, creates users, configures services, writes under `/etc` and `/opt`, and may change resolver behavior. Those changes are appropriate for a traditional host installation, but they make rollback, confinement, and clean removal harder to reason about.

The snap package narrows that responsibility boundary. Snapd mounts the application payload as a read-only filesystem, stores writable state under `/var/snap/pihole-by-rajannpatel/`, and grants host access through declared interfaces. This makes the Pi-hole runtime easier to audit because the package cannot silently rewrite arbitrary host paths such as `/etc/resolv.conf`.

The snap also uses snapd's transactional update model. A revision is mounted atomically, and snapd can revert to the previous revision if refresh validation fails. For DNS infrastructure, this matters because partial upgrades can interrupt name resolution for every client that depends on the service.

Port ownership remains a host-level concern. A strictly confined snap cannot safely stop host services such as `systemd-resolved` or `dnsmasq` to free port `53`. For that reason, the Pi-hole daemon is installed disabled and starts only after the operator resolves local port conflicts. See [Install on Linux](./How-to:-install-on-Linux) for the operational flow.

---

<a name="package-the-pi-hole-components"></a>

## Package the Pi-hole components

Pi-hole version 6 consolidated the DNS resolver, DHCP service, HTTP API, and embedded web interface into `pihole-FTL`. That single-process architecture makes strict snap confinement practical because the package does not need to coordinate a separate web server, PHP runtime, and cron service.

The snap is built from four logical parts:

- `ftl`

   Builds the `pihole-FTL` daemon from upstream source.

- `pi_hole`

   Stages the upstream Pi-hole CLI scripts under `/opt/pihole` and applies confinement-specific adaptations.

- `web`

   Stages the web administration assets under `$SNAP/var/www/html/admin`.

- `wrappers`

   Provides launchers that set the confined runtime environment before calling FTL or the Pi-hole CLI.

The runtime shape is therefore close to upstream Pi-hole, but the execution boundary is different. The daemon and CLI run in a snap mount namespace with paths and permissions controlled by snapd.

---

<a name="adapt-upstream-paths"></a>

## Adapt upstream paths

Upstream Pi-hole components expect traditional host paths such as `/etc/pihole`, `/var/log/pihole`, and `/usr/local/bin/pihole`. The snap preserves those paths inside the confined namespace by using snapd layouts and wrapper scripts.

The most important mapping is `/etc/pihole`. Inside the snap, this path remains visible to FTL and the CLI. On the host, snapd redirects it to `$SNAP_DATA/etc/pihole`, which resolves under `/var/snap/pihole-by-rajannpatel/current/etc/pihole/`. This allows upstream code to keep its expected path while keeping persistent configuration in snap-managed storage.

The web dashboard has a specific edge case. FTL can invoke `/usr/local/bin/pihole` for dashboard-triggered actions such as gravity updates. The snap maps that path to the confined `launcher-pihole` wrapper. A `bind-file` layout is used because snapd can generate the AppArmor permissions needed for execution at that path.

The `launcher-ftl` wrapper seeds required runtime files on first start and synchronizes `pihole.toml` with snap configuration state. It does not replace host networking checks. If port `53` is occupied, FTL reports the binding error and the diagnostic commands report the host conflict.

For detailed build-time adaptation mechanics, see [Build-time scripting and patches](./Explanation:-build-time-scripting-and-patches). For runtime CLI behavior, see [CLI wrapper commands](./Reference:-CLI-wrapper-commands).

---

<a name="define-project-boundaries"></a>

## Define project boundaries

The snap is an alternative Pi-hole packaging format, not a wrapper around the upstream installer script. It does not run the upstream installer inside confinement, and it does not attempt to manage every host service that can affect DNS traffic.

HTTPS certificate management is also kept outside the Pi-hole snap. FTL can serve HTTPS upstream, but certificate lifecycle management is better handled by a reverse proxy in this package model. See [SSL for web interface using Caddy](./How-to:-SSL-for-web-interface-using-Caddy) for the supported workflow.

Recursive DNS resolvers such as Unbound remain separate companion services. That separation preserves independent update lifecycles and avoids combining multiple network daemons under one snap confinement profile. See [Why Unbound is not bundled](./Explanation:-why-Unbound-is-not-bundled) for the rationale.
