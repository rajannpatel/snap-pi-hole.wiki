This page explains the automated Software Bill of Materials (SBOM) generation pipeline and how to access and verify SBOM documents.

<details>
<summary>&ensp;TABLE OF CONTENTS<br><sup>&emsp;&ensp;&thinsp;&thinsp;CLICK TO EXPAND</sup><br></summary>

- **[Software Bill of Materials (SBOM)](#software-bill-of-materials)**<br><sub>Introduction to the SBOM integration</sub><br>
- **[Architecture & generation pipeline](#architecture-generation-pipeline)**<br><sub>How the SBOM is compiled in the build matrix</sub><br>
- **[Accessing and downloading the SBOM and VEX](#accessing-and-downloading-the-sbom)**<br><sub>Where to find the generated JSON documents</sub><br>
- **[Verifying & scanning the SBOM](#verifying-scanning-the-sbom)**<br><sub>Using scanning tools to audit packages</sub><br>

</details>

---

<a name="software-bill-of-materials"></a>
## Software Bill of Materials (SBOM)

To maintain a secure and auditable packaging pipeline, the Pi-hole snap automatically generates and maintains a Software Bill of Materials (SBOM) for each release.

An SBOM is a structured record containing all components, package dependencies, library versions, and licensing metadata integrated within the compiled snap package.

---

<a name="architecture-generation-pipeline"></a>
## Architecture & generation pipeline

The SBOM is generated automatically on every push or release to the `main` branch using a multi-stage compilation, metadata injection, and license enrichment pipeline:

| Pipeline Stage | Action / Component | Input / Source | Output / Artifact | Purpose |
| :--- | :--- | :--- | :--- | :--- |
| **1. Metadata Injection** | `snapcraft` prime | `snapcraft.yaml` config | `.snap` SquashFS package | Bundles staged packages and injects compile-time `/var/lib/dpkg/status` into the snap payload. |
| **2. Extraction** | `unsquashfs` extraction | Compiled `.snap` file | Unpacked snap directory (`extracted-snap/`) | Extracts the read-only snap filesystem to make the `dpkg` status and package documentation directories readable on the runner. |
| **3. Cataloging Scan** | `syft` scan | Unpacked snap directory | Raw CycloneDX JSON (`sbom-<arch>.json`) | Inspects the directory using the `dpkg` cataloger to build a raw database of staged packages and versions. |
| **4. License Enrichment** | `enrich_sbom.py` parsing | Raw CycloneDX JSON | Enriched CycloneDX JSON | Traverses `/usr/share/doc/<package>/copyright` files using DEP-5 parsing and regex heuristics to inject missing package licenses dynamically. |
| **5. VEX Generation** | `summarize_osv_reports.py` | Confinement Analysis & SBOM | CycloneDX VEX JSON (`vex-<arch>.cdx.json`) | Translates the sandbox confinement analysis for detected CVEs into machine-readable exploitability states. |
| **6. Frontend Rendering** | Client-side Loader | Enriched CycloneDX JSON | Interactive Dashboard (`docs/sbom/`) | Loads and displays the completed SBOM dataset dynamically inside the Vanilla Framework-themed web client. |


### 1. Stage-Package Metadata Injection
Snaps are isolated filesystems containing only the binaries and configuration required for execution. By default, package manager databases (like `/var/lib/dpkg/status`) are discarded by Snapcraft. To ensure that scanning tools can resolve staged `.deb` dependency lists, the compile-time `dpkg` database is injected back into the snap payload.

To avoid including "ghost" build-time dependencies that exist only inside the build container but are never packaged (e.g. `gcc`, `cmake`, `git`), a filter script `filter_dpkg_status.py` is executed during the `prime` stage of the `wrappers` part in `snapcraft.yaml`:
```yaml
override-prime: |
  craftctl default
  python3 "$CRAFT_PROJECT_DIR/snap/local/build/filter_dpkg_status.py" "$SNAPCRAFT_PRIME"
```

The filter script cross-references every package inside the host's `/var/lib/dpkg/status` file against the staging/prime directories under `$SNAPCRAFT_PRIME/usr/share/doc/`. It preserves only packages that have their documentation or copyright folders staged inside the snap filesystem.

### 2. Unpacking the Snap
Since the resulting snap is a compressed read-only filesystem, the runner extracts it using `unsquashfs` to expose the staged OS libraries, FTL binaries, and web assets alongside the newly injected `/var/lib/dpkg/status` registry database.

### 3. `syft` Static Analysis
The extracted directory is scanned using the **[`syft`](https://github.com/anchore/syft)** package scanner. Because the `dpkg` status database is present in the filesystem, `syft`'s default `dpkg` cataloger parses the file and registers all staged system packages, their exact installed versions, and dependencies.

### 4. Runner-Side Dynamic License Enrichment
Many Debian packages do not register a `License` field inside `/var/lib/dpkg/status`. To resolve these without using hardcoded mappings, the runner-side helper script `enrich_sbom.py` dynamically extracts licenses from the package's copyright records inside the uncompressed snap tree (`usr/share/doc/<package>/copyright`):

- **DEP-5 Machine-Readable Parsing**

   Searches the copyright file for standard DEP-5 header blocks (e.g. `License: <license_id>`).

- **Heuristic Keyword Classification**

   If no DEP-5 header is present, it scans the copyright text using regular expression patterns for common legal statements (GPL, LGPL, MIT, Apache, BSD, MPL, OpenSSL, `zlog`) to output the correct SPDX license identifier.

- **Dynamic Web Frontend Dependency Discovery**

   Reads `var/www/html/admin/package.json` from the extracted snap and injects all npm package `dependencies` as library components. Versions are normalized by stripping leading `^`, `~`, `>=`, `=` characters, and a proper `purl` is generated for each package.

- **FTL Embedded Dependency Discovery**

   Executes `ldd` on the `pihole-FTL` binary to enumerate shared‑library dependencies. For each library, the script resolves the version from the injected `dpkg/status` file, falling back to parsing `changelog.Debian.gz` when the status entry is missing.

- **Version Resolution Fallback**

   When a package is absent from `dpkg/status`, `enrich_sbom.py` parses the first line of the package’s `changelog.Debian.gz` (format `pkgname (version)`) to obtain the version number.

- **Stem‑Matching License Lookup**

   If a direct doc‑directory match fails, the script attempts stem‑matching: it strips a leading `lib` prefix and any numeric suffix from the package name, then matches the resulting stem against candidate doc directories (e.g., `libcurl4` → `curl`).

- **License Guard**

   Components that already contain a non‑empty, non‑`NONE` license entry are not overwritten during enrichment, preserving accurate SPDX identifiers.

- **Execution**

   Run directly on the runner right after the `syft` scan:

   ```bash
   python3 snap/local/build/enrich_sbom.py sbom-${{ matrix.arch }}.json extracted-snap
   ```

### 5. `SBOM` Output & Dashboard Presentation
The scanner outputs the results as a standard **`CycloneDX` JSON** document named `sbom-amd64.json` or `sbom-arm64.json`. These documents are consumed by the interactive **SBOM Explorer** dashboard in `docs/sbom/index.html` which is styled using Canonical's **Vanilla Framework** design system.

---

<a name="accessing-and-downloading-the-sbom"></a>
## Accessing and downloading the SBOM and VEX

The generated SBOM and VEX documents are kept alongside each CI run:

1. **GitHub Actions Artifacts**
   * Navigate to the **Actions** tab of the `snap-pi-hole` repository.
   * Click on the workflow run corresponding to the push or release.
   * Scroll down to the **Artifacts** section.
   * Download the `sbom-amd64`, `sbom-arm64`, or `vulnerability-reports` (containing `vex-<arch>.cdx.json`) zip packages.

2. **Release/Dashboard Assets**
   * For tagged releases, the SBOM JSON files are uploaded directly to the release page.
   * The live [Vulnerability Dashboard](https://rajannpatel.github.io/snap-pi-hole/vulnerabilities/) provides direct links to download the `.cdx.json` VEX document for each architecture.

---

<a name="verifying-scanning-the-sbom"></a>
## Verifying & scanning the SBOM

Once you download the `sbom-<arch>.json` file, you can audit the snap's contents or check for security vulnerabilities.

### 1. Perform Vulnerability Scanning
You can run vulnerability scanners like **[`grype`](https://github.com/anchore/grype)** directly against the JSON file to detect known Common Vulnerabilities and Exposures (CVE) entries within the snap's staging layer:

```bash
# Scan the SBOM file
grype sbom-amd64.json
```

### 2. Inspect Staged Library Versions
You can parse the `CycloneDX` JSON to list all operating system packages built into the snap:

```bash
# Extract the list of packages and versions using jq
jq '.components[] | {name: .name, version: .version}' sbom-amd64.json
```

### 3. Vulnerability Exploitability eXchange (VEX)
In addition to the static SBOM, the pipeline emits a companion CycloneDX 1.5 VEX JSON document (`vex-<arch>.cdx.json`) mapping the snap's confinement analysis to standard VEX states. This lets automated compliance tools programmatically ingest the sandbox exploitability status.

For example, you can query all vulnerabilities and their VEX analysis states, justifications, and responses:
```bash
# View VEX states, justifications, and details
jq '.vulnerabilities[] | {id: .id, state: .analysis.state, justification: .analysis.justification, response: .analysis.response}' vex-amd64.cdx.json
```

## Local Previewing and Testing
A helper script `tests/scripts/local-preview.sh` is provided in the repository to generate BATS unit test coverage reports (using `kcov`), Software Bill of Materials (SBOM) reports, and Security Vulnerability reports locally.

- **Run BATS Coverage (`kcov`)**

   Executes BATS unit tests through `kcov` locally and applies the Vanilla Framework CSS stylesheet overrides:
   ```bash
   ./tests/scripts/local-preview.sh kcov
   ```

- **Generate local SBOM**

   Extracts the local `.snap` file, generates the CycloneDX JSON using `syft`, and runs the dynamic license enrichment step:
   ```bash
   ./tests/scripts/local-preview.sh sbom
   ```

- **Generate Vulnerability Report**

   Runs `osv-scanner` (or uses a realistic fallback mock dataset) to compile the vulnerability dashboard containing both actionable and unpatched vulnerabilities:
   ```bash
   ./tests/scripts/local-preview.sh vuln
   ```

- **Run all steps**

   Generates the coverage report, the SBOM report, and the vulnerability report:
   ```bash
   ./tests/scripts/local-preview.sh all
   ```


