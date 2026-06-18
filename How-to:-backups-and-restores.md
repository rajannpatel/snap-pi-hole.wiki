This guide explains how to back up and restore your [Pi-hole snap](https://snapcraft.io/pihole-by-rajannpatel) configuration data.

<details>
<summary>&ensp;TABLE OF CONTENTS<br><sup>&emsp;&ensp;&thinsp;&thinsp;CLICK TO EXPAND</sup><br></summary>

- **[Manual backups](#manual-backups)**<br><sub>Using `snap save`</sub><br>
- **[Automatic snapshots](#automatic-snapshots)**<br><sub>Pre-refresh archives</sub><br>

</details>

---

<a name="manual-backups"></a>
## Manual backups

The [snap](https://snapcraft.io/store) ecosystem provides a native, robust mechanism for capturing the state of an application using [snapshots](https://snapcraft.io/docs/snapshots). You can take a complete snapshot of your Pi-hole configuration, database, and logs at any time.

### Creating a snapshot
To create a manual backup, use the [`snap save`](https://snapcraft.io/docs/snapshots) command:
```bash
sudo snap save pihole-by-rajannpatel
```
This will output a Snapshot ID, which you can use to identify the backup.

### Restoring a snapshot
To restore a previously created snapshot, use the [`snap restore`](https://snapcraft.io/docs/snapshots) command followed by the Snapshot ID:
```bash
sudo snap restore <Snapshot-ID>
```

> [!WARNING]
> Restoring a snapshot stops the daemon, reverts the data directory to the exact
> state it had when the snapshot was taken, and then restarts the daemon.

---

<a name="automatic-snapshots"></a>
## Automatic snapshots

To provide a manual recovery point during updates, the Pi-hole snap employs a `pre-refresh` hook. Snapcraft documents this hook in the [supported snap hooks](https://snapcraft.io/docs/reference/development/supported-snap-hooks) reference. Before the new revision runs migration code, the snap creates a compressed `.tar.gz` archive of its `/etc/pihole` data directory, including `pihole.toml`, `gravity.db`, and custom adlists. The large operational `pihole-FTL.db` query-history database is excluded, and the hook keeps the last three automatic archives.

These automatic archives are stored in the snap's common data directory.

### Locating automatic archives
You can find these automatic backups in the common data directory:
```bash
ls -l /var/snap/pihole-by-rajannpatel/common/snapshots/
```

### Restoring an automatic archive
If a refresh goes wrong and you need to manually extract data from an automatic archive:

> [!IMPORTANT]
> Extract automatic archives only while the snap daemon is stopped. Writing over
> the active configuration while FTL is running can leave database and
> configuration files inconsistent.

1. Stop the snap daemon:
   ```bash
   sudo snap stop pihole-by-rajannpatel.pihole-ftl
   ```
2. Extract the archive over the current configuration directory:
   ```bash
   sudo tar -xzf /var/snap/pihole-by-rajannpatel/common/snapshots/pihole-backup-YYYYMMDDHHMMSS.tar.gz -C /var/snap/pihole-by-rajannpatel/current/etc/
   ```
3. Start the snap daemon:
   ```bash
   sudo snap start pihole-by-rajannpatel.pihole-ftl
   ```
