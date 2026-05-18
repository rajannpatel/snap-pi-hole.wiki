
This page outlines the operating systems and CPU architectures officially supported by the Pi-hole snap.

<details>
<summary>&ensp;TABLE OF CONTENTS<br><sup>&emsp;&ensp;&thinsp;&thinsp;CLICK TO EXPAND</sup><br></summary>

- **[OPERATING SYSTEMS](#operating-systems)**<br><sub>UBUNTU LTS VERSIONS</sub><br>
- **[CPU ARCHITECTURES](#cpu-architectures)**<br><sub>AMD64, ARM64, AND ARMHF</sub><br>

</details>

---

<a name="operating-systems"></a>
## Operating systems

The Pi-hole snap is built on the `core26` base snap (Ubuntu 26.04 LTS minimal base). 

> [!NOTE]
> **Why `core26`?** Pi-hole FTL v6.6.x dropped support for mbedTLS 2.x and now strictly requires **mbedTLS ≥ 3.5.0** and **Nettle ≥ 3.9**. The Ubuntu Core 24 snap base (core24) ships older versions of both libraries, so the package was bumped to Ubuntu Core 26 (core26).

Because snaps bundle their dependencies and are isolated from the host OS, the snap can run on any distribution that supports `snapd`, regardless of the host's native library versions.

The following Ubuntu LTS releases are officially tested and supported:
- **Ubuntu 20.04 LTS (Focal Fossa)**
- **Ubuntu 22.04 LTS (Jammy Jellyfish)**
- **Ubuntu 24.04 LTS (Noble Numbat)**

While not officially tested, the snap is expected to function perfectly on Debian, Fedora, Arch Linux, and other distributions running modern versions of `snapd` (v2.55 or later).

---

<a name="cpu-architectures"></a>
## Cpu architectures

Pi-hole is compiled and published for the following hardware architectures:
- `amd64` (Standard 64-bit Intel/AMD processors)
- `arm64` (64-bit ARM processors, such as the Raspberry Pi 4/5 running a 64-bit OS)
- `armhf` (32-bit ARM processors, such as older Raspberry Pi models)
