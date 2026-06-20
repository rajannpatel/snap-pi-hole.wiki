This page explains how the Pi-hole snap uses snapd refresh semantics, Pi-hole-specific hooks, and recovery points to update a DNS service safely.

<details>
<summary>&ensp;TABLE OF CONTENTS<br><sup>&emsp;&ensp;&thinsp;&thinsp;CLICK TO EXPAND</sup><br></summary>

- **[Use transactional refreshes](#use-transactional-refreshes)**<br><sub>Update mounted revisions atomically</sub><br>
- **[Handle configuration migrations](#handle-configuration-migrations)**<br><sub>Keep snap settings and pihole.toml aligned</sub><br>
- **[Validate service health](#validate-service-health)**<br><sub>Check DNS only when FTL is active</sub><br>
- **[Preserve recovery points](#preserve-recovery-points)**<br><sub>Use refresh archives and snap snapshots</sub><br>
- **[Schedule gravity updates](#schedule-gravity-updates)**<br><sub>Maintain blocklist data with a snap timer</sub><br>

</details>

---

<a name="use-transactional-refreshes"></a>

## Use transactional refreshes

Snapd refreshes applications by downloading a new read-only revision and switching the active mount to that revision. This avoids the partially installed state that can occur when traditional package managers unpack files directly onto the host filesystem.

For Pi-hole, transactional updates matter because the service may be part of a network's DNS path. A broken update can affect every client that depends on the resolver. Snapd's revision model provides a rollback mechanism when refresh validation fails.

The snap uses `refresh-mode: endure` for the FTL service. This allows the old daemon to keep serving while snapd prepares the new revision. The handoff reduces the interruption window, but it does not guarantee zero disruption. Queries may briefly fail while the service is restarted and the new revision takes over.

---

<a name="handle-configuration-migrations"></a>

## Handle configuration migrations

Pi-hole configuration exists in two related forms: snap configuration keys and FTL's `pihole.toml` file. The snap keeps these aligned through hooks and wrapper logic.

The snap `configure` hook handles snap-level keys. It can translate deprecated or renamed settings in snapd's configuration database before those values are applied to `pihole.toml`.

FTL handles its own configuration schema. When a new upstream release adds or changes `pihole.toml` fields, FTL can populate new defaults and migrate supported legacy values.

Database state follows a similar split. The snap can exercise gravity database generation during refresh, but FTL owns the internal operational database formats used by the running service.

---

<a name="validate-service-health"></a>

## Validate service health

Refresh validation is intentionally tied to service state. If FTL is active during a refresh, the `post-refresh` hook can validate local DNS resolution against the refreshed revision. If the service was disabled or stopped before the refresh, DNS validation is skipped to avoid treating an intentional stopped state as a failed upgrade.

The snap distinguishes between critical and non-critical refresh checks. A failed configuration hook or DNS health check while FTL is active can cause snapd to abort the refresh and roll back. A transient gravity update failure is treated as a warning because adlist downloads depend on upstream network availability and should not necessarily invalidate an otherwise healthy package revision.

---

<a name="preserve-recovery-points"></a>

## Preserve recovery points

The snap creates a pre-refresh archive of Pi-hole configuration data before migration code runs. This archive preserves files under `/etc/pihole`, including configuration and blocklist database state, while excluding the larger query-history database.

Snapd also supports manual snapshots through its native snapshot mechanism. These snapshots capture snap-managed state and can be restored independently of the package revision.

These recovery points serve different purposes. Pre-refresh archives provide a local safety net around automatic updates. Snap snapshots provide an operator-controlled backup mechanism for planned changes, migrations, and host moves. See [Backups and restores](./How-to:-backups-and-restores) for operational backup and restore procedures.

---

<a name="schedule-gravity-updates"></a>

## Schedule gravity updates

The Pi-hole snap updates its gravity blocklist database through a native snap timer. The packaged schedule runs weekly, using the snap service timer rather than a host cron job.

Snap application timers are part of the snap package metadata. They are not changed through `snap set` keys. When a deployment needs a different schedule, the supported customization point is a host `systemd` timer override for the generated snap timer unit.

See [Customize the gravity update schedule](./How-to:-customize-gravity-update-schedule) for the timer override procedure.
