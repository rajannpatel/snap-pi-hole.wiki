Back up the Pi-hole snap before making risky configuration changes, refreshing across major versions, or moving the service to another host. Use snap snapshots for complete snap state, and use the automatic refresh archives as a recovery point for Pi-hole configuration files.

Run commands in this guide from the Pi-hole host.

<details>
<summary>&ensp;TABLE OF CONTENTS<br><sup>&emsp;&ensp;&thinsp;&thinsp;CLICK TO EXPAND</sup><br></summary>

- **[Create a manual snapshot](#create-a-manual-snapshot)**<br><sub>Capture snap-managed state with snap save</sub><br>
- **[Restore a manual snapshot](#restore-a-manual-snapshot)**<br><sub>Recover data with snap restore</sub><br>
- **[Use automatic refresh archives](#use-automatic-refresh-archives)**<br><sub>Recover configuration from pre-refresh backups</sub><br>

</details>

---

<a name="create-a-manual-snapshot"></a>

## Create a manual snapshot

Use `snap save` to capture the snap configuration, database files, and logs.

```bash
sudo snap save pihole-by-rajannpatel
```

Record the snapshot ID printed by the command. Use that ID when restoring the snapshot later.

---

<a name="restore-a-manual-snapshot"></a>

## Restore a manual snapshot

Restore a snapshot by passing its ID to `snap restore`:

```bash
sudo snap restore <snapshot-id>
```

> [!WARNING]
> Restoring a snapshot stops the daemon, reverts the snap data directory to the
> state captured by the snapshot, and restarts the daemon.

Verify the service after the restore:

```bash
snap services pihole-by-rajannpatel
```

---

<a name="use-automatic-refresh-archives"></a>

## Use automatic refresh archives

The snap creates a compressed archive of `/etc/pihole` during the `pre-refresh` hook. The archive includes files such as `pihole.toml`, `gravity.db`, and custom adlists. It excludes the larger `pihole-FTL.db` query-history database and keeps the last three automatic archives.

List the available archives:

```bash
ls -l /var/snap/pihole-by-rajannpatel/common/snapshots/
```

To restore configuration from an automatic archive:

1. Stop the daemon:

   ```bash
   sudo snap stop pihole-by-rajannpatel.pihole-ftl
   ```

2. Extract the archive over the current configuration directory:

   ```bash
   sudo tar -xzf /var/snap/pihole-by-rajannpatel/common/snapshots/pihole-backup-YYYYMMDDHHMMSS.tar.gz -C /var/snap/pihole-by-rajannpatel/current/etc/
   ```

3. Start the daemon:

   ```bash
   sudo snap start pihole-by-rajannpatel.pihole-ftl
   ```

4. Verify the daemon state:

   ```bash
   snap services pihole-by-rajannpatel
   ```
