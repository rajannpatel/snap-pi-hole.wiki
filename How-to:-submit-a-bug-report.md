Generate a snap-specific diagnostic report before opening a bug. The `pihole snap-debug` command collects the interface state, port checks, database checks, confinement logs, sanitized configuration, and recent daemon logs needed to investigate a Pi-hole snap issue.

Run diagnostic commands in this guide on the Pi-hole host.

<details>
<summary>&ensp;TABLE OF CONTENTS<br><sup>&emsp;&ensp;&thinsp;&thinsp;CLICK TO EXPAND</sup><br></summary>

- **[Generate a diagnostic report](#generate-a-diagnostic-report)**<br><sub>Collect snap-specific troubleshooting output</sub><br>
- **[Review common failures](#review-common-failures)**<br><sub>Use reported remediation steps first</sub><br>
- **[Open a GitHub issue](#open-a-github-issue)**<br><sub>Provide context and diagnostic output</sub><br>

</details>

---

<a name="generate-a-diagnostic-report"></a>

## Generate a diagnostic report

Run the diagnostic command:

```bash
sudo pihole snap-debug
```

If the command alias is not configured, run one of the prefixed commands instead:

```bash
sudo pihole-by-rajannpatel.snap-debug
sudo pihole-by-rajannpatel.pihole snap-debug
```

The report redacts passwords from `pihole.toml`, then prints structured output for ports, interfaces, databases, DNS configuration, AppArmor denials, and recent logs.

---

<a name="review-common-failures"></a>

## Review common failures

Read the report and apply any remediation printed by `pihole snap-debug` before opening an issue.

Common results include:

- `[FAIL] gravity.db is missing`

   Rebuild the adlist database:

   ```bash
   sudo pihole -g
   ```

- `[FAIL] No upstream DNS servers found in pihole.toml`

   Configure upstream DNS servers in the web interface.

- `[WARN] Port 67/546 (DHCP) is in use`

   Stop the other DHCP service before enabling Pi-hole DHCP.

- `[FAIL] Port 53 - Another DNS server is binding`

   Stop or reconfigure the service that owns port `53`, such as `systemd-resolved`.

- `[FAIL] SQLite database locking/corruption detected`

   Stop the daemon and follow the integrity or vacuum commands printed by the diagnostic report.

- `[WARN] Potential DNS Loop detected`

   Check the router DNS settings and conditional forwarding configuration.

- `[WARN] Upstream DNS timeouts detected`

   Check outbound connectivity, firewall rules, upstream resolver availability, and host clock synchronization.

---

<a name="open-a-github-issue"></a>

## Open a GitHub issue

After collecting the diagnostic report:

1. Copy the complete `sudo pihole snap-debug` output.
2. Open the project issue tracker at `https://github.com/rajannpatel/snap-pi-hole/issues`.
3. Select **New issue**.
4. Write a concise title that names the failed operation.
5. Describe what you expected, what happened, and which remediation steps were already attempted.
6. Paste the diagnostic report into a fenced code block.
7. Submit the issue.
