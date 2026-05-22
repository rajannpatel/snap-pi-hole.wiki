This tutorial guides you through setting up a development environment on Windows, macOS, or Linux, building the Pi-hole snap locally, and verifying its functionality on an Ubuntu LTS instance using Multipass.

By the end of this tutorial, you will have packaged a local build of the snap and verified its DNS resolution on a virtualized Ubuntu LTS device.

<details>
<summary>&ensp;TABLE OF CONTENTS<br><sup>&emsp;&ensp;&thinsp;&thinsp;CLICK TO EXPAND</sup><br></summary>

- **[1. SET UP YOUR SNAP PACKAGING ENVIRONMENT](#1-set-up-your-snap-packaging-environment)**
- **[2. INSTALL DEVELOPMENT TOOLS](#2-install-development-tools)**
- **[3. CLONE AND package THE SNAP](#3-clone-and-package-the-snap)**
- **[4. VERIFY ON UBUNTU LTS VIA MULTIPASS](#4-verify-on-ubuntu-lts-via-multipass)**
- **[NEXT STEPS](#next-steps)**

</details>

---

## 1. Set up your snap packaging environment

We use Multipass to run a lightweight Ubuntu virtual machine (`snap-packager-vm`) to build the snap. This ensures a consistent build environment across macOS, Windows, and Linux.

1. **Install Multipass**
   
    Download and run the installer from the [Multipass website](https://multipass.run/).

2. **Launch the build instance**
   
    Open your host terminal or command prompt and launch a virtual machine named `snap-packager-vm`:
    ```bash
    multipass launch lts --name snap-packager-vm --cpus 2 --memory 4G --disk 20G
    ```


---

## 2. Install development tools

Run the following commands from your host terminal to install the required packaging and testing tools inside the `snap-packager-vm` virtual machine:

```bash
# Update package lists and install git, bats, and shellcheck
multipass exec snap-packager-vm -- sudo apt update
multipass exec snap-packager-vm -- sudo apt install -y git bats shellcheck

# Install snapcraft to package the snap package
multipass exec snap-packager-vm -- sudo snap install snapcraft --classic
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
    multipass exec snap-packager-vm -- bash -c "cd snap-pi-hole && shellcheck snap/local/launcher-ftl snap/local/launcher-pihole snap/hooks/install snap/hooks/configure snap/hooks/pre-refresh snap/hooks/remove && bats tests/unit/ tests/integration/"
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

To verify that your packaged snap behaves correctly under strict confinement, test it inside a virtualized Ubuntu LTS instance using Multipass.

### 1. Retrieve the snap package file

Copy the packaged snap package from the `snap-packager-vm` VM to your host machine:
```bash
multipass transfer snap-packager-vm:"/home/ubuntu/snap-pi-hole/$SNAP_FILE" .
```

### 2. Launch an Ubuntu LTS instance
From your host system's terminal, download and launch an Ubuntu LTS virtual machine:
```bash
multipass launch lts --name pihole-vm --disk 10G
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

## Next steps

Now that your development environment is set up and you can build and verify the snap:
* Read the [Architecture and rationale](Explanation:-architecture-and-rationale) to understand how snap layouts map file folders.
* Review [Build-time scripting and patches](Explanation:-build-time-scripting-and-patches) for details on how upstream scripts are modified for confinement.
