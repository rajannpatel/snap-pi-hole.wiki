This document explains the CI/CD pipelines, release [channels](https://snapcraft.io/docs/channels), and the process for updating and promoting the [Pi-hole snap](https://snapcraft.io/pihole-by-rajannpatel).

<details>
<summary>&ensp;TABLE OF CONTENTS<br><sup>&emsp;&ensp;&thinsp;&thinsp;CLICK TO EXPAND</sup><br></summary>

- **[Upstream updates](#upstream-updates)**<br><sub>GitHub Actions cron job</sub><br>
- **[The CI/CD pipeline](#the-cicd-pipeline)**<br><sub>Build and release pipeline</sub><br>
- **[Stable and edge release workflow](#stable-and-edge-release-workflow)**<br><sub>Automated delivery model</sub><br>

</details>

---

<a name="upstream-updates"></a>
## Upstream updates

A GitHub Actions workflow (`track-upstream-releases.yml`) runs every 3 hours to check the upstream stable branch commits for `pi-hole/FTL`, `pi-hole/pi-hole`, and `pi-hole/web`. If a branch tip changes, it opens a pull request that updates each `snapcraft.yaml` part's `source-commit`. The workflow records human-readable release labels in the PR body, but the build itself is pinned by commit rather than by `source-tag`.

When that PR is merged to `main`, it triggers the primary CI/CD pipeline. Stable builds select upstream `master` commits; edge builds select upstream `development` commits at build time.

<a name="the-cicd-pipeline"></a>
## The CI/CD pipeline

The project uses a primary GitHub Actions workflow (`cicd.yml`) plus a decoupled Launchpad workflow (`launchpad-builds.yml`). The main workflow triggers on pushes, pull requests, and manual runs for the `main` branch.

1. **Linting and unit tests**

   Validates all shell scripts and hooks using `shellcheck` and runs `bats` unit tests.
2. **Build**

   Compiles the [snap](https://snapcraft.io/store) for `amd64` and `arm64` on GitHub-hosted Ubuntu 26.04 LTS runners. Both `stable` and `edge` channel payloads are built.
3. **SBOM and vulnerability reporting**

   Generates CycloneDX SBOMs with `syft`, enriches them, and scans the GitHub-built SBOMs with OSV-Scanner. Known vulnerability matches are reported as warnings and published; scanner execution failures fail the job.
4. **Smoke testing**

   Executes an end-to-end testing suite for the GitHub-built `amd64` and `arm64` snaps that validates AppArmor confinement, local DNS resolution, web UI health, gravity updates, `snap set` propagation, and over-the-top refresh behavior.
5. **Distribution compatibility testing**

   Installs the `amd64` snap artifact across the distribution matrix for both stable and edge channels: Ubuntu LTS, Ubuntu daily/devel, Ubuntu Core, Debian, Debian stable, Fedora, Rocky Linux, AlmaLinux, openSUSE Leap, openSUSE Tumbleweed, and Arch Linux. This is cross-distribution install/diagnostic coverage for one architecture; it is not a six-architecture runtime matrix.
6. **Publish GitHub-built snaps**

   On pushes to `main`, the GitHub-built `amd64` and `arm64` snaps are uploaded to either `latest/stable` or `latest/edge` according to the build matrix channel.

### Launchpad architecture builds

The remaining Ubuntu architectures (`armhf`, `ppc64el`, `riscv64`, and `s390x`) are built by `launchpad-builds.yml` using [`snapcraft remote-build`](https://snapcraft.io/docs/remote-build). This workflow is triggered after the main CI workflow completes, with a preflight step that checks the completed CI jobs and ignores distribution-test flakiness. It restores Launchpad credentials, uses a full-history checkout because remote-build rejects shallow clones, builds one architecture per matrix job, generates per-architecture SBOMs, and uploads/publishes those snaps to the matching stable or edge channel.

Launchpad builds are intentionally decoupled from the main vulnerability scan and Pages deployment. Slow remote-build queues should not block the amd64/arm64 security gate or the publication of the dashboard snapshot.

<a name="stable-and-edge-release-workflow"></a>
## Stable and edge release workflow

The project publishes directly to target channels. It does not use a manual beta/candidate promotion workflow.

This delivery model features the following characteristics:

* **Automatic Upstream Syncing**

   Stable branch updates are detected by the 3-hourly tracker. Edge builds follow upstream development branch commits during the build matrix. Once a revision is published to the channel a user tracks, snapd's background [refresh mechanism](https://snapcraft.io/docs/managing-updates) can deliver it automatically.

* **Continuous Integration Guardrails**

   Before GitHub-built revisions are released, they must pass linting, unit tests, architecture smoke tests, and the workflow security/reporting jobs. Launchpad revisions for the other architectures are gated by the Launchpad preflight and their own remote-build success.

* **Multi-Architecture Support**

   Builds for primary architectures (`amd64` and `arm64`) are released from the primary pipeline. Other supported architectures (`armhf`, `ppc64el`, `riscv64`, and `s390x`) are built asynchronously on the Launchpad build farm and published to the matching `latest/stable` or `latest/edge` channel when complete.

* **No Manual Promotion**

   By automating the publishing step directly to stable and edge channels, maintainers do not need to run manual promotion workflows for normal releases.
