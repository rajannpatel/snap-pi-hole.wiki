This page explains how the [Pi-hole snap](https://snapcraft.io/pihole-by-rajannpatel) manages automatic updates with snapd refresh semantics, service handoff, migration hooks, and manual recovery points.

<details>
<summary>&ensp;TABLE OF CONTENTS<br><sup>&emsp;&ensp;&thinsp;&thinsp;CLICK TO EXPAND</sup><br></summary>

- **[Enterprise update guarantees](#enterprise-update-guarantees)**<br><sub>Migrations, rollbacks, and recovery</sub><br>
- **[Automated gravity updates](#automated-gravity-updates)**<br><sub>Weekly blocklist sync and timer customization</sub><br>

</details>

---

<a name="enterprise-update-guarantees"></a>
## Enterprise update guarantees

Because Pi-hole controls DNS for your network, automatic refreshes need explicit lifecycle handling. The snap combines snapd's transactional revision model with Pi-hole-specific hooks for configuration, health checks, snapshots, and recovery.

<a name="config-schema-migrations"></a>
### 1. Config schema migrations

When the [snap](https://snapcraft.io/store) updates in the background, it may pull in a new version of upstream Pi-hole with a different configuration schema. Schema migrations are handled at two levels:
- **Snap-Level Key Migration**

   The snap's [`configure`](https://snapcraft.io/docs/reference/development/supported-snap-hooks) hook translates deprecated or renamed snap configuration keys (e.g., `dns.dnssec` -> `dns.dnssec_enabled`) within the [`snapctl`](https://snapcraft.io/docs/using-snapctl) database automatically before applying them.
- **FTL-Level Schema Management**

   Once configuration is applied, the `pihole-FTL` binary manages the schema for the config file. It reads the existing `pihole.toml` file, injects new keys with safe version-controlled defaults, and translates/deprecates obsolete options.

This keeps configuration state aligned across updates without requiring administrators to hand-edit migration files.

<a name="database-migrations"></a>
### 2. Database (DB) migrations

Pi-hole relies heavily on SQLite databases (e.g., `gravity.db`, `macvendor.db`, and query logs). 
- **Migration attempt**

   During a snap refresh, the `post-refresh` hook invokes `launcher-pihole -g`. Snapcraft documents refresh hooks in the [supported snap hooks](https://snapcraft.io/docs/reference/development/supported-snap-hooks) reference. This exercises gravity database creation and schema updates through the same snap-confined path used by manual `pihole -g` and the weekly `gravity-sync` timer.
- **Validation**

   Gravity updates require network access to download adlists, so failures from this step are warning-only. This avoids rolling back an otherwise healthy refresh because of a transient upstream DNS or network outage. A real gravity failure will surface on the next scheduled gravity run or manual `pihole -g`.
- **FTL Native Upgrades**

   Once the service is healthy, FTL continues to handle any internal operational database migrations natively.

<a name="refresh-rollback-validation"></a>
### 3. Refresh rollback validation

Snaps update automatically, which means broken updates cannot be tolerated. Strict validation checks are utilized during the update transaction:
- **Refresh handoff**

   Configured using [`refresh-mode: endure`](https://snapcraft.io/docs/services-and-daemons).

   The old FTL daemon keeps serving DNS while snapd prepares and starts the new revision. This minimizes the interruption window, but it is not an absolute zero-downtime guarantee: new queries may briefly receive `SERVFAIL` while snapd swaps the running daemon.
- **Health Checks**

   After the new snap starts, the `post-refresh` hook verifies local DNS resolution (`pi.hole`) only when the FTL service is actually active. If the service is disabled at install time, manually stopped by the operator, or not active during the hook, DNS validation is skipped to avoid a false rollback.
- **Automatic Rollbacks**

   The refresh is aborted when the [`configure`](https://snapcraft.io/docs/reference/development/supported-snap-hooks) hook fails or when DNS validation fails while FTL is active. Snapd then rolls back the revision as part of the refresh transaction. Gravity update failures alone do not trigger rollback.

<a name="partial-failure-recovery"></a>
### 4. Partial-failure recovery

Traditional updates via `apt` or bash scripts unpack files directly onto the host filesystem. A power loss or network drop during an update can leave the system in a corrupted, "half-installed" state.
- The Pi-hole snap avoids this entirely because snap packages are compressed, read-only `squashfs` images.
- An update is a matter of downloading the new image and atomically pivoting a mount point. It is impossible for the packaged binaries to exist in a partially installed state. The transaction either completes 100%, or 0%.

<a name="recovery-tooling"></a>
### 5. Recovery tooling

In the rare event that an administrator makes a catastrophic manual error (e.g., accidentally deleting the database via the CLI), the snap provides robust recovery tooling:
- **Pre-refresh Snapshots**

   Before the new snap revision executes migration code, the `pre-refresh` hook snapshots the snap's `/etc/pihole` data directory into a `.tar.gz` archive under `$SNAP_COMMON/snapshots/`. Snapcraft documents this hook in the [supported snap hooks](https://snapcraft.io/docs/reference/development/supported-snap-hooks) reference. The large operational `pihole-FTL.db` query-history database is excluded, but configuration and `gravity.db` are preserved. The hook keeps the last three pre-refresh snapshots.
- **Snap Snapshots**

   Administrators can manually create full state backups at any time using [`snap save`](https://snapcraft.io/docs/snapshots) `pihole-by-rajannpatel`. This creates a compressed archive of the entire data directory that can be safely exported to another machine or restored using [`snap restore`](https://snapcraft.io/docs/snapshots) `pihole-by-rajannpatel`.

### Epoch and data-format migrations

The snap declares [`epoch: 0`](https://snapcraft.io/docs/snap-epochs) today as a documented baseline. Maintainers should bump the epoch only when shipping a revision that changes `pihole.toml`, `gravity.db`, or layout paths in a way that requires guarded migration code. In that case, snapd's epoch rules can hold users on a compatible revision until the migration path is available.

---

<a name="automated-gravity-updates"></a>
## Automated gravity updates

By default, the Pi-hole snap automatically updates its gravity blocklist database weekly. This execution is scheduled every Sunday between 3:00 AM and 5:00 AM using a native snap [timer](https://snapcraft.io/docs/timer-string-format):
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
