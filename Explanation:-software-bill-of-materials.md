This page explains why the Pi-hole snap produces Software Bill of Materials artifacts, how those artifacts are generated, and how they relate to vulnerability analysis.

<details>
<summary>&ensp;TABLE OF CONTENTS<br><sup>&emsp;&ensp;&thinsp;&thinsp;CLICK TO EXPAND</sup><br></summary>

- **[Define the SBOM purpose](#define-the-sbom-purpose)**<br><sub>Record packaged components and metadata</sub><br>
- **[Generate package metadata](#generate-package-metadata)**<br><sub>Expose staged dependency information to scanners</sub><br>
- **[Enrich component data](#enrich-component-data)**<br><sub>Add licenses and dependency context</sub><br>
- **[Connect SBOMs to vulnerability analysis](#connect-sboms-to-vulnerability-analysis)**<br><sub>Use OSV scanning and VEX output</sub><br>
- **[Publish generated artifacts](#publish-generated-artifacts)**<br><sub>Expose dashboards and JSON documents</sub><br>

</details>

---

<a name="define-the-sbom-purpose"></a>

## Define the SBOM purpose

A Software Bill of Materials is a structured inventory of the components included in a software artifact. For the Pi-hole snap, the SBOM records staged operating system packages, package versions, library metadata, and licensing information for the compiled snap payload.

The SBOM is important because the snap bundles runtime dependencies into a read-only application image. Those dependencies are not managed by the host package manager after installation. A separate inventory is therefore needed to understand which libraries and packages are present in each snap revision.

---

<a name="generate-package-metadata"></a>

## Generate package metadata

Snapcraft stages the files required by the runtime payload, but package manager databases are not always preserved in a form that scanners can use. The build process injects filtered Debian package metadata into the snap during the prime stage so scanner tools can map staged files back to package names and versions.

The filtering step removes build-only packages that exist in the build environment but are not part of the final snap payload. This keeps the generated SBOM focused on runtime contents instead of the temporary toolchain used to create the package.

After the snap is built, the pipeline extracts the read-only filesystem and scans the extracted contents. This gives the SBOM generator access to staged libraries, FTL binaries, web assets, and the filtered package metadata.

---

<a name="enrich-component-data"></a>

## Enrich component data

The initial scan identifies components and versions, but not every Debian package exposes complete license information in the package status data. The pipeline enriches the generated SBOM by reading package copyright records and converting recognized license data into SPDX-style identifiers where possible.

The enrichment logic also accounts for components that are not represented cleanly by the package status database. Shared-library dependencies used by `pihole-FTL` can be correlated with staged packages, and web dependency metadata can be included when the relevant package files are present in the extracted snap tree.

This enrichment does not replace source-code review or complete static analysis. It improves the quality of the generated component inventory and makes downstream vulnerability and compliance tooling more useful.

---

<a name="connect-sboms-to-vulnerability-analysis"></a>

## Connect SBOMs to vulnerability analysis

The main vulnerability pipeline scans GitHub-built SBOMs with OSV data. The resulting findings are then evaluated against the snap runtime boundary: AppArmor confinement, seccomp restrictions, read-only packaging, and connected interfaces.

The project emits CycloneDX VEX documents for scanned artifacts. A VEX document records whether a vulnerability is considered exploitable, not affected, or still in triage, along with the justification used for that state.

Confinement analysis is intentionally conservative. Vulnerabilities that affect exposed DNS behavior, service availability, resource exhaustion, or host-reaching interfaces remain actionable even when the package is strictly confined.

---

<a name="publish-generated-artifacts"></a>

## Publish generated artifacts

The pipeline publishes SBOM and VEX output as machine-readable JSON artifacts and as dashboard data. GitHub-built `amd64` and `arm64` artifacts are covered by the main OSV gate. Launchpad-built architectures also emit SBOM artifacts, but they are outside the main OSV gate.

See [SBOM and VEX artifacts](./Reference:-SBOM-and-VEX-artifacts) for artifact names, dashboard locations, and local preview tooling.
