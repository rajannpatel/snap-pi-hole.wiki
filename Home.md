<details>
<summary>&ensp;TABLE OF CONTENTS<br><sup>&emsp;&ensp;&thinsp;&thinsp;CLICK TO EXPAND</sup><br></summary>

- **[WHAT IS THE PI-HOLE SNAP?](#what-is-the-pi-hole-snap)**
- **[HOW DOES IT WORK?](#how-does-it-work)**
- **[WHO IS IT FOR?](#who-is-it-for)**
- **[WHY CHOOSE THE PI-HOLE SNAP?](#why-choose-the-pi-hole-snap)**

</details>

---

<a name="what-is-the-pi-hole-snap"></a>
## What is the Pi-hole snap?

It is a strictly confined, native [snap](https://snapcraft.io/) package for [Pi-hole](https://pi-hole.net), the network-wide ad-blocking DNS sinkhole. It packages Pi-hole's DNS resolver, DHCP server, and web admin interface into a single, immutable package.

<a name="how-does-it-work"></a>
## How does it work?

It bind-mounts Pi-hole's upstream-hardcoded paths into the snap's secure data directory and intercepts incompatible CLI commands, allowing the standard Pi-hole daemon to run out-of-the-box in strict AppArmor confinement.

<a name="who-is-it-for"></a>
## Who is it for?

It is built for homelab operators, system administrators, and privacy advocates who want a stable, network-wide ad blocker without mutating their host operating system.

<a name="why-choose-the-pi-hole-snap"></a>
## Why choose the Pi-hole snap?

Snaps provide a comprehensive, multi-layered approach to software distribution that extends from basic application delivery to full system management. The Pi-hole snap leverages these capabilities to provide a superior deployment experience:

- **System Integrity**: The snap is a tamper-proof, GPG-signed, and compressed read-only filesystem image. Unlike traditional packages, it is mounted rather than unpacked on disk, preventing accidental mutations to the core binaries.
- **Safe & Reliable Updates**: Updates are fully transactional. If a Pi-hole update breaks your network's DNS, you have clear rollback capabilities to safely return to the previous stable state (`snap revert pihole`).
- **Security by Design**: The snap security model follows a "deny by default" principle. Pi-hole runs in an isolated AppArmor sandbox, with system access mediated through pre-defined interfaces explicitly controlled by the administrator.
- **Long-Term Maintainability**: Snapping Pi-hole decouples it from your underlying OS library versions, effectively solving dependency conflicts "forever in the future" and keeping your host operating system clean.
- **Built-in Data Protection**: Snaps include a native backup and restore mechanism (`snap save pihole`). Pre-refresh hooks also automatically back up your Pi-hole configuration and blocklists to ensure your user state is perfectly preserved during updates or rollbacks.
