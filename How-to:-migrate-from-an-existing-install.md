
This guide explains how to migrate an existing Pi-hole configuration to the confined [snap](https://snapcraft.io/store) package.

<details>
<summary>&ensp;TABLE OF CONTENTS<br><sup>&emsp;&ensp;&thinsp;&thinsp;CLICK TO EXPAND</sup><br></summary>

- **[Migration types](#migration-types)**<br><sub>Apt dependencies vs install script</sub><br>
- **[Understanding the paths](#understanding-the-paths)**<br><sub>Confined data directories</sub><br>
- **[Migration steps](#migration-steps)**<br><sub>How to copy your configuration</sub><br>
- **[Upgrades](#upgrades)**<br><sub>Migrating to v6 configuration syntax</sub><br>

</details>

---

<a name="migration-types"></a>
## Migration types

Whether you installed Pi-hole using the official `curl | bash` install script or manually via traditional `apt` package dependencies, your host Pi-hole installation stores its state on the host filesystem. You can seamlessly migrate your configuration to the snap without data loss.

---

<a name="understanding-the-paths"></a>
## Understanding the paths

The host-installed Pi-hole's state lives in `/etc/pihole/`. The snap's layout strictly maps `/etc/pihole` to `$SNAP_DATA/etc/pihole` within its own mount namespace. 

This means a snap command running inside confinement cannot "see" your host's copy. You must manually copy the configuration into the snap's data directory.

> [!NOTE]
> Copy data into `/var/snap/pihole-by-rajannpatel/current/etc/pihole/`, not the
> host's `/etc/pihole/`. The snap sees its own confined data directory.

---

<a name="migration-steps"></a>
## Migration steps

1. **Install the snap**

   ```bash
   sudo snap install pihole-by-rajannpatel
   ```

   > [!IMPORTANT]
   > Do not start the daemon yet. Copy the existing configuration before the
   > first daemon start. Starting FTL first can create fresh snap-managed files
   > that you then overwrite during migration.

2. **Copy your existing configuration**

   Copy the contents of your host's `/etc/pihole/` into the snap's equivalent data directory:
   ```bash
   sudo cp -a /etc/pihole/. /var/snap/pihole-by-rajannpatel/current/etc/pihole/
   ```

3. **Start the Snap Daemon**

   Enable and start the snap daemon:
   ```bash
   sudo snap start --enable pihole-by-rajannpatel.pihole-ftl
   ```

---

<a name="upgrades"></a>
## Upgrades

If you are migrating from an older Pi-hole version (v5 or earlier), the new FTL v6 daemon should automatically migrate any legacy `setupVars.conf` or `pihole-FTL.conf` files into the new `pihole.toml` syntax on its very first start. No manual conversion should be required.

> [!WARNING]
> The v5-to-v6 migration path has not been fully tested for this snap workflow.
> Take a manual snapshot or filesystem copy before starting the snap daemon for
> the first time.
