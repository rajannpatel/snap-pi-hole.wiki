This page outlines the lifecycle of a Pi-hole snap release, explaining how new upstream code flows from development into production, and how you can actively participate in testing.

<details>
<summary>&ensp;TABLE OF CONTENTS<br><sup>&emsp;&ensp;&thinsp;&thinsp;CLICK TO EXPAND</sup><br></summary>

- **[THE CHANNEL ARCHITECTURE](#the-channel-architecture)**<br><sub>EDGE, BETA, CANDIDATE, AND STABLE</sub><br>
- **[UPSTREAM TRACKING](#upstream-tracking)**<br><sub>HOW THE SNAP FOLLOWS PI-HOLE</sub><br>
- **[COMMUNITY QA & PROMOTION](#community-qa--promotion)**<br><sub>HOW TO TEST AND REQUEST PROMOTIONS</sub><br>

</details>

---

<a name="the-channel-architecture"></a>
## THE CHANNEL ARCHITECTURE

Unlike traditional `apt` distributions where everyone receives the same binary, the Snap Store uses "Channels" to separate users by their risk tolerance. The Pi-hole snap employs all four standard channels to enforce a gated, zero-regression deployment pipeline.

| Channel | Purpose | Stability Risk |
|---------|---------|----------------|
| **`latest/edge`** | The bleeding edge. Built nightly directly from the `main` branch of this repository. It tracks the newest unreleased packaging changes and upstream development. | High |
| **`latest/beta`** | The Release Candidate. When upstream Pi-hole cuts an official tag (e.g., `v6.6.2`), or we branch a packaging hotfix, it goes here first. | Moderate |
| **`latest/candidate`** | The Holding Pen. Used internally by maintainers to stage a binary for final validation before pushing to production. | Low |
| **`latest/stable`** | The Production Enterprise release. Only the most thoroughly tested binaries survive the promotion gates to reach this channel. | Zero |

<a name="upstream-tracking"></a>
## UPSTREAM TRACKING

The Pi-hole snap uses an automated tracking pipeline to ensure the packaging stays synchronized with the upstream `pi-hole/FTL` repository. 

1. **Detection**: A cron job detects when Pi-hole cuts a new upstream release.
2. **Edge Build**: The bot updates `snapcraft.yaml` and merges the change to `main`. This triggers an automatic build and push to `latest/edge`.
3. **The Gating Constraint**: **We never automatically push upstream code to `stable`**. Even if the code compiles perfectly, automated pipelines cannot detect subtle logical bugs (like a broken Web UI button or an overly aggressive adlist parser). All promotions from `edge` or `beta` up to `stable` require human verification.

<a name="community-qa--promotion"></a>
## COMMUNITY QA & PROMOTION

Because promotions require human verification, we rely heavily on power users and the community to test the `edge` and `beta` channels!

If you want to help test the next version of Pi-hole:
```bash
# Switch your installation to the beta channel
sudo snap refresh pihole --channel=latest/beta
```

### Requesting a Promotion
If you have been running a binary on `edge` or `beta` for a few days and everything is working perfectly, you can actively request that the maintainers promote it to `stable` for everyone else!

1. Go to the [GitHub Issues](https://github.com/rajannpatel/snap-pi-hole/issues) page.
2. Click **New Issue** and select the **Promotion Request** template.
3. Fill out the mandatory **Verification Checklist** (verifying DNS, DHCP, Web UI, and AppArmor).
4. A maintainer will review your checklist and trigger the automated GitHub Action to seamlessly promote that exact binary to the higher channel without recompiling it!
