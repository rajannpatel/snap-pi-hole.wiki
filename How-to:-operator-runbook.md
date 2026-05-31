This runbook provides explicit step-by-step remediation flows for common alerts and operational issues encountered when managing the [Pi-hole snap](https://snapcraft.io/pihole-by-rajannpatel).

<details>
<summary>&ensp;TABLE OF CONTENTS<br><sup>&emsp;&ensp;&thinsp;&thinsp;CLICK TO EXPAND</sup><br></summary>

- **[Alert - Pi-hole failed to start](#alert---pi-hole-failed-to-start)**<br><sub>Port binding and conflict resolution</sub><br>
- **[Alert - DHCP leases failing](#alert---dhcp-leases-failing)**<br><sub>Detect DHCP server overlaps</sub><br>
- **[Alert - AppArmor denials detected](#alert---apparmor-denials-detected)**<br><sub>Solving security confinement issues</sub><br>
- **[Operational - rotating passwords](#operational---rotating-passwords)**<br><sub>Reset admin panel access</sub><br>

</details>

---

<a name="alert---pi-hole-failed-to-start"></a>
## Alert - Pi-hole failed to start

**Symptoms**: `snap logs pihole-by-rajannpatel` shows "daemon failed to start" or DNS resolution drops.

**Remediation Flow**:
1. Run the enterprise diagnostic tool:
   ```bash
   sudo pihole snap-check
   ```
2. Check for port 53 conflicts. If the `systemd-resolved` local DNS resolver service is flagged, disable the stub listener:
   ```bash
   sudo mkdir -p /etc/systemd/resolved.conf.d
   printf '[Resolve]\nDNSStubListener=no\n' | sudo tee /etc/systemd/resolved.conf.d/pihole.conf
   sudo systemctl restart the systemd-resolved local DNS resolver service
   ```
3. Verify interface connections. Ensure `network-bind` is connected:
   ```bash
   sudo snap connect pihole-by-rajannpatel:network-bind
   sudo snap start pihole-by-rajannpatel.pihole-ftl
   ```

<a name="alert---dhcp-leases-failing"></a>
## Alert - DHCP leases failing

**Symptoms**: Pi-hole DHCP is enabled, but clients are not receiving IP addresses.

**Remediation Flow**:
1. Verify DHCP elevated plugs are physically connected. FTL cannot broadcast DHCP packets without them:
   ```bash
   sudo snap connect pihole-by-rajannpatel:network-control
   sudo snap connect pihole-by-rajannpatel:firewall-control
   ```
2. Run `sudo pihole snap-check` to check for DHCP overlap. If port 67/546 is flagged as "in use", another DHCP server (like the host's `isc-dhcp-server`) is stealing packets. Stop the host service.
3. Restart the daemon to apply plug changes:
   ```bash
   sudo snap restart pihole-by-rajannpatel.pihole-ftl
   ```

<a name="alert---apparmor-denials-detected"></a>
## Alert - AppArmor denials detected

**Symptoms**: A specific feature works upstream but fails silently in the [snap](https://snapcraft.io/store).

**Remediation Flow**:
1. Connect the observe plug to allow dmesg access:
   ```bash
   sudo snap connect pihole-by-rajannpatel:system-observe
   ```
2. Scan for sandbox blockages:
   ```bash
   dmesg | grep DENIED | grep pihole
   ```
3. If denials are detected, the feature requires accessing a host path that is strictly denied by the snap's AppArmor profile. File an issue on the GitHub repository containing the denial log so a new plug or layout exception can be added.

<a name="operational---rotating-passwords"></a>
## Operational - rotating passwords

**Symptoms**: An administrator left the company or a secret was compromised.

**Remediation Flow**:
**DO NOT** use `snap set` to change passwords, as it will log the password in plaintext in snapd's state database. 

Using `pihole setpassword` ensures it Pi-hole FTL securely hashes it, before storing it:
```bash
echo "NewSecurePassword123" | sudo pihole setpassword
```
