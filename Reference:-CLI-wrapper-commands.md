This page outlines the behavior of the `pihole` CLI command provided by the [snap](https://snapcraft.io/store).

<details>
<summary>&ensp;TABLE OF CONTENTS<br><sup>&emsp;&ensp;&thinsp;&thinsp;CLICK TO EXPAND</sup><br></summary>

- **[The Pi-hole CLI wrapper](#the-pi-hole-cli-wrapper)**<br><sub>Wrapper commands and invocation map</sub><br>
- **[Custom setup/repair wizard](#setup-wizard)**<br><sub>Interactive setup wizard deviations</sub><br>
- **[Enterprise diagnostics](#enterprise-diagnostics)**<br><sub>Confinement and runtime debug tools</sub><br>

</details>

---

<a name="the-pi-hole-cli-wrapper"></a>
## The Pi-hole CLI wrapper

The official Pi-hole ecosystem includes a massive `pihole` bash script. Because snaps are confined and immutable, several of these subcommands do not make sense (e.g., you cannot "update" the pi-hole software using its bash script; you must use `snap refresh`). 

The snap provides a wrapper (`snap/local/launcher-pihole`) that intercepts these invalid commands and instructs the user on the correct Snap-native equivalent:

<a name="blocked-commands"></a>
### Blocked commands

| Blocked Command                  | Use Instead                       |
|----------------------------------|-----------------------------------|
| `pihole -up` / `updatePihole`    | `sudo snap refresh pihole-by-rajannpatel`        |
| `pihole updatechecker`           | `sudo snap refresh pihole-by-rajannpatel`        |
| `pihole checkout <branch>`       | `sudo snap refresh pihole-by-rajannpatel`        |
| `pihole uninstall`               | `sudo snap remove pihole-by-rajannpatel`         |

<a name="supported-commands"></a>
### Supported commands

All other commands pass through directly to the upstream `pihole` script. Because the snap uses strict confinement and restricts writing to secure system paths, commands are categorized by privilege requirements:

**Read-Only Commands (Allowed Without `sudo`)**
Unprivileged users can execute basic read-only or informational commands:
* `pihole -h` / `pihole --help` / `pihole help`
* `pihole -v` / `pihole --version` / `pihole version`
* `pihole status`
* `pihole -q <domain>` / `pihole query <domain>`

**Administrative Commands (Require `sudo`)**
Commands that modify the configuration, update databases, or restart services must be run with root privileges (using `sudo`). If run without `sudo`, the wrapper intercepts the invocation and displays a descriptive error message. Examples include:
* `sudo pihole -g` / `sudo pihole gravity`
* `sudo pihole -r` / `sudo pihole repair` (Runs the custom interactive setup and configuration wizard)
* `sudo pihole setpassword`
* `sudo pihole allow <domain>` / `sudo pihole whitelist <domain>`
* `sudo pihole deny <domain>` / `sudo pihole blacklist <domain>`
* `sudo pihole tail`
* `sudo pihole reloaddns`
* `sudo pihole -d` / `sudo pihole debug` (Note: Confinement limits debug diagnostics. Use `sudo pihole snap-debug` instead)

<a name="setup-wizard"></a>
### Custom setup/repair wizard

To handle strict sandbox confinement, the snap-specific `pihole -r` / `pihole repair` command executes a custom interactive setup wizard (`snap-setup`) instead of the upstream bash script.

---
#### Deviations from native `pihole -r`
---

Unlike the native upstream command (which tries to reinstall system packages, manage web servers directly, and configure native network interfaces), the snap version is tailored to be container-safe and host-aware:

| Feature / Step | Native `pihole -r` | Snap `pihole -r` |
| :--- | :--- | :--- |
| **Package Re-installation** | Re-downloads/re-installs package dependencies via apt/yum. | Skipped (snap packages and binaries are immutable). |
| **Command Alias Check** | N/A | Proactively checks if the `pihole` command alias is set, offering the exact host commands to configure it if missing. |
| **Host Port 53 Check** | Fails silently or crashes if port 53 is already bound. | Scans for port 53 conflicts (e.g. systemd-resolved) and outputs the systemd drop-in override commands to resolve them on the host. |
| **Interface Plugs Check** | N/A | Scans for disconnected required interfaces (e.g., `network-bind`) and optional interfaces (e.g., `system-observe`), providing clear host connection commands and describing the features they enable. |
| **Upstream DNS Menu** | Prompts for a single provider or IP. | Interactive menu listing popular providers (Cloudflare, Quad9, Google, AdGuard) or custom comma-separated IP lists, saved using `snapctl`. Presets dynamically include their IPv6 counterparts if global IPv6 connectivity is active on the host. |
| **Web Admin Password** | Configures default random password. | Prompts to set a password securely using the safe, native `pihole setpassword` CLI wrapper (optional, but highly recommended). |
| **Auto-Start Activation** | Installs systemd services globally. | Prompts to enable and start the sandboxed `pihole-ftl` daemon using `snapctl`. |

---
#### Interactive recovery and wizard completion
---

If a prerequisite fails (e.g. port conflict or disconnected required plug), the wizard displays a block of remediation commands. To allow seamless recovery, the wizard dynamically appends the correct re-entry command directly to the remediation block:
- If the `pihole` command alias is enabled, the block ends with `sudo pihole -r`.
- If the alias is not enabled, the block ends with `sudo pihole-by-rajannpatel.pihole -r`.

Upon successful completion, the wizard advises the operator on how to access the admin interface (e.g. `in a web browser, go to http://<Pi-hole-IP>/admin`) and lists all active host network interfaces.

<a name="enterprise-diagnostics"></a>
### Enterprise diagnostics

To meet enterprise appliance expectations, the snap integrates custom diagnostic commands (`pihole snap-check` and `pihole snap-debug`) directly into the `pihole` CLI. These are specifically engineered to troubleshoot snap confinement, networking, and OS-level conflicts that upstream tools cannot see.

Running `sudo pihole snap-debug` generates a comprehensive, copy-pasteable system profile for GitHub issues. It captures:
- **Interface Connection State**

   Validates that critical plugs (`network-bind`) are physically connected to the host via snapd.
- **Port Conflicts**

   Checks for rogue listeners on ports `53` (DNS), `80` (HTTP), and `67/546` (DHCP).
- **Confinement Failures**

   Scans `dmesg` to explicitly surface silent AppArmor sandboxing denials.
- **Configuration Dump**

   Safely prints the `pihole.toml` configuration state (with redacted passwords).
- **Log Scanner**

   Scans active log files (`FTL.log`, `pihole.log`) for critical runtime errors such as SQLite database locking/corruption, circular DNS loops, or upstream timeouts, providing instant remediation steps.
- **Daemon Logs**

   Tails the last 30 lines of the `pihole-FTL.log`.

(The `pihole snap-check` command runs the exact same checks, but only prints the port/interface/confinement summaries without dumping the logs or configs).
