This reference describes the SBOM and VEX artifacts produced for the Pi-hole snap, where they are published, and which local tooling can generate equivalent reports.

<details>
<summary>&ensp;TABLE OF CONTENTS<br><sup>&emsp;&ensp;&thinsp;&thinsp;CLICK TO EXPAND</sup><br></summary>

- **[Artifact types](#artifact-types)**<br><sub>SBOM, OSV report, and VEX document names</sub><br>
- **[Published locations](#published-locations)**<br><sub>GitHub Actions artifacts and dashboards</sub><br>
- **[Local preview tooling](#local-preview-tooling)**<br><sub>Repository script modes for generated reports</sub><br>
- **[Scanning tools](#scanning-tools)**<br><sub>Tools used with generated JSON documents</sub><br>

</details>

---

<a name="artifact-types"></a>

## Artifact types

| Artifact | Format | Purpose |
| --- | --- | --- |
| `sbom-<channel>-<arch>.json` | CycloneDX JSON | Lists components, versions, package metadata, and license information for a snap build. |
| `sbom-<arch>.json` | CycloneDX JSON | Dashboard convenience copy for the latest stable GitHub-built architecture. |
| OSV report JSON | JSON | Records known vulnerability matches from OSV scanning. |
| `vex-<channel>-<arch>.cdx.json` | CycloneDX 1.5 VEX JSON | Maps vulnerability findings to exploitability states and confinement analysis for scanned artifacts. |

The main vulnerability gate covers GitHub-built `amd64` and `arm64` artifacts. Launchpad builds for `armhf`, `ppc64el`, `riscv64`, and `s390x` emit SBOM artifacts, but they are not part of the main OSV gate.

---

<a name="published-locations"></a>

## Published locations

| Location | Contents |
| --- | --- |
| GitHub Actions run artifacts | Per-run SBOM artifacts such as `sbom-github-stable-amd64`, `sbom-github-edge-arm64`, and Launchpad SBOM artifacts. |
| `vulnerability-reports` artifact | OSV JSON reports and `vex-<channel>-<arch>.cdx.json` documents for scanned architectures. |
| Live SBOM Explorer | Published view of the latest successful SBOM dashboard at `https://rajannpatel.github.io/snap-pi-hole/sbom/`. |
| Live Vulnerability Dashboard | Published view of OSV and VEX outputs at `https://rajannpatel.github.io/snap-pi-hole/vulnerabilities/`. |

---

<a name="local-preview-tooling"></a>

## Local preview tooling

The repository contains `tests/scripts/local-preview.sh` for local report generation.

| Mode | Output |
| --- | --- |
| `kcov` | BATS unit test coverage report with dashboard styling. |
| `sbom` | Local CycloneDX SBOM generated from a built `.snap` file. |
| `vuln` | Local vulnerability dashboard using OSV Scanner or fallback mock data. |
| `all` | Coverage, SBOM, and vulnerability reports. |

---

<a name="scanning-tools"></a>

## Scanning tools

| Tool | Role |
| --- | --- |
| `syft` | Creates CycloneDX SBOM documents from extracted snap contents. |
| `grype` | Scans SBOM documents for known vulnerabilities. |
| `osv-scanner` | Queries the OSV database for vulnerability matches. |
| `jq` | Inspects generated JSON documents during local analysis. |
