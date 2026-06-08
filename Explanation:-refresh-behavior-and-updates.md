This page explains how the [Pi-hole snap](https://snapcraft.io/pihole-by-rajannpatel) manages automatic updates to meet strict enterprise expectations, ensuring zero downtime and complete data integrity during the process.

<details>
<summary>&ensp;TABLE OF CONTENTS<br><sup>&emsp;&ensp;&thinsp;&thinsp;CLICK TO EXPAND</sup><br></summary>

- **[Enterprise update guarantees](#enterprise-update-guarantees)**<br><sub>Migrations, rollbacks, and recovery</sub><br>
- **[Automated gravity updates](#automated-gravity-updates)**<br><sub>Weekly blocklist sync and timer customization</sub><br>

</details>

---

<a name="enterprise-update-guarantees"></a>
## Enterprise update guarantees

Because Pi-hole controls DNS for your entire network, automatic updates (refreshes) must be rock solid. A rigorous update lifecycle has been implemented that natively satisfies enterprise expectations for lifecycle management.

<a name="config-schema-migrations"></a>
### 1. Config schema migrations

When the [snap](https://snapcraft.io/store) updates in the background, it may pull in a new version of upstream Pi-hole with a different configuration schema. Schema migrations are handled at two levels:
- **Snap-Level Key Migration**
   
   The snap's `configure` hook translates deprecated or renamed snap configuration keys (e.g., `dns.dnssec` -> `dns.dnssec_enabled`) within the `snapctl` database automatically before applying them.
- **FTL-Level Schema Management**
   
   Once configuration is applied, the `pihole-FTL` binary manages the schema for the config file. It reads the existing `pihole.toml` file, injects new keys with safe version-controlled defaults, and translates/deprecates obsolete options.
This guarantees configuration consistency across updates without manual intervention.

<a name="database-migrations"></a>
### 2. Database (DB) migrations

Pi-hole relies heavily on SQLite databases (e.g., `gravity.db`, `macvendor.db`, and query logs). 
- **Offline Migrations**
   
   During a snap refresh, prior to starting the service, the `post-refresh` hook executes the database schema migrations offline by invoking `launcher-pihole -g`.
- **Validation**
   
   If the offline database migration check fails (e.g., due to database corruption), the hook aborts immediately to trigger an automatic rollback.
- **FTL Native Upgrades**
   
   Once the service is healthy, FTL continues to handle any internal operational database migrations natively.

<a name="refresh-rollback-validation"></a>
### 3. Refresh rollback validation

Snaps update automatically, which means broken updates cannot be tolerated. Strict validation checks are utilized during the update transaction:
- **Zero Downtime**
   
   Configured using `refresh-mode: endure`.

   The old FTL daemon continues to serve DNS queries completely uninterrupted while the new snap downloads and initializes.
- **Health Checks**

   After the new snap starts, the `post-refresh` hook verifies the integrity of the migration. It queries the new daemon for local DNS resolution (`pi.hole`).
- **Automatic Rollbacks**

   If the offline database migration fails, if FTL crashes due to a configuration syntax error, or if the DNS health check fails, the hook exits with an error. Snapd intercepts this failure and **instantly rolls back** the system to the previous working snap revision.

<a name="partial-failure-recovery"></a>
### 4. Partial-failure recovery

Traditional updates via `apt` or bash scripts unpack files directly onto the host filesystem. A power loss or network drop during an update can leave the system in a corrupted, "half-installed" state.
- The Pi-hole snap avoids this entirely because snap packages are compressed, read-only `squashfs` images.
- An update is a matter of downloading the new image and atomically pivoting a mount point. It is impossible for the packaged binaries to exist in a partially installed state. The transaction either completes 100%, or 0%.

<a name="recovery-tooling"></a>
### 5. Recovery tooling

In the rare event that an administrator makes a catastrophic manual error (e.g., accidentally deleting the database via the CLI), the snap provides robust recovery tooling:
- **Pre-refresh Snapshots**

   Before a new snap revision is allowed to execute *any* migration code, the `pre-refresh` hook safely snapshots your entire `/etc/pihole` data directory (including databases and configuration) into a `.tar.gz` archive. You always have a manual restore point prior to the last update.
- **Snap Snapshots**

   Administrators can manually create full state backups at any time using `snap save pihole-by-rajannpatel`. This creates a compressed archive of the entire data directory that can be safely exported to another machine or restored using `snap restore pihole-by-rajannpatel`.

---

<a name="automated-gravity-updates"></a>
## Automated gravity updates

By default, the Pi-hole snap automatically updates its gravity blocklist database weekly. This execution is scheduled every Sunday between 3:00 AM and 5:00 AM using a native snap timer:
```yaml
timer: sun,03:00~05:00
```

### Customizing the update schedule

Snap application timers are static within the snap package and cannot be modified using `snap set`. Any attempts to modify timer configuration keys (e.g., `snap set pihole-by-rajannpatel timer.gravity-sync.schedule="..."`) will be rejected by the snap's `configure` hook.

However, the configure hook provides helper diagnostics: if you attempt to use `snap set` with a timer schedule, the hook will translate the snap timer syntax (including randomized windows like `sun,03:00~05:00`) into the equivalent `systemd` format and output the exact copy-paste command to apply the drop-in override on the host.

To manually define or customize the gravity update schedule, create a `systemd` drop-in override for the timer unit on the host:

1. Create a drop-in override configuration file:
   ```bash
   sudo mkdir -p /etc/systemd/system/snap.pihole-by-rajannpatel.gravity-sync.timer.d
   printf '[Timer]\nOnCalendar=\nOnCalendar=Mon *-*-* 02:00:00\nRandomizedDelaySec=0\n' | \
     sudo tee /etc/systemd/system/snap.pihole-by-rajannpatel.gravity-sync.timer.d/override.conf
   ```
   *(Note: The empty `OnCalendar=` entry is required to clear the snap's default timer before adding the new one, as multiple `OnCalendar` entries are additive).*

2. Reload `systemd` and restart the timer unit:
   ```bash
   sudo systemctl daemon-reload
   sudo systemctl restart snap.pihole-by-rajannpatel.gravity-sync.timer
   ```

3. Verify the active timer schedule:
   ```bash
   systemctl list-timers 'snap.pihole-by-rajannpatel.gravity-sync.timer'
   ```
