Migrate an existing Pi-hole installation by copying the host configuration into the snap data directory before the snap daemon starts for the first time.

Run commands in this guide from the Pi-hole host.

<details>
<summary>&ensp;TABLE OF CONTENTS<br><sup>&emsp;&ensp;&thinsp;&thinsp;CLICK TO EXPAND</sup><br></summary>

- **[Prepare the migration](#prepare-the-migration)**<br><sub>Stop the existing service and back up data</sub><br>
- **[Copy Pi-hole configuration](#copy-pi-hole-configuration)**<br><sub>Move host files into snap-managed storage</sub><br>
- **[Start the snap daemon](#start-the-snap-daemon)**<br><sub>Launch FTL after data is in place</sub><br>
- **[Migrate legacy configuration](#migrate-legacy-configuration)**<br><sub>Let FTL convert version 5 files</sub><br>

</details>

---

<a name="prepare-the-migration"></a>

## Prepare the migration

Host-installed Pi-hole stores state in `/etc/pihole/`. The snap sees `/etc/pihole` inside its own mount namespace, backed by `/var/snap/pihole-by-rajannpatel/current/etc/pihole/` on the host.

Before copying data:

1. Back up the existing host directory:

   ```bash
   sudo tar -czf pihole-host-backup.tar.gz -C /etc pihole
   ```

2. Stop the existing Pi-hole service if it is still running.

3. Install the snap, but do not start the daemon yet:

   ```bash
   sudo snap install pihole-by-rajannpatel
   ```

> [!IMPORTANT]
> Copy the existing configuration before the first snap daemon start. Starting
> FTL first can create new snap-managed files that are then overwritten during
> migration.

---

<a name="copy-pi-hole-configuration"></a>

## Copy Pi-hole configuration

Copy the host configuration into the snap data directory:

```bash
sudo cp -a /etc/pihole/. /var/snap/pihole-by-rajannpatel/current/etc/pihole/
```

Check that the copied files are present:

```bash
sudo ls -la /var/snap/pihole-by-rajannpatel/current/etc/pihole/
```

---

<a name="start-the-snap-daemon"></a>

## Start the snap daemon

Enable and start the Pi-hole FTL daemon:

```bash
sudo snap start --enable pihole-by-rajannpatel.pihole-ftl
```

Then verify the service:

```bash
snap services pihole-by-rajannpatel
```

---

<a name="migrate-legacy-configuration"></a>

## Migrate legacy configuration

If the source installation used Pi-hole version 5 or earlier, FTL version 6 should convert legacy `setupVars.conf` and `pihole-FTL.conf` files into `pihole.toml` on first start.

> [!WARNING]
> The version 5 to version 6 migration path has not been fully tested for this
> snap workflow. Keep the manual backup until the snap instance has been
> verified.

After the daemon starts, open `http://<pihole-host-ip>/admin` and verify that DNS settings, adlists, and clients are present.
