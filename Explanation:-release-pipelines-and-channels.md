This document explains the CI/CD pipelines, release channels, and the process for updating and promoting the [Pi-hole snap](https://snapcraft.io/pihole-by-rajannpatel).

<details>
<summary>&ensp;TABLE OF CONTENTS<br><sup>&emsp;&ensp;&thinsp;&thinsp;CLICK TO EXPAND</sup><br></summary>

- **[UPSTREAM UPDATES](#upstream-updates)**<br><sub>GITHUB ACTIONS CRON JOB</sub><br>
- **[THE PUBLISH PIPELINE](#the-publish-pipeline)**<br><sub>BUILD AND DYNAMIC ROUTING</sub><br>
- **[MANUAL PROMOTIONS](#manual-promotions)**<br><sub>EXPLICIT CHANNEL OVERRIDES</sub><br>

</details>

---

<a name="upstream-updates"></a>
## Upstream updates

A GitHub Actions workflow runs daily to check for new releases in the upstream Pi-hole repositories (`pi-hole/FTL`, `pi-hole/pi-hole`, and `pi-hole/web`). If a new release is found, it automatically creates a Pull Request to update the `snapcraft.yaml` with the latest tags. When this PR is merged to `main`, it automatically triggers the primary publish pipeline.

<a name="the-publish-pipeline"></a>
## The publish pipeline

The project utilizes a single, unified GitHub Actions workflow (`publish.yml`) to handle building, testing, and releasing. It triggers automatically on every push to the `main` branch.

1. **Linting and unit tests**

   Validates all shell scripts and hooks using `shellcheck` and runs `bats` unit tests.
2. **Build**

   Compiles the [snap](https://snapcraft.io/store) for supported architectures (`amd64` and `arm64` via GitHub runners).
3. **Smoke testing**

   Executes a rigorous end-to-end testing suite that validates AppArmor confinement, local DNS resolution, web UI health, gravity updates, and over-the-top data migrations.
4. **Dynamic routing**

   If all tests pass, the pipeline dynamically determines which Snap Store channels to publish to by parsing the upstream version string from the snap package:
   * **`latest/edge`**

      Development builds containing `-alpha` or post-tag commit hashes (e.g., `-g`).
   * **`latest/beta`**

      Pre-release builds containing `-beta`.
   * **`latest/candidate`**

      Release candidates containing `-rc`.
   * **`latest/stable`**
   
      Clean release tags (e.g., `v6.4.2`). The pipeline automatically publishes stable releases to all channels (stable, candidate, beta, and edge) simultaneously.

<a name="manual-promotions"></a>
## Manual promotions

While the publish pipeline handles automated routing based on semantic versioning, maintainers can also use the **Promote pipeline** (`promote.yml`). 

Triggered manually via the GitHub Actions UI, this workflow allows a maintainer to explicitly promote a known-good snap revision from one channel (e.g., `candidate`) to another (e.g., `stable`) without requiring a fresh rebuild.
