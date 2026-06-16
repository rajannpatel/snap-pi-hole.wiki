When you encounter an issue, crash, or unexpected behavior with the [Pi-hole snap](https://snapcraft.io/pihole-by-rajannpatel), gathering the correct diagnostic information is critical for developers to identify the root cause quickly. Because the [snap](https://snapcraft.io/store) operates under [strict AppArmor confinement](https://snapcraft.io/docs/snap-confinement), standard upstream troubleshooting commands (like `pihole -d`) may not capture the necessary context.

Instead, the snap provides a dedicated diagnostic tool called `pihole snap-debug`.
<details>
<summary>&ensp;TABLE OF CONTENTS<br><sup>&emsp;&ensp;&thinsp;&thinsp;CLICK TO EXPAND</sup><br></summary>

- **[When and why to use `pihole snap-debug`](#when-and-why-to-use-pihole-snap-debug)**<br><sub>Diagnosing AppArmor denials and crashes</sub><br>
- **[How to generate the diagnostic dump](#how-to-generate-the-diagnostic-dump)**<br><sub>Create sanitized log archives</sub><br>
- **[How to raise an issue on GitHub](#how-to-raise-an-issue-on-github)**<br><sub>Provide dumps to upstream maintainers</sub><br>

</details>

---


<a name="when-and-why-to-use-pihole-snap-debug"></a>
## When and why to use `pihole snap-debug`

You should use `pihole snap-debug` whenever you experience:
- The daemon refusing to start or continuously crash-looping.
- DNS queries timing out or failing to resolve.
- The web interface becoming unreachable.
- Missing configuration files or permission errors.

**Why use it instead of `pihole -d`?**
The upstream `pihole -d` command relies on host-level commands (`ip route`, `systemctl status`) that fail silently inside the snap's sandbox. The `pihole snap-debug` tool is engineered specifically for the snap environment. It gathers:
- **Interface State**

   Verifies that [`snapd`](https://snapcraft.io/docs/tutorials/install-the-daemon) has granted the necessary network and system observation permissions.
- **Port Collisions**

   Detects host-level conflicts (like the `systemd-resolved` local DNS resolver service) blocking Pi-hole from binding to port 53.
- **Database & Adlist Checks**

   Verifies that `gravity.db` is correctly built and has actively enabled adlists populated, and checks the status of `pihole-FTL.db`.
- **DNS Configuration**

   Parses your `pihole.toml` to verify upstream DNS servers are configured, which is required for downloading adlists.
- **Confinement Logs**

   Extracts hidden AppArmor `DENIED` messages from your kernel ring buffer (`dmesg`).
- **Sanitized Configuration**

   Dumps your `pihole.toml` while redacting sensitive passwords.
- **Tail Logs**

   Captures the last 30 lines of the daemon's internal log file.

<a name="how-to-generate-the-diagnostic-dump"></a>
## How to generate the diagnostic dump

Run the following command from your terminal:

```bash
sudo pihole snap-debug
```

*(Note: If you have not set up the alias yet, you must run `sudo pihole-by-rajannpatel.snap-debug` or `sudo pihole-by-rajannpatel.pihole snap-debug` instead).*

You can expect the command to print a structured text output detailing the status of your ports, interfaces, and logs. It will safely redact passwords.

### Interpreting the output
A healthy diagnostic run should predominantly display `[OK]` markers next to all critical system components. 

If you see a `[FAIL]` or `[WARN]` marker, `pihole snap-debug` will proactively provide you with the exact remediation steps necessary to fix the problem directly in your terminal. For example:
- **`[FAIL] gravity.db is missing`**

   Means your adlist database was not built. The tool will instruct you to run `sudo pihole -g`.
- **`[FAIL] No upstream DNS servers found in pihole.toml`**

   Means Pi-hole cannot resolve external names. You must configure upstream DNS (like Google 8.8.8.8) in the web UI.
- **`[WARN] Port 67/546 (DHCP) is in use`**

   Means you have an existing DHCP server on your host that will conflict if you try to enable Pi-hole's DHCP server mode.
- **`[FAIL] Port 53 - Another DNS server is binding`**

   Means FTL failed to start because another service holds the DNS port. Follow the provided instructions to disable it.
- **`[FAIL] SQLite database locking/corruption detected`**

   Means the internal SQLite database (e.g., `gravity.db`) has been locked or corrupted. Follow the provided instructions to stop the service and run integrity/vacuum checks.
- **`[WARN] Potential DNS Loop detected`**

   Means there is a circular DNS reference between your Pi-hole and your router. Verify your network's DNS hierarchy and 'Conditional Forwarding' settings.
- **`[WARN] Upstream DNS timeouts detected`**

   Means Pi-hole is failing to receive replies from its upstream DNS resolvers. Check host outbound connectivity, firewall settings, or local clock synchronization (crucial for DNSSEC).

Always follow the suggested remediations provided by `pihole snap-debug` before opening a bug report, as it covers the vast majority of common deployment mistakes.

<a name="how-to-raise-an-issue-on-github"></a>
## How to raise an issue on GitHub

Once you have generated the diagnostic dump, follow these steps to file a bug report:

1. **Copy the Output**
   
   Highlight and copy the *entire* output generated by the `sudo pihole snap-debug` command.

2. **Navigate to GitHub**
   
   Go to the official repository's issue tracker at [https://github.com/rajannpatel/snap-pi-hole/issues](https://github.com/rajannpatel/snap-pi-hole/issues).

3. **Open a New Issue**
   
   Click the **New issue** button.

4. **Provide Context**
   
   Write a clear title and description explaining what you were doing when the issue occurred and what behavior you expected.

5. **Paste the Dump**
   
   Paste the copied `pihole snap-debug` output into the issue description. Use code blocks (\`\`\`) to format it cleanly.

6. **Submit**
   
   Click **Submit new issue** and it is publicly visible on GitHub Issues for review by volunteers.
