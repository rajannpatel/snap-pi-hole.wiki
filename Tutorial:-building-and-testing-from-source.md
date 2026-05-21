# Build and test the snap from source

This tutorial guides you through setting up a development environment on Windows, macOS, or Linux, compiling the Pi-hole snap from source, and verifying its functionality on an Ubuntu Core 24 instance using Multipass.

By the end of this tutorial, you will have compiled a local build of the snap and verified its DNS resolution on a virtualized Ubuntu Core 24 device.

<details>
<summary>&ensp;TABLE OF CONTENTS<br><sup>&emsp;&ensp;&thinsp;&thinsp;CLICK TO EXPAND</sup><br></summary>

- **[1. SET UP YOUR UBUNTU ENVIRONMENT](#1-set-up-your-ubuntu-environment)**
- **[2. INSTALL DEVELOPMENT TOOLS](#2-install-development-tools)**
- **[3. CLONE AND COMPILE THE SNAP](#3-clone-and-compile-the-snap)**
- **[4. VERIFY ON UBUNTU CORE 24 VIA MULTIPASS](#4-verify-on-ubuntu-core-24-via-multipass)**
- **[NEXT STEPS](#next-steps)**

</details>

---

## 1. Set up your Ubuntu environment

Choose the setup path below that corresponds to your development host operating system.

### Option A: Windows
Use Windows Subsystem for Linux (WSL2) to run a local Ubuntu environment:
1. Open PowerShell as Administrator and install Ubuntu:
   ```powershell
   wsl --install -d Ubuntu
   ```
2. Restart your computer if prompted.
3. Open the **Ubuntu** application from your Windows Start Menu to initialize your shell.

### Option B: macOS or Windows (Alternative)
Use Multipass to manage a lightweight Ubuntu virtual machine:
1. Download and run the installer from the [Multipass website](https://multipass.run/).
2. Open your terminal (macOS) or Command Prompt (Windows) and launch a build instance:
   ```bash
   multipass launch lts --name snap-builder --cpus 2 --memory 4G --disk 20G
   ```
3. Open a shell inside the virtual machine:
   ```bash
   multipass shell snap-builder
   ```

### Option C: Linux (Native)
Use your existing desktop or server installation (Ubuntu 22.04 LTS or newer recommended).

---

## 2. Install development tools

Within your chosen Ubuntu shell (native Linux, WSL2 shell, or the `snap-builder` VM), install the required packaging and testing tools:

```bash
# Update package lists and install git, bats, and shellcheck
sudo apt update
sudo apt install -y git bats shellcheck

# Install snapcraft to compile the snap package
sudo snap install snapcraft --classic
```

---

## 3. Clone and compile the snap

1. Clone the repository and navigate to its directory:
   ```bash
   git clone https://github.com/rajannpatel/snap-pi-hole.git
   cd snap-pi-hole
   ```

2. Lint your scripts and run the BATS test suite to verify your local workspace:
   ```bash
   # Run the script linter
   shellcheck snap/local/launcher-ftl snap/local/launcher-pihole \
              snap/hooks/install snap/hooks/configure \
              snap/hooks/pre-refresh snap/hooks/post-refresh

   # Run the unit tests
   bats tests/unit/
   ```
   Confirm that all test cases finish successfully with `0 failures`.

3. Compile the snap package:
   ```bash
   snapcraft
   ```
   This command pulls the upstream sources, applies confinement patches, and compiles the FTL binary, generating a file named `pihole-by-rajannpatel_*.snap` in the directory.

---

## 4. Verify on Ubuntu Core 24 via Multipass

To verify that your compiled snap behaves correctly under strict confinement on a production-like OS, test it inside a virtualized Ubuntu Core 24 instance using Multipass.

### 1. Retrieve the snap package file
- If you built natively on Linux or inside WSL2, the `.snap` file is already on your host system.
- If you built inside the `snap-builder` VM, exit the shell and copy the compiled snap from the VM to your host machine:
  ```bash
  exit
  multipass transfer snap-builder:/home/ubuntu/snap-pi-hole/pihole-by-rajannpatel_*.snap .
  ```

### 2. Launch an Ubuntu Core 24 instance
From your host system's terminal, download and launch an Ubuntu Core 24 virtual machine:
```bash
multipass launch core24 --name pihole-core --disk 10G
```

### 3. Transfer and install the snap
1. Copy the compiled snap package into the virtual machine:
   ```bash
   multipass transfer pihole-by-rajannpatel_*.snap pihole-core:/home/ubuntu/
   ```
2. Open a terminal session in the core instance or execute the installation command directly:
   ```bash
   multipass exec pihole-core -- sudo snap install /home/ubuntu/pihole-by-rajannpatel_*.snap --dangerous
   ```

### 4. Connect sandboxing interfaces
Connect the diagnostic plug to allow the snap to inspect socket status:
```bash
multipass exec pihole-core -- sudo snap connect pihole-by-rajannpatel:network-observe
```

### 5. Disable conflicting resolvers and start the service
Ubuntu Core runs a default resolver stub listener on port 53. Disable the stub resolver and start the Pi-hole service:
```bash
# Create systemd-resolved drop-in to disable the stub listener
multipass exec pihole-core -- sudo mkdir -p /etc/systemd/resolved.conf.d
multipass exec pihole-core -- sh -c 'printf "[Resolve]\nDNSStubListener=no\n" | sudo tee /etc/systemd/resolved.conf.d/pihole.conf'
multipass exec pihole-core -- sudo systemctl restart systemd-resolved

# Start the Pi-hole daemon
multipass exec pihole-core -- sudo snap start --enable pihole-by-rajannpatel.pihole-ftl
```

### 6. Verify DNS resolution
Perform a test lookup using `dig` against the local DNS server inside the Ubuntu Core instance:
```bash
multipass exec pihole-core -- dig @127.0.0.1 example.com
```
Confirm that the lookup returns `status: NOERROR` and resolves the domain successfully.

---

## Next steps

Now that your development environment is set up and you can build and verify the snap:
* Read the [Architecture and rationale](Explanation:-architecture-and-rationale) to understand how snap layouts map file folders.
* Review [Build-time scripting and patches](Explanation:-build-time-scripting-and-patches) for details on how upstream scripts are modified for confinement.
