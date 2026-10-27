This page explains why the Pi-hole snap patches upstream source at build time and how those changes make upstream Pi-hole compatible with strict confinement.

<details>
<summary>&ensp;TABLE OF CONTENTS<br><sup>&emsp;&ensp;&thinsp;&thinsp;CLICK TO EXPAND</sup><br></summary>

- **[Adapt upstream assumptions](#adapt-upstream-assumptions)**<br><sub>Replace host-centric behavior with snap-safe behavior</sub><br>
- **[Patch scripts at build time](#patch-scripts-at-build-time)**<br><sub>Use targeted patches and stream edits</sub><br>
- **[Stage required utilities](#stage-required-utilities)**<br><sub>Provide commands that confinement allows to execute</sub><br>
- **[Guard against patch drift](#guard-against-patch-drift)**<br><sub>Fail builds when upstream assumptions change</sub><br>
- **[Propagate component versions](#propagate-component-versions)**<br><sub>Expose source labels inside the runtime</sub><br>

</details>

---

<a name="adapt-upstream-assumptions"></a>

## Adapt upstream assumptions

Upstream Pi-hole scripts assume a mutable host installation. They can call the host service manager, change file ownership, read local Git metadata, and use fixed paths such as `/run/pihole-FTL.pid` or `/usr/local/bin/pihole`.

Those assumptions do not hold inside a strictly confined snap. The snap cannot manage arbitrary host services, cannot write to read-only host paths, and cannot depend on a mutable upstream checkout being present at runtime.

Build-time adaptation keeps the runtime close to upstream Pi-hole while replacing operations that conflict with confinement. The goal is not to fork Pi-hole behavior broadly, but to redirect host-centric actions to snap-managed paths and snapd service controls.

---

<a name="patch-scripts-at-build-time"></a>

## Patch scripts at build time

The snap uses two complementary patching methods during the Snapcraft build:

- Unified patch files

   File-specific changes are stored as patch files. These cover targeted script changes and FTL source compatibility adjustments.

- Targeted stream edits

   Repeated path or command substitutions are applied across upstream files when a narrow patch file would be harder to maintain.

The patched behavior falls into several categories:

- Service control calls are redirected from host tools such as `systemctl` and `service` to snapd-aware service operations.
- PID files are redirected from `/run` and `/var/run` into writable snap data.
- Repository template paths required by gravity database updates are provided inside the snap through read-only layouts.
- Dashboard-triggered calls to `/usr/local/bin/pihole` are routed through the confined CLI wrapper.
- Host ownership (`chown`) and privilege-drop (`sudo -u pihole`, `su -s /bin/sh pihole`) operations that require a traditional `pihole` user are neutralized inside the snap runtime, where services and CLI wrappers execute as `root` inside the snap's mount and seccomp sandbox.
- FTL compatibility changes account for library versions and privilege behavior in the selected snap base.

For runtime command behavior, see [CLI wrapper commands](./Reference:-CLI-wrapper-commands).

---

<a name="stage-required-utilities"></a>

## Stage required utilities

Strict confinement also affects common system utilities. A script that calls `ss`, `timeout`, or `mktemp` cannot assume that the host binary is executable inside the snap sandbox.

The snap therefore stages or copies required utility binaries into paths that the generated AppArmor profile permits. This keeps diagnostics and helper scripts self-contained inside the snap payload.

This is especially relevant on the `core26` base. Some standard utilities are represented by a shared command dispatcher. The snap build resolves the required command entry points and places executable copies in the snap payload so patched upstream scripts can call predictable paths at runtime.

---

<a name="guard-against-patch-drift"></a>

## Guard against patch drift

Build-time patching introduces a maintenance risk: upstream Pi-hole can change a script in a way that makes an existing patch incomplete or obsolete.

The build includes guard checks to make those failures visible. Patch application fails when a patch no longer applies cleanly. Additional assertions verify that important host-centric strings were actually removed or replaced after stream edits run.

These guards move failures to build time. Without them, a snap revision could build successfully while retaining an upstream command that fails only when a user runs a specific feature inside confinement.

---

<a name="propagate-component-versions"></a>

## Propagate component versions

The snap is assembled from multiple upstream components. The build records human-readable version labels for FTL, the Pi-hole scripts, and the web interface, then exposes those labels through runtime version files.

This matters because the snap pins upstream source by commit. A commit may not correspond exactly to a release tag, especially on edge builds. The generated version metadata keeps the runtime and dashboard aligned with the exact component sources used for that snap revision.

FTL may report a `-dirty` suffix because the build applies source patches before compilation. In this context, `-dirty` indicates that the upstream source tree was modified to support strict confinement before the binary was built. It does not by itself indicate an uncontrolled local change.
