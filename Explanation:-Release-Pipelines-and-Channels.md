This document explains the CI/CD pipelines, release channels, and the process for updating and promoting the Pi-hole snap.

## Upstream updates
A GitHub Actions workflow runs daily to check for new releases in the upstream Pi-hole repositories (`pi-hole/FTL`, `pi-hole/pi-hole`, and `pi-hole/web`). If a new release is found, it automatically creates a Pull Request to update the `snapcraft.yaml` with the latest tags. When this PR is merged to `main`, it triggers a new rebuild in the edge pipeline.

## Release channels and pipelines

The Pi-hole snap utilizes the standard Snap Store channel structure (`edge`, `beta`, `candidate`, `stable`). The channels are populated automatically via GitHub Actions workflows:

### Edge channel (`latest/edge`)
- **Purpose**

   The bleeding edge. Contains the latest development commits.
- **Pipeline**

   `edge.yml`
- **Trigger**

   Every push to the `main` branch.
- **Process**

   Code is linted, built, and subjected to a rigorous end-to-end smoke test. This test validates AppArmor confinement, local DNS resolution, web UI health, gravity updates, and over-the-top data migrations. If all tests pass, the snap is automatically published to the `latest/edge` channel.

### Beta channel (`latest/beta`)
- **Purpose**

   Versioned snapshots ready for broader testing before a production release.
- **Pipeline**

   `release.yml`
- **Trigger**

   Pushing a version tag (e.g., `v1.0.0`) to the repository.
- **Process**

   Identical linting, building, and testing as the edge pipeline. Upon passing, the resulting snap is automatically published to the `latest/beta` channel.

### Candidate and stable channels (`latest/candidate`, `latest/stable`)
- **Purpose**

   `candidate` is for final pre-release validation. `stable` is the production-ready release used by the general public.
- **Pipeline**

   `promote.yml`
- **Trigger**

   Manual trigger via the GitHub Actions UI (`workflow_dispatch`).
- **Process**

   New code is **never** built directly into the `candidate` or `stable` channels. Instead, a known-good revision that has already survived testing in `beta` is explicitly promoted. To publish a new stable release, a maintainer manually triggers the `Promote Pipeline`, providing the specific snap store revision ID and specifying `latest/stable` as the target channel.
