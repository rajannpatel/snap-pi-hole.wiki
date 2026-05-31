
Operating systems and CPU architectures officially supported by the [Pi-hole snap](https://snapcraft.io/pihole-by-rajannpatel).

<details>
<summary>&ensp;TABLE OF CONTENTS<br><sup>&emsp;&ensp;&thinsp;&thinsp;CLICK TO EXPAND</sup><br></summary>

- **[Operating systems](#operating-systems)**<br><sub>Any Linux distribution with snapd</sub><br>
- **[CPU architectures](#cpu-architectures)**<br><sub>Any architecture supported by ubuntu</sub><br>

</details>

---

<a name="operating-systems"></a>
## Operating systems

The Pi-hole [snap](https://snapcraft.io/store) is built on the `core26` base snap ([Ubuntu LTS](https://ubuntu.com/) 26.04 minimal base). 

> [!NOTE]
> **Why `core26`?** 
> Pi-hole FTL v6.6.x dropped support for mbedTLS 2.x and now strictly requires mbedTLS ≥ 3.5.0 and Nettle ≥ 3.9. The [Ubuntu Core](https://ubuntu.com/core) 24 snap base (`core24`) ships older versions of both libraries, so the package was bumped to Ubuntu Core 26 (`core26`).

Because snaps bundle all of their necessary dependencies and run securely isolated from the host OS, **the Pi-hole snap works on any Linux distribution that supports snapd**. This includes, but is not limited to:
- Ubuntu LTS (20.04, 22.04, 24.04, 26.04, and newer)
- Ubuntu Core (20, 22, 24, 26, and newer)
- Debian
- Fedora
- Arch Linux
- openSUSE
- Linux Mint

### OS-agnostic behavior

Once installed, the Pi-hole snap functions identically across all Linux distributions. Configuration, logs, and data are stored in the exact same confined snap paths regardless of whether you are running Arch Linux or Ubuntu LTS/Core. The built-in commands (like `pihole -g` or `pihole snap-debug`) behave exactly the same way.

The only host-specific consideration is freeing up port 53. The tutorial instructions specifically outline how to disable the `systemd-resolved` stub listener, which is the default DNS resolver on modern Ubuntu LTS releases. If you are using a different Linux distribution or network manager (such as `NetworkManager`'s internal `dnsmasq` plugin, or `systemd-networkd`), you will need to find the equivalent steps for your specific OS to ensure port 53 is free before starting the Pi-hole snap.

---

<a name="cpu-architectures"></a>
## CPU architectures

The Pi-hole snap is compiled, built, and published for **every hardware architecture supported by Ubuntu**.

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
