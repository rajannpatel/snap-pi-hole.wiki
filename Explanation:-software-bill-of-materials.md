This page explains the automated Software Bill of Materials (SBOM) generation pipeline and how to access and verify SBOM documents.

<details>
<summary>&ensp;TABLE OF CONTENTS<br><sup>&emsp;&ensp;&thinsp;&thinsp;CLICK TO EXPAND</sup><br></summary>

- **[Software Bill of Materials (SBOM)](#software-bill-of-materials)**<br><sub>Introduction to the SBOM integration</sub><br>
- **[Architecture & generation pipeline](#architecture-generation-pipeline)**<br><sub>How the SBOM is compiled in the build matrix</sub><br>
- **[Accessing and downloading the SBOM](#accessing-and-downloading-the-sbom)**<br><sub>Where to find the generated JSON documents</sub><br>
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

The SBOM is generated automatically on every push or release to the `main` branch:

```mermaid
graph TD
    A[Push to main] --> B[GitHub Actions Runner]
    B --> C[Compile Snap via Snapcraft]
    C --> D[Unsquash Snap Package]
    D --> E[Scan Directory via syft]
    E --> F[Generate CycloneDX JSON SBOM]
    F --> G[Upload as Build Artifact]
    F --> H[Publish alongside release assets]
```

1. **Snap Compilation**
   
   The workflow compiles the SquashFS `.snap` package using Snapcraft inside the standard build job for each target architecture (`amd64` and `arm64`).

2. **Unpacking the Snap**
   
   Since the resulting snap is a compressed read-only filesystem, the runner extracts it using `unsquashfs` to expose the staged OS libraries, FTL binaries, and web assets.

3. **`syft` Static Analysis**
   
   The extracted files are scanned using the **[`syft`](https://github.com/anchore/syft)** package scanner. The tool identifies:
   * Staged OS packages (`stage-packages` like `libssl`, `libuv`, `libgmp`).
   * Compiled FTL binaries and associated libraries.
   * Node/Web administrative package dependencies.

4. **`SBOM` Output Format**
   
   The scanner outputs the results as a standard **`CycloneDX` JSON** document named `sbom-amd64.json` or `sbom-arm64.json`.

---

<a name="accessing-and-downloading-the-sbom"></a>
## Accessing and downloading the SBOM

The generated SBOMs are kept alongside each CI run:

1. **GitHub Actions Artifacts**
   * Navigate to the **Actions** tab of the `snap-pi-hole` repository.
   * Click on the workflow run corresponding to the push or release.
   * Scroll down to the **Artifacts** section.
   * Download the `sbom-amd64` or `sbom-arm64` zip package.

2. **Release Assets**
   * For tagged releases, the SBOM JSON files are uploaded directly to the release page.

---

<a name="verifying-scanning-the-sbom"></a>
## Verifying & scanning the SBOM

Once you download the `sbom-<arch>.json` file, you can audit the snap's contents or check for security vulnerabilities.

### 1. Perform Vulnerability Scanning
You can run vulnerability scanners like **[`grype`](https://github.com/anchore/grype)** directly against the JSON file to detect known Common Vulnerabilities and Exposures (CVEs) within the snap's staging layer:

```bash
# Install grype scanner
curl -sSfL https://raw.githubusercontent.com/anchore/grype/main/install.sh | sh -s -- -b /usr/local/bin

# Scan the SBOM file
grype sbom-amd64.json
```

### 2. Inspect Staged Library Versions
You can parse the `CycloneDX` JSON to list all operating system packages built into the snap:

```bash
# Extract the list of packages and versions using jq
jq '.components[] | {name: .name, version: .version}' sbom-amd64.json
```
