This tutorial guides you through setting up a development environment on Windows, macOS, or Linux, compiling the Pi-hole snap from source, and verifying its functionality on an Ubuntu Core 24 instance using Multipass.

By the end of this tutorial, you will have compiled a local build of the snap and verified its DNS resolution on a virtualized Ubuntu Core 24 device.

<details>
<summary>&ensp;TABLE OF CONTENTS<br><sup>&emsp;&ensp;&thinsp;&thinsp;CLICK TO EXPAND</sup><br></summary>

- **[1. SET UP YOUR SNAP BUILDING ENVIRONMENT](#1-set-up-your-snap-building-environment)**
- **[2. INSTALL DEVELOPMENT TOOLS](#2-install-development-tools)**
- **[3. CLONE AND COMPILE THE SNAP](#3-clone-and-compile-the-snap)**
- **[4. VERIFY ON UBUNTU CORE 24 VIA MULTIPASS](#4-verify-on-ubuntu-core-24-via-multipass)**
- **[NEXT STEPS](#next-steps)**

</details>

---

## 1. Set up your snap building environment

We use Multipass to run a lightweight Ubuntu virtual machine (`snap-builder`) to build the snap. This ensures a consistent build environment across macOS, Windows, and Linux.

1. **Install Multipass**
   
    Download and run the installer from the [Multipass website](https://multipass.run/).

2. **Launch the build instance**
   
    Open your host terminal or command prompt and launch a virtual machine named `snap-builder`:
    ```bash
    multipass launch lts --name snap-builder --cpus 2 --memory 4G --disk 20G
    ```


---

## 2. Install development tools

Run the following commands from your host terminal to install the required packaging and testing tools inside the `snap-builder` virtual machine:

```bash
# Update package lists and install git, bats, and shellcheck
multipass exec snap-builder -- sudo apt update
multipass exec snap-builder -- sudo apt install -y git bats shellcheck

# Install snapcraft to compile the snap package
multipass exec snap-builder -- sudo snap install snapcraft --classic
```

---

## 3. Clone and compile the snap

Execute the following steps from your host terminal to clone, test, and compile the snap package inside the VM:

1. **Clone the repository**
   
    Clone the source code repository:
    ```bash
    multipass exec snap-builder -- git clone https://github.com/rajannpatel/snap-pi-hole.git
    ```

2. **Lint and test the code**
   
    Lint the scripts and run the BATS unit test suite inside the cloned repository directory:
    ```bash
    multipass exec snap-builder -- bash -c "cd snap-pi-hole && shellcheck snap/local/launcher-ftl snap/local/launcher-pihole snap/hooks/install snap/hooks/configure snap/hooks/pre-refresh snap/hooks/post-refresh && bats tests/unit/"
    ```
    Confirm that all test cases finish successfully with `0 failures`.

3. **Compile the snap package**
   
    Trigger Snapcraft to compile the snap:
    ```bash
    multipass exec snap-builder -- bash -c "cd snap-pi-hole && snapcraft"
    ```
    Upon completion, a file named `pihole-by-rajannpatel_*.snap` will be created inside the VM's `snap-pi-hole/` directory.

---

## 4. Verify on Ubuntu Core 24 via Multipass

To verify that your compiled snap behaves correctly under strict confinement on a production-like OS, test it inside a virtualized Ubuntu Core 24 instance using Multipass.

### 1. Retrieve the snap package file

Copy the compiled snap package from the `snap-builder` VM to your host machine:
```bash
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
