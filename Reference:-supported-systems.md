
Operating systems and CPU architectures officially supported by the [Pi-hole snap](https://snapcraft.io/pihole-by-rajannpatel).

<details>
<summary>&ensp;TABLE OF CONTENTS<br><sup>&emsp;&ensp;&thinsp;&thinsp;CLICK TO EXPAND</sup><br></summary>

- **[Operating systems](#operating-systems)**<br><sub>Any Linux distribution with snapd</sub><br>
- **[CPU architectures](#cpu-architectures)**<br><sub>Any architecture supported by ubuntu</sub><br>

</details>

---

<a name="operating-systems"></a>
## Operating systems

The Pi-hole [snap](https://snapcraft.io/store) is built on the [`core26`](https://snapcraft.io/docs/base-snaps) base snap ([Ubuntu LTS](https://ubuntu.com/) 26.04 minimal base).

> [!NOTE]
> **Why `core26`?** 
> Pi-hole FTL v6.6.x dropped support for mbedTLS 2.x and now strictly requires mbedTLS >= 3.5.0 and Nettle >= 3.9. The [Ubuntu Core](https://ubuntu.com/core) 24 snap base ([`core24`](https://snapcraft.io/docs/base-snaps)) ships older versions of both libraries, so the package was bumped to Ubuntu Core 26 ([`core26`](https://snapcraft.io/docs/base-snaps)). Maintainers should also be aware of the `core26` Y2038 64-bit `time_t` transition on `armhf`; the snap explicitly stages t64 packages such as `libreadline8t64`, `libuv1t64`, and `libnettle8t64`.

Because snaps bundle all of their necessary dependencies and run securely isolated from the host OS, **the Pi-hole snap works on any Linux distribution that supports [snapd](https://snapcraft.io/docs/tutorials/install-the-daemon)**. This includes, but is not limited to:
- Ubuntu LTS (20.04, 22.04, 24.04, 26.04, and newer)
- Ubuntu Core (20, 22, 24, 26, and newer)
- Debian
- Fedora
- Arch Linux
- openSUSE
- Linux Mint

The CI distribution matrix currently exercises the `amd64` snap artifact across Ubuntu LTS, Ubuntu daily/devel, Ubuntu Core, Debian, Debian stable, Fedora, Rocky Linux, AlmaLinux, openSUSE Leap, openSUSE Tumbleweed, and Arch Linux. That matrix verifies cross-distribution install and diagnostics. It is separate from the architecture build matrix.

### OS-agnostic behavior

Once installed, the Pi-hole snap functions identically across all Linux distributions. Configuration, logs, and data are stored in the exact same confined snap paths regardless of whether you are running Arch Linux or Ubuntu LTS/Core. The built-in commands (like `pihole -g` or `pihole snap-debug`) behave exactly the same way.

The only host-specific consideration is freeing up port 53. The tutorial instructions specifically outline how to disable the `systemd-resolved` stub listener, which is the default DNS resolver on modern Ubuntu LTS releases. If you are using a different Linux distribution or network manager (such as `NetworkManager`'s internal `dnsmasq` plugin, or `systemd-networkd`), you will need to find the equivalent steps for your specific OS to ensure port 53 is free before starting the Pi-hole snap.

---

<a name="cpu-architectures"></a>
## CPU architectures

The Pi-hole snap declares Snapcraft [`platforms`](https://snapcraft.io/docs/architectures) for the six main Ubuntu architectures and is built and published for each of them. GitHub-hosted runners build `amd64` and `arm64`; Launchpad [remote builders](https://snapcraft.io/docs/remote-build) produce `armhf`, `ppc64el`, `riscv64`, and `s390x`.

This ensures it can run on a vast range of hardware, including:
- **`amd64`** 

   Standard 64-bit Intel/AMD processors, most desktops and servers
- **`arm64`** 

   64-bit ARM processors, such as Raspberry Pi 4/5 running a 64-bit OS, or ARM cloud instances
- **`armhf`**

   32-bit ARM processors, such as older Raspberry Pi models
- **`riscv64`**

   RISC-V 64-bit processors
- **`s390x`**

   IBM Z mainframes
- **`ppc64el`**

   PowerPC 64-bit little-endian
