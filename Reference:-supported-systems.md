This reference lists operating systems, snap base information, and CPU architectures supported by the Pi-hole snap.

<details>
<summary>&ensp;TABLE OF CONTENTS<br><sup>&emsp;&ensp;&thinsp;&thinsp;CLICK TO EXPAND</sup><br></summary>

- **[Operating systems](#operating-systems)**<br><sub>Linux distributions with snapd support</sub><br>
- **[Snap base](#snap-base)**<br><sub>Core26 runtime base and library requirements</sub><br>
- **[CPU architectures](#cpu-architectures)**<br><sub>Published snap architectures</sub><br>
- **[Compatibility checks](#compatibility-checks)**<br><sub>CI distribution and architecture coverage</sub><br>

</details>

---

<a name="operating-systems"></a>

## Operating systems

The Pi-hole snap runs on Linux systems that support `snapd`.

| System family | Support notes |
| --- | --- |
| Ubuntu LTS | Supported through the standard Ubuntu snapd integration. |
| Ubuntu Core | Supported for strict confinement with snap rollback capability. |
| Debian | Supported when `snapd` is installed and enabled. |
| Fedora | Supported when `snapd` is installed and enabled. |
| Rocky Linux and AlmaLinux | Supported when `snapd` is installed and enabled. |
| openSUSE Leap and Tumbleweed | Supported when `snapd` is installed and enabled. |
| Arch Linux | Supported when `snapd` is installed and enabled. |
| Linux Mint | Supported when `snapd` is installed and enabled. |

Host-specific resolver behavior still matters. Systems that run a local DNS listener on port `53` must free that port before Pi-hole FTL can start.

---

<a name="snap-base"></a>

## Snap base

The snap uses the `core26` base snap.

| Base | Reason |
| --- | --- |
| `core26` | Provides library versions required by Pi-hole FTL version 6.6.x, including mbedTLS `>= 3.5.0` and Nettle `>= 3.9`. |

The `core26` base also affects `armhf` builds because of the 64-bit `time_t` transition. The snap stages related `t64` packages such as `libreadline8t64`, `libuv1t64`, and `libnettle8t64`.

---

<a name="cpu-architectures"></a>

## CPU architectures

| Architecture | Description | Build source |
| --- | --- | --- |
| `amd64` | 64-bit Intel and AMD systems | GitHub-hosted runner |
| `arm64` | 64-bit ARM systems, including Raspberry Pi 4 and Raspberry Pi 5 with a 64-bit OS | GitHub-hosted runner |
| `armhf` | 32-bit ARM systems | Launchpad remote builder |
| `ppc64el` | PowerPC 64-bit little-endian systems | Launchpad remote builder |
| `riscv64` | RISC-V 64-bit systems | Launchpad remote builder |
| `s390x` | IBM Z systems | Launchpad remote builder |

---

<a name="compatibility-checks"></a>

## Compatibility checks

The CI distribution matrix exercises the `amd64` snap artifact across representative Linux distributions. That matrix validates installation and diagnostics across distributions. It is separate from the architecture build matrix.

The architecture build matrix verifies that snap artifacts can be produced for all declared architectures. Runtime validation depth can differ by architecture because not every architecture has equivalent hosted test infrastructure.
