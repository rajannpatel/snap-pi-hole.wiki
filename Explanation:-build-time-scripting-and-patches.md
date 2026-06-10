This page explains the build-time scripting, source-level patches, and patch-rot guards implemented in `snapcraft.yaml` to make Pi-hole compatible with strict confinement.

<details>
<summary>&ensp;TABLE OF CONTENTS<br><sup>&emsp;&ensp;&thinsp;&thinsp;CLICK TO EXPAND</sup><br></summary>

- **[Sandbox compatibility challenge](#sandbox-compatibility-challenge)**<br><sub></sub><br>
- **[Build-time script patching](#build-time-script-patching)**<br><sub></sub><br>
- **[Patch-rot guards](#patch-rot-guards)**<br><sub></sub><br>
- **[Dynamic version propagation](#dynamic-version-propagation)**<br><sub></sub><br>

</details>

---

<a name="sandbox-compatibility-challenge"></a>
## Sandbox compatibility challenge

Inside a strictly confined sandbox, applications run in an isolated AppArmor and seccomp jail. The [Pi-hole snap](https://snapcraft.io/pihole-by-rajannpatel) cannot communicate directly with the host system manager (`systemd`) or execute privileged commands (like `chown`).

However, upstream Pi-hole internal shell scripts (such as `piholeLogFlush.sh`, `piholeDebug.sh`, and `gravity.sh`) contain hardcoded calls to `systemctl`, `service`, and `chown`, and make assumptions about filesystem paths like `/run/pihole-FTL.pid`. Running these scripts unmodified inside confinement leads to permissions failures and broken operations.

Rather than maintaining a full upstream fork of the Pi-hole bash scripts, the [snap](https://snapcraft.io/store) uses a build-time "patch-in-place" strategy during the `override-pull` stage of the `pi_hole` part.

### Confinement utility staging (Core26 AppArmor and PATH restrictions)

---
#### Shell scripting standards and integrity guards
---

To prevent runtime failure within strictly confined environments, the snap's custom launchers, hook scripts, and helper scripts adhere to a strict quality baseline:

* **Strict Error & Variable Handling (`set -eu`)**
  
   All runtime wrappers and hooks are configured with `set -eu` (or `set -euo pipefail` for Bash scripts). This enforces two behaviors:
   - `-e`: Immediate script termination upon any unhandled command failure.
   - `-u`: Treatment of unset variables as errors, preventing scripts from executing commands with incomplete paths or empty arguments.

* **Preventing Unquoted Variable Expansion**
  
   All variables susceptible to unquoted word-splitting or pathname expansion must be enclosed in double quotes. This prevents expansion bugs (e.g., handling spaces in filenames or paths) that could lead to unexpected behavior inside the sandbox.

* **Static Analysis with `shellcheck -x`**
  
   Every shell script inside the repository must pass ShellCheck validation. The linting rules run with the `-x` (check external commands/follow sources) flag enabled. This ensures that:
   - Sourced environment files and script dependencies are parsed and validated.
   - Script interactions with external utilities are checked for compatibility under the confined PATH.

* **YAML Structure Validation (`yamllint`)**
  
   To prevent syntax discrepancies or schema errors, `snapcraft.yaml` is validated automatically via `yamllint` (using `relaxed` configurations with `line-length` checks disabled) during pre-commit checks and CI validation.

### Confinement utility staging (Core26 AppArmor and PATH restrictions)

To run successfully under strict confinement on a `core26` base, the snap cannot rely on the host or the base snap for standard system command execution:

* **Rust-coreutils Execution Denials**
  
   In the `core26` base, standard utilities are provided by Rust-based coreutils (`uutils`) as symlinks into a single `multicall` binary under `/usr/lib/cargo/bin/coreutils/`. The default `snapd` AppArmor security profile template does not permit confined snaps to execute binaries in this path, and executing the symlinks themselves trips symlink-resolution denials.

   To bypass this, the FTL part's build step (`snap/local/build/ftl-override-build.sh`) resolves each required command and copies the `multicall` target into `$SNAP/usr/bin/` as an individually-named real file (the `multicall` dispatches on `argv[0]`, so a copy named `timeout` behaves as `timeout`). Standard shell commands (`mkdir`, `cp`, `rm`, `timeout`, `truncate`, `mktemp`, …) then execute cleanly from a path the sandbox permits.

> [!NOTE]
> This copy loop  -  not `stage-packages: coreutils`  -  is the source of the snap's coreutils. The `coreutils` package was investigated as a reproducible replacement (issue tracked during the June 2026 review) and **reclassified as insufficient**: building with the copy loop removed left `$SNAP/usr/bin` with no coreutils at all (the deb contributes only `usr/share/doc/coreutils` on `core26`), which breaks the patched upstream scripts that call `$SNAP/usr/bin/{timeout,truncate,mktemp}` by absolute path. Because the build step runs inside the pinned `core26` build instance, the copy is reproducible. A build-time guard in `ftl-override-build.sh` now fails the build if those binaries do not land, so this cannot silently regress.

* **Socket Status Checks (`ss`)**
  
   The `pihole status` script and `pihole snap-check` diagnostics call the socket statistics tool `ss`. Because snaps search the system PATH, and `ss` was not staged inside the snap, execution resolved to the host's `/usr/bin/ss` or the base's `/usr/bin/ss`, which is blocked by the AppArmor sandbox.
   
   To resolve this, the snap stages the `iproute2` package, bundling `ss` locally within the snap at `$SNAP/usr/sbin/ss`.

---

<a name="build-time-script-patching"></a>
## Build-time script patching

To adapt upstream source code for sandboxed execution under strict confinement, the build system employs a hybrid patching strategy during the `override-pull` stage (defined in `snap/local/build/pi-hole-override-pull.sh` and `ftl-override-pull.sh`):

* **Unified Patch Files (`.patch`)**
  
   File-specific logic modifications (such as service control interception or git feature neutralization) are maintained as unified patches under `snap/local/patches/` and `snap/local/patches/ftl/`. These are applied cleanly using the standard `patch --forward --strip=1` utility.
* **Global Stream Editing (`sed`)**
  
   System-wide replacements (such as hardcoded file path redirects or coreutils staging overrides) that span across multiple upstream files are handled via targeted `sed` operations.

<a name="service-control-redirection"></a>
### Service control redirection

* **`piholeLogFlush.sh`**
  
   Upstream script calls `service pihole-FTL [stop|restart|start]` to manage the DNS daemon. The snap replaces these with `snapctl [stop|restart|start] pihole-ftl`. This routes daemon operations through the snap daemon controller. The snap name is omitted (using `pihole-ftl` instead of `pihole.pihole-ftl`) to ensure commands remain valid even if the snap is installed under a custom name.
* **`piholeDebug.sh`**
  
   Upstream status queries are intercepted:
   - `systemctl is-active` and `service status` checks are replaced with `snapctl is-active pihole-ftl`.
   - Full service status print (`systemctl status --full --no-pager`) is diverted to display the output of `snapctl services pihole-ftl`.

<a name="pid-file-redirection"></a>
### PID file redirection

Upstream scripts look for the `pihole-FTL` PID file at `/run/pihole-FTL.pid` or `/var/run/pihole-FTL.pid`. Inside confinement, these directories are read-only.

The snap redirects all occurrences of these PID paths to `/etc/pihole/pihole-FTL.pid`. In the snap filesystem layout, `/etc/pihole` is bind-mounted to `$SNAP_DATA/etc/pihole`, which is writable by the FTL daemon and all snap CLI commands.

<a name="repository-files-and-database-migrations-redirection"></a>
### Repository files and database migrations redirection

Upstream `gravity.sh` and `database_migration/gravity-db.sh` expect the Pi-hole source repository files, database templates (`gravity.db.sql`, `gravity_copy.sql`), and schema migration scripts to be located at `/etc/.pihole/advanced/`. 

To satisfy this without maintaining forks, the build system replicates the entire `advanced/` directory structure under `/etc/.pihole/advanced/` inside the snap's installation area during the `override-build` stage. This path is then exposed to the confined snap environment by defining a read-only bind-mount layout in `snapcraft.yaml`:
```yaml
layout:
  /etc/.pihole:
    bind: $SNAP/etc/.pihole
```

<a name="web-dashboard-gravity-update-redirection"></a>
### Web dashboard gravity update redirection

Upstream `pihole-FTL`'s web server API endpoint handles the "Update Gravity" request by executing the `pihole` command at its standard hardcoded path: `/usr/local/bin/pihole`. 

To support this inside strict confinement without patching FTL's C binary, the snap maps `/usr/local/bin/pihole` to the sandboxed `launcher-pihole` wrapper script using a `bind-file` layout in `snapcraft.yaml` (using `bind-file` instead of `symlink` forces snapd to generate necessary AppArmor path exceptions for the execution):
```yaml
layout:
  /usr/local/bin/pihole:
    bind-file: $SNAP/bin/launcher-pihole
```
This ensures that API-driven gravity updates from the web admin dashboard are correctly routed to the wrapper script, inheriting the correct snap sandbox environment variables (such as `HOME` and `PATH`).

<a name="scope-and-variable-collision-resolution"></a>
### Scope and variable collision resolution

The upstream scripts define `readonly FTL_PID_FILE`. In nested bash subshells within the scripts, this read-only attribute causes variable scope collisions and errors. The build system strips the `readonly` modifier, leaving it as a mutable variable `FTL_PID_FILE`.

<a name="git-and-privileged-operation-neutralisation"></a>
### Git and privileged operation neutralisation

* **Git checks**
  
   `updatecheck.sh` calls the local `git` binary to check for updates. Since the git binary is excluded from the final snap payload, these calls are neutered to `true # git disabled inside snap`.
* **Privileged operations**
  
   Upstream scripts attempt to run `chown pihole:pihole` (in `gravity.sh`) and `chown "$USER":"${username}"` (in `piholeDebug.sh`). Because the `pihole` user does not exist in the snap environment and snaps execute as root, these operations are bypassed with `true`.

---

<a name="patch-rot-guards"></a>
## Patch-rot guards

Because the source is modified at build time, changes to upstream Pi-hole scripts could silently invalidate patch hunks or `sed` target strings. 

To prevent this "patch-rot":
* **Built-in Patch Guards**
  
   The `patch` utility is run with strict error handling, so any patch that fails to apply cleanly aborts the build immediately.
* **Grep Assertion Guards**
  
   For global stream edits (`sed`), the `override-pull` scriptlet includes strict `grep` assertion checks:

```bash
if grep -nF 'service pihole-FTL' advanced/Scripts/piholeLogFlush.sh; then
  echo "ERROR: piholeLogFlush.sh still references 'service pihole-FTL' after patch" >&2
  exit 1
fi
```

If any patched target string is still found in the source directory (excluding the internal `.git/` metadata directory) after the patches are applied, the build aborts immediately. This ensures that upstream changes are caught and addressed during build time rather than failing silently at runtime.

---

<a name="dynamic-version-propagation"></a>
## Dynamic version propagation

During the `override-build` stage of the `pi_hole` part, the snap dynamic versioning is generated dynamically:

1. **Tag resolution**
   
   The build script resolves the Git tags for `ftl`, `web`, and `pi_hole` components.
2. **Template generation**
   
   A versions template is generated at `advanced/Scripts/templates/versions` listing the exact versions and branch names for the build (e.g. `CORE_VERSION`, `WEB_VERSION`, `FTL_VERSION`).
3. **Registration**
   
   The snap version is registered using `craftctl set version`.
4. **Runtime seeding and updates**
   
   To ensure versions profile information is always present and matches the current snap version (even after refreshes/updates or container rebuilds), the versions template (`/opt/pihole/templates/versions`) is copied to `${SNAP_DATA}/etc/pihole/versions` in the following phases:
   - At installation time via the `install` snap hook.
   - At upgrade/refresh time via the `post-refresh` snap hook.
   - On every daemon startup via `launcher-ftl`.
   - On every CLI command invocation via `launcher-pihole`.

---

<a name="the-ftl-dirty-version-suffix"></a>
### The FTL "-dirty" version suffix

You may notice that running `pihole -v` or viewing the web dashboard reports the FTL version with a `-dirty` suffix (for example, `v6.6.2-dirty`).

* **Source-level Patches**
  
   During the snap build process, [Snapcraft](https://snapcraft.io/) pulls the official upstream FTL source repository and applies custom patches (described on this page) to make FTL compatible with the strict sandbox.

* **Git Working Directory State**
  
   Because files in the FTL repository are modified at build-time to integrate these sandboxing paths before compilation, the FTL build system detects that the Git working directory has uncommitted changes (using `git describe --dirty`). Consequently, the compiled FTL binary appends the `-dirty` suffix to its version string. This is expected behavior and indicates a strictly confined, snap-compatible build of FTL.
