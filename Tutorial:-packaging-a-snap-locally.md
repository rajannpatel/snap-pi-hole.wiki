This tutorial guides you through setting up a development environment on Windows, macOS, or Linux, building the Pi-hole snap locally, and verifying its functionality on an Ubuntu LTS instance using Multipass.

By the end of this tutorial, you will have packaged a local build of the snap and verified its DNS resolution on an Ubuntu LTS instance.

<details>
<summary>&ensp;TABLE OF CONTENTS<br><sup>&emsp;&ensp;&thinsp;&thinsp;CLICK TO EXPAND</sup><br></summary>

- **[1. Set up your snap packaging environment](#1-set-up-your-snap-packaging-environment)**
- **[2. Install development tools](#2-install-development-tools)**
- **[3. Clone and package the snap](#3-clone-and-package-the-snap)**
- **[4. Verify on Ubuntu LTS via Multipass](#4-verify-on-ubuntu-lts-via-multipass)**
- **[5. Automated Alternative: Interactive Multipass Utility](#5-automated-alternative-interactive-multipass-utility)**
- **[Next steps](#next-steps)**

</details>

---

## 1. Set up your snap packaging environment

Use Multipass to run a lightweight Ubuntu virtual machine (`snap-packager-vm`) to build the snap. This ensures a consistent build environment across macOS, Windows, and Linux.

1. **Install Multipass**
   
    Download and run the installer from the [Multipass website](https://multipass.run/).

2. **Launch the build instance**
   
    Open your host terminal or command prompt and launch a virtual machine named `snap-packager-vm`:
    ```bash
    multipass launch lts --name snap-packager-vm
    ```


---

## 2. Install development tools

Run the following commands from your host terminal to install the required packaging and testing tools inside the `snap-packager-vm` virtual machine:

```bash
# Update package lists and install git, bats, and shellcheck
multipass exec snap-packager-vm -- sudo apt update
multipass exec snap-packager-vm -- sudo apt install -y git bats shellcheck

# Install snapcraft to package the snap package
multipass exec snap-packager-vm -- sudo snap install snapcraft --channel=9.x/candidate --classic
```

---

## 3. Clone and package the snap

Execute the following steps from your host terminal to clone, test, and package the snap package inside the VM:

1. **Clone the repository**
   
    Clone the source code repository:
    ```bash
    multipass exec snap-packager-vm -- git clone https://github.com/rajannpatel/snap-pi-hole.git
    ```

2. **Lint and test the code**
   
    Lint the scripts and run the BATS unit and integration test suites inside the cloned repository directory:
    ```bash
    multipass exec snap-packager-vm -- bash -c "cd snap-pi-hole && shellcheck $(grep -rl '^#!/.*sh' snap/local/runtime/ snap/local/build/ snap/hooks/) && bats -r tests/"
    ```
    Confirm that all test cases finish successfully with `0 failures`.

3. **package the snap package**
   
    Trigger Snapcraft to package the snap:
    ```bash
    multipass exec snap-packager-vm -- bash -c "cd snap-pi-hole && snapcraft"
    ```
    
4. **Get snap filename**

   Store the filename as a variable
   ```bash
   SNAP_FILE=$(multipass exec snap-packager-vm -- bash -c "cd snap-pi-hole && ls -t *.snap | head -n 1")
   ```

---

## 4. Verify on Ubuntu LTS via Multipass

To verify that your packaged snap behaves correctly under strict confinement, test it inside an Ubuntu LTS VM using Multipass.

### 1. Retrieve the snap package file

Copy the packaged snap package from the `snap-packager-vm` VM to your host machine:
```bash
multipass transfer snap-packager-vm:"/home/ubuntu/snap-pi-hole/$SNAP_FILE" .
```

### 2. Launch an Ubuntu LTS instance
From your host system's terminal, download and launch an Ubuntu LTS virtual machine:
```bash
multipass launch lts --name pihole-vm
```

### 3. Transfer and install the snap
1. Copy the packaged snap package into the virtual machine:
   ```bash
   multipass transfer "$SNAP_FILE" pihole-vm:/home/ubuntu/
   ```
2. Open a terminal session in the LTS instance or execute the installation command directly:
   ```bash
   multipass exec pihole-vm -- sudo snap install "/home/ubuntu/$SNAP_FILE" --dangerous
   ```

### 4. Connect sandboxing interfaces
Connect the diagnostic plug to allow the snap to inspect socket status:
```bash
multipass exec pihole-vm -- sudo snap connect pihole-by-rajannpatel:network-observe
```

### 5. Disable conflicting resolvers and start the service
Ubuntu runs a default resolver stub listener on port 53. Disable the stub resolver and start the Pi-hole service:
```bash
# Create systemd-resolved drop-in to disable the stub listener
multipass exec pihole-vm -- sudo mkdir -p /etc/systemd/resolved.conf.d
multipass exec pihole-vm -- sh -c 'printf "[Resolve]\nDNS=127.0.0.1\nDNSStubListener=no\n" | sudo tee /etc/systemd/resolved.conf.d/pihole.conf'
multipass exec pihole-vm -- sudo systemctl restart systemd-resolved

# Start the Pi-hole daemon
multipass exec pihole-vm -- sudo snap start --enable pihole-by-rajannpatel.pihole-ftl
```

### 6. Verify DNS resolution
Perform a test lookup using `dig` against the local DNS server inside the Ubuntu LTS instance:
```bash
multipass exec pihole-vm -- dig @127.0.0.1 example.com
```
Confirm that the lookup returns `status: NOERROR` and resolves the domain successfully.

You should be able to visit the pihole-vm IP in a web browser, to reach the `http://<IPv4-address>/admin` interface.

---

## 5. Automated Alternative: Interactive Multipass Utility (Linux Hosts)

For developers running directly on a Linux host with `multipass`, `snapcraft`, `shellcheck`, and `bats` installed, the repository includes a unified helper script `test_multipass.sh` at the root directory.

This script automates the VM creation, linting, building, transferring, plugging, and testing cycle. It performs a pre-flight check at startup to confirm and itemize host dependencies, dynamically adjusting the wizard prompts and execution options based on what is installed. It launches the VM in the background while compiling and linting in the foreground to minimize build times.

To run the interactive wizard:
```bash
./test_multipass.sh
```

You can also bypass the wizard by passing flags directly:
```bash
./test_multipass.sh --platform lts --cpus 4 --memory 8G --disk 15G --rebuild --lint
```

> [!NOTE]
> This tool is designed to be executed directly on a Linux host and is not supported when running within another virtual machine (unless nested virtualization is configured).

---

## Next steps

Now that your development environment is set up and you can build and verify the snap:
* Read the [Architecture and rationale](Explanation:-architecture-and-rationale) to understand how snap layouts map file folders.
* Review [Build-time scripting and patches](Explanation:-build-time-scripting-and-patches) for details on how upstream scripts are modified for confinement.
