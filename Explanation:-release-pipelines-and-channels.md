This page explains how upstream Pi-hole changes become snap revisions, how the project uses stable and edge channels, and how architecture builds are split between GitHub Actions and Launchpad.

<details>
<summary>&ensp;TABLE OF CONTENTS<br><sup>&emsp;&ensp;&thinsp;&thinsp;CLICK TO EXPAND</sup><br></summary>

- **[Track upstream changes](#track-upstream-changes)**<br><sub>Follow Pi-hole source repositories by commit</sub><br>
- **[Build and validate revisions](#build-and-validate-revisions)**<br><sub>Run tests, scans, and smoke checks</sub><br>
- **[Separate architecture build paths](#separate-architecture-build-paths)**<br><sub>Use GitHub Actions and Launchpad builders</sub><br>
- **[Publish stable and edge channels](#publish-stable-and-edge-channels)**<br><sub>Deliver revisions directly to tracked channels</sub><br>

</details>

---

<a name="track-upstream-changes"></a>

## Track upstream changes

The snap is built from upstream Pi-hole repositories for FTL, the CLI scripts, and the web interface. The project tracks those sources by commit, not only by release tag. Commit pinning makes builds reproducible because each snap revision points to an exact upstream source state.

A scheduled workflow checks the upstream stable branches for changes. When a tracked branch tip changes, the workflow opens a pull request that updates the relevant `source-commit` values in `snapcraft.yaml`. The pull request records human-readable upstream labels, but the build remains pinned to source commits.

Edge builds follow upstream development branch commits during the build matrix. Stable builds follow upstream stable branch commits.

---

<a name="build-and-validate-revisions"></a>

## Build and validate revisions

The main CI workflow validates each candidate revision before publication. Its responsibilities include static analysis, unit tests, snap builds, SBOM generation, vulnerability scanning, runtime smoke tests, and cross-distribution installation checks.

The smoke tests exercise the packaged snap rather than only the source tree. They validate confinement behavior, DNS resolution, web UI availability, gravity updates, snap configuration propagation, and refresh behavior for the GitHub-built artifacts.

Distribution compatibility testing installs the `amd64` artifact across a representative Linux matrix. This confirms that snap installation and diagnostics work across supported distributions, but it is not a complete runtime test for every CPU architecture.

---

<a name="separate-architecture-build-paths"></a>

## Separate architecture build paths

GitHub-hosted runners build and validate the primary `amd64` and `arm64` artifacts. These artifacts are also the primary inputs for the main vulnerability gate and dashboard publication flow.

Launchpad remote builders produce the remaining Ubuntu architectures: `armhf`, `ppc64el`, `riscv64`, and `s390x`. That workflow is decoupled from the main GitHub-built security gate so remote-builder queue time does not block publication of the primary dashboard snapshot.

Launchpad builds still publish architecture-specific snap revisions and emit SBOM artifacts. The separation is a pipeline design choice, not a difference in supported runtime status.

---

<a name="publish-stable-and-edge-channels"></a>

## Publish stable and edge channels

The project publishes directly to `latest/stable` and `latest/edge`. It does not use a routine manual beta or candidate promotion process.

The stable channel receives revisions that follow upstream stable source commits and pass the required project gates. The edge channel receives revisions that follow upstream development commits and is intended for earlier validation of incoming upstream changes.

Once a revision is published to a channel, snapd can deliver it automatically to systems tracking that channel. The refresh behavior is described in [Refresh behavior and updates](./Explanation:-refresh-behavior-and-updates).
