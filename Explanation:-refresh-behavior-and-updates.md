This page explains how the [Pi-hole snap](https://snapcraft.io/pihole-by-rajannpatel) manages automatic updates to meet strict enterprise expectations, ensuring zero downtime and complete data integrity during the process.

<details>
<summary>&ensp;TABLE OF CONTENTS<br><sup>&emsp;&ensp;&thinsp;&thinsp;CLICK TO EXPAND</sup><br></summary>

- **[ENTERPRISE UPDATE GUARANTEES](#enterprise-update-guarantees)**<br><sub>MIGRATIONS, ROLLBACKS, AND RECOVERY</sub><br>
  > <sub>[CONFIG SCHEMA MIGRATIONS](#config-schema-migrations)</sub><br>
  > <sub>[DATABASE MIGRATIONS](#database-migrations)</sub><br>
  > <sub>[REFRESH ROLLBACK VALIDATION](#refresh-rollback-validation)</sub><br>
  > <sub>[PARTIAL-FAILURE RECOVERY](#partial-failure-recovery)</sub><br>
  > <sub>[RECOVERY TOOLING](#recovery-tooling)</sub><br>

</details>

---

<a name="enterprise-update-guarantees"></a>
## Enterprise update guarantees

Because Pi-hole controls DNS for your entire network, automatic updates (refreshes) must be rock solid. A rigorous update lifecycle has been implemented that natively satisfies enterprise expectations for lifecycle management.

<a name="config-schema-migrations"></a>
### 1. Config schema migrations

When the [snap](https://snapcraft.io/store) updates in the background, it may pull in a new version of upstream Pi-hole with a different configuration schema. Schema migrations are delegated entirely to the `pihole-FTL` binary. 
- When the new daemon starts, it reads the existing `pihole.toml` file.
- If new keys were added in the upstream release, FTL safely injects them with version-controlled default values.
- If older keys were deprecated, FTL gracefully translates or removes them.
This guarantees the configuration file remains perfectly synchronized with the running daemon without manual intervention.

<a name="database-migrations"></a>
### 2. Database (DB) migrations

Pi-hole relies heavily on SQLite databases (e.g., `gravity.db`, `macvendor.db`, and query logs). 
- FTL natively handles its own internal database schema migrations. 
- On startup, if FTL detects an older database schema version, it runs transactional SQLite `ALTER TABLE` and migration scripts to safely upgrade the database to the required schema.

<a name="refresh-rollback-validation"></a>
### 3. Refresh rollback validation

Snaps update automatically, which means broken updates cannot be tolerated. Strict validation checks are utilized during the update transaction:
- **Zero Downtime (`refresh-mode: endure`)**

   The old FTL daemon continues to serve DNS queries completely uninterrupted while the new snap downloads and initializes.
- **Health Checks**

   After the new snap starts, the `post-refresh` hook verifies the integrity of the migration. It queries the new daemon for local DNS resolution (`pi.hole`).
- **Automatic Rollbacks**

   If the DB migration fails, if FTL crashes due to a configuration syntax error, or if the DNS health check fails, the hook exits with an error. Snapd intercepts this failure and **instantly rolls back** the system to the previous working snap revision.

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

   Administrators can manually create full state backups at any time using `snap save pihole`. This creates a compressed archive of the entire data directory that can be safely exported to another machine or restored using `snap restore pihole`.
