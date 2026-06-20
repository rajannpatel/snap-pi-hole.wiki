This page explains how the Pi-hole snap fits into the host operating system, how its writable state is mapped, and how DNS traffic reaches the confined daemon.

<details>
<summary>&ensp;TABLE OF CONTENTS<br><sup>&emsp;&ensp;&thinsp;&thinsp;CLICK TO EXPAND</sup><br></summary>

- **[Host integration model](#host-integration-model)**<br><sub>Snapd, confinement, and runtime state</sub><br>
- **[Filesystem layout](#filesystem-layout)**<br><sub>Read-only payload and writable data paths</sub><br>
- **[DNS traffic flow](#dns-traffic-flow)**<br><sub>Client queries, FTL, and upstream resolvers</sub><br>
- **[Deployment topology effects](#deployment-topology-effects)**<br><sub>Host, VM, and container network boundaries</sub><br>

</details>

---

<a name="host-integration-model"></a>

## Host integration model

The Pi-hole snap runs as a confined application managed by snapd. Snapd mounts the read-only application image, creates writable data directories, generates the AppArmor and seccomp policy, and starts the `pihole-FTL` service through systemd.

The host remains responsible for the kernel, physical network interfaces, routing table, firewall, and any services outside the snap. The snap can use host resources only through declared interfaces, such as `network`, `network-bind`, and `network-observe`.

This produces a layered runtime model:

- The host operating system owns hardware, routing, service supervision, and snapd.
- Snapd owns the application mount namespace, confinement profile, and revision lifecycle.
- The Pi-hole snap owns FTL, the web assets, the CLI wrappers, and the snap-managed data paths.

---

<a name="filesystem-layout"></a>

## Filesystem layout

The packaged application files live in a compressed SquashFS image mounted under `/snap/pihole-by-rajannpatel/current/`. This mount is read-only. Binaries, helper scripts, web assets, and default templates are part of that immutable payload.

Runtime state is stored outside the read-only image:

| Host path | Path inside the snap | Purpose |
| --- | --- | --- |
| `/var/snap/pihole-by-rajannpatel/current/etc/pihole/` | `/etc/pihole/` | Persistent configuration and databases such as `pihole.toml` and `gravity.db`. |
| `/var/snap/pihole-by-rajannpatel/common/var/log/pihole/` | `/var/log/pihole/` | Logs shared across snap revisions. |
| `/snap/pihole-by-rajannpatel/current/` | `$SNAP` | Read-only application payload for the active revision. |

The layout preserves paths expected by upstream Pi-hole while keeping writes inside snap-managed storage. This is the main mechanism that allows upstream FTL and CLI code to run without mutating arbitrary host directories.

---

<a name="dns-traffic-flow"></a>

## DNS traffic flow

When a client uses Pi-hole as its DNS server, it sends DNS queries to the IP address of the host, VM, or container that exposes the Pi-hole service. The host network stack routes that traffic to the socket opened by `pihole-FTL`.

FTL evaluates each query against the local gravity database. If the queried domain matches a blocklist entry, FTL returns a blocking response locally. If the query is allowed, FTL forwards it to the configured upstream resolver and returns the upstream answer to the client.

AppArmor policy applies throughout this path. The daemon can bind to DNS ports because the snap declares the `network-bind` interface. Diagnostic tools can inspect sockets and routes only when observation interfaces such as `network-observe` are connected.

---

<a name="deployment-topology-effects"></a>

## Deployment topology effects

The same snap payload runs across direct host, Ubuntu Core, LXD, Multipass, and cloud deployments, but network ownership differs by topology.

On a direct Linux host or Ubuntu Core device, Pi-hole binds directly to the address that clients use. Host services that already use port `53` or port `80` must be reconfigured before FTL can serve traffic.

In an LXD container, Pi-hole binds inside the container. Clients can reach it through the container address, a bridged network, or LXD proxy devices. Proxy devices shift the port conflict back to the LXD host because the host must listen on the exposed ports.

In a Multipass VM or public cloud instance, the VM or instance network boundary controls reachability. Firewall rules, security groups, address stability, and routing determine whether clients can use Pi-hole as their resolver.

See [Deployment environment comparison](./Reference:-deployment-environment-comparison) for a concise comparison of supported runtime targets.
