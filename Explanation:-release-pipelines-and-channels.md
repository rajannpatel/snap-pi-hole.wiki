This document explains the CI/CD pipelines, release channels, and the process for updating and promoting the [Pi-hole snap](https://snapcraft.io/pihole-by-rajannpatel).

<details>
<summary>&ensp;TABLE OF CONTENTS<br><sup>&emsp;&ensp;&thinsp;&thinsp;CLICK TO EXPAND</sup><br></summary>

- **[Upstream updates](#upstream-updates)**<br><sub>GitHub Actions cron job</sub><br>
- **[The CI/CD pipeline](#the-cicd-pipeline)**<br><sub>Build and release pipeline</sub><br>
- **[Straight to Stable release workflow](#straight-to-stable-release-workflow)**<br><sub>Automated delivery model</sub><br>

</details>

---

<a name="upstream-updates"></a>
## Upstream updates

A GitHub Actions workflow (`track-upstream-releases.yml`) runs daily to check for new releases in the upstream Pi-hole repositories (`pi-hole/FTL`, `pi-hole/pi-hole`, and `pi-hole/web`). If a new release is found, it automatically creates a Pull Request to update the `snapcraft.yaml` with the latest tags. When this PR is merged to `main`, it automatically triggers the primary CI/CD pipeline.

<a name="the-cicd-pipeline"></a>
## The CI/CD pipeline

The project utilizes a single, unified GitHub Actions workflow (`cicd.yml`) to handle building, testing, and releasing. It triggers automatically on every push to the `main` branch.

1. **Linting and unit tests**

   Validates all shell scripts and hooks using `shellcheck` and runs `bats` unit tests.
2. **Build**

   Compiles the [snap](https://snapcraft.io/store) for supported architectures (`amd64` and `arm64` via GitHub runners).
3. **Smoke testing**

   Executes a rigorous end-to-end testing suite that validates AppArmor confinement, local DNS resolution, web UI health, gravity updates, and over-the-top data migrations.
4. **Publish to Snap Store**

   If all tests pass, the built snaps are released directly to the Snap Store.

<a name="straight-to-stable-release-workflow"></a>
## Straight to Stable release workflow

The project uses a **"straight to stable"** release workflow. Instead of routing builds through developmental channels (such as `edge`, `beta`, or `candidate`) or requiring manual maintainer promotion, every successful run of the CI/CD pipeline on the `main` branch publishes the snap directly to the **`latest/stable`** channel.

This delivery model features the following characteristics:

* **Automatic Upstream Syncing**

   When upstream releases stable updates, they are automatically detected by the daily tracker, which triggers the build, test, and release process. Once published to `latest/stable`, the snap will update on user devices automatically via `snapd`'s background refresh mechanism.

* **Continuous Integration Guardrails**

   Before any build is released to `latest/stable`, it must pass the comprehensive test suite (linting, unit tests, multi-architecture smoke testing, and distribution compatibility checks). This guarantees that only fully verified builds reach the stable channel.

* **Multi-Architecture Support**

   Builds for primary architectures (`amd64` and `arm64`) are released immediately via the primary pipeline. Other supported architectures (`armhf`, `ppc64el`, `riscv64`, and `s390x`) are built asynchronously on the Launchpad build farm via `launchpad-builds.yml` and are similarly published directly to the `latest/stable` channel upon completion.

* **No Manual Promotion**

   By automating the publishing step directly to the `stable` channel, maintainers do not need to manually promote revisions or run manual promotion workflows.
