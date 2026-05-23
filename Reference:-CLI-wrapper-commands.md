
This page outlines the behavior of the `pihole` CLI command provided by the [snap](https://snapcraft.io/store).

<details>
<summary>&ensp;TABLE OF CONTENTS<br><sup>&emsp;&ensp;&thinsp;&thinsp;CLICK TO EXPAND</sup><br></summary>

- **[THE PIHOLE CLI WRAPPER](#the-pihole-cli-wrapper)**<br><sub>UNDERSTANDING SNAP CONFINED COMMANDS</sub><br>
  > <sub>[BLOCKED COMMANDS](#blocked-commands)<br>COMMANDS THAT REQUIRE SNAP EQUIVALENTS</sub><br>
  > <sub>[SUPPORTED COMMANDS](#supported-commands)<br>PASS-THROUGH COMMANDS</sub><br>
  > <sub>[ENTERPRISE DIAGNOSTICS](#enterprise-diagnostics)<br>CONFINEMENT AND OS HEALTH CHECKS</sub><br>

</details>

---

<a name="the-pihole-cli-wrapper"></a>
## The Pi-hole CLI wrapper

The official Pi-hole ecosystem includes a massive `pihole` bash script. Because snaps are confined and immutable, several of these subcommands do not make sense (e.g., you cannot "update" the pi-hole software using its bash script; you must use `snap refresh`). 

The snap provides a wrapper (`snap/local/launcher-pihole`) that intercepts these invalid commands and instructs the user on the correct Snap-native equivalent:

<a name="blocked-commands"></a>
### Blocked commands

| Blocked Command                  | Use Instead                       |
|----------------------------------|-----------------------------------|
| `pihole -up` / `updatePihole`    | `sudo snap refresh pihole`        |
| `pihole updatechecker`           | `sudo snap refresh pihole`        |
| `pihole checkout <branch>`       | `sudo snap refresh pihole`        |
| `pihole -r` / `repair`           | `sudo snap revert pihole`         |
| `pihole uninstall`               | `sudo snap remove pihole`         |

<a name="supported-commands"></a>
### Supported commands

Everything else seamlessly passes through to the upstream `pihole` script. You can use standard commands like:
- `sudo pihole status`
- `sudo pihole -g`
- `sudo pihole setpassword`
- `sudo pihole tail`
- `sudo pihole reloaddns`
- `sudo pihole -d` / `tricorder` (Note: Limited functionality inside confined snap. Use `sudo pihole.snapdebug` instead)

<a name="enterprise-diagnostics"></a>
### Enterprise diagnostics

To meet enterprise appliance expectations, the snap provides custom diagnostic wrappers (`pihole.health`, `pihole.check-system`, and `pihole.snapdebug`) specifically engineered to troubleshoot snap confinement, networking, and OS-level conflicts that upstream tools cannot see.

Running `sudo pihole.snapdebug` generates a comprehensive, copy-pasteable system profile for GitHub issues. It captures:
- **Interface Connection State**

   Validates that critical plugs (`network-bind`) are physically connected to the host via [snapd](https://snapcraft.io/).
- **Port Conflicts**

   Checks for rogue listeners on ports `53` (DNS), `80` (HTTP), and `67/546` (DHCP).
- **Confinement Failures**

   Scans `dmesg` to explicitly surface silent AppArmor sandboxing denials.
- **Configuration Dump**

   Safely prints the `pihole.toml` configuration state (with redacted passwords).
- **Daemon Logs**

   Tails the last 30 lines of the `pihole-FTL.log`.

(The `pihole.health` and `pihole.check-system` commands run the exact same checks, but only print the port/interface/confinement summaries without dumping the logs or configs).
