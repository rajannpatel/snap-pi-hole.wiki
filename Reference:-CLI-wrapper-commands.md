This reference lists the `pihole` command behavior provided by the Pi-hole snap. It covers blocked upstream commands, supported command categories, snap-specific diagnostics, and setup wizard behavior.

<details>
<summary>&ensp;TABLE OF CONTENTS<br><sup>&emsp;&ensp;&thinsp;&thinsp;CLICK TO EXPAND</sup><br></summary>

- **[Command wrapper](#command-wrapper)**<br><sub>Launcher behavior and command routing</sub><br>
- **[Blocked commands](#blocked-commands)**<br><sub>Upstream commands replaced by snap operations</sub><br>
- **[Supported commands](#supported-commands)**<br><sub>Read-only and administrative command groups</sub><br>
- **[Setup wizard](#setup-wizard)**<br><sub>Snap-specific repair behavior</sub><br>
- **[Diagnostic commands](#diagnostic-commands)**<br><sub>Snap-aware checks and debug output</sub><br>

</details>

---

<a name="command-wrapper"></a>

## Command wrapper

The snap exposes Pi-hole commands through `snap/local/launcher-pihole`. The wrapper prepares the confined environment, blocks commands that conflict with snap package management, and passes supported commands to the upstream Pi-hole script.

| Invocation | Target |
| --- | --- |
| `pihole <command>` | Standard alias for `pihole-by-rajannpatel.pihole <command>`. |
| `pihole-by-rajannpatel.pihole <command>` | Fully qualified snap command. |
| `pihole-by-rajannpatel.snap-debug` | Snap-specific diagnostic helper when the alias is unavailable. |

---

<a name="blocked-commands"></a>

## Blocked commands

The snap blocks upstream commands that would update, uninstall, or switch Pi-hole source code outside snapd.

| Blocked command | Snap-native operation |
| --- | --- |
| `pihole -up` | `sudo snap refresh pihole-by-rajannpatel` |
| `pihole updatePihole` | `sudo snap refresh pihole-by-rajannpatel` |
| `pihole updatechecker` | `sudo snap refresh pihole-by-rajannpatel` |
| `pihole checkout <branch>` | Change the tracked snap channel or install a different revision through snapd. |
| `pihole uninstall` | `sudo snap remove pihole-by-rajannpatel` |

---

<a name="supported-commands"></a>

## Supported commands

Read-only commands can run without `sudo`:

| Command | Purpose |
| --- | --- |
| `pihole -h`, `pihole --help`, `pihole help` | Show help output. |
| `pihole -v`, `pihole --version`, `pihole version` | Show version information. |
| `pihole status` | Show service status. |
| `pihole -q <domain>`, `pihole query <domain>` | Query the local gravity database. |

Administrative commands require root privileges:

| Command | Purpose |
| --- | --- |
| `sudo pihole -g`, `sudo pihole gravity` | Update the gravity database. |
| `sudo pihole -r`, `sudo pihole repair` | Run the snap-specific setup and repair wizard. |
| `sudo pihole setpassword` | Set the web administrator password. |
| `sudo pihole allow <domain>`, `sudo pihole whitelist <domain>` | Add an allowlist entry. |
| `sudo pihole deny <domain>`, `sudo pihole blacklist <domain>` | Add a blocklist entry. |
| `sudo pihole tail` | Follow Pi-hole logs. |
| `sudo pihole reloaddns` | Reload DNS state. |
| `sudo pihole -d`, `sudo pihole debug` | Run upstream debug behavior. Use `sudo pihole snap-debug` for snap-specific diagnostics. |

---

<a name="setup-wizard"></a>

## Setup wizard

The snap-specific `pihole -r` command runs `snap-setup` instead of the upstream host installer repair flow.

| Area | Snap behavior |
| --- | --- |
| Package reinstall | Skipped because snap payload files are immutable. |
| Alias check | Reports whether the `pihole` alias exists. |
| Port `53` check | Detects local DNS listeners that conflict with FTL. |
| Interface check | Reports required and optional snap interface connection state. |
| Upstream DNS selection | Saves selected upstream resolvers through snap configuration. |
| Web password | Uses `pihole setpassword`. |
| Service activation | Enables and starts the confined `pihole-ftl` daemon. |

---

<a name="diagnostic-commands"></a>

## Diagnostic commands

| Command | Output scope |
| --- | --- |
| `sudo pihole snap-check` | Port, interface, and confinement summaries. |
| `sudo pihole snap-debug` | Snap-check output plus sanitized configuration, logs, and additional diagnostic context. |

The diagnostic commands are snap-aware. They inspect interface state, port conflicts, AppArmor denials, configuration files, and recent daemon logs from the confined runtime.
