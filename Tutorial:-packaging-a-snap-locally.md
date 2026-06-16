This tutorial guides you through building the [Pi-hole snap](https://snapcraft.io/pihole-by-rajannpatel) locally, linting and testing the code, and verifying its functionality on an Ubuntu LTS instance using Multipass.

By the end of this tutorial, you will have packaged a local build of the snap and verified its DNS resolution in a clean testing environment.

<details>
<summary>&ensp;TABLE OF CONTENTS<br><sup>&emsp;&ensp;&thinsp;&thinsp;CLICK TO EXPAND</sup><br></summary>

- **[Key terms and technologies](#key-terms-and-technologies)**<br><sub>Core concepts and platform terminology</sub><br>
- **[Choose your pathway](#choose-your-pathway)**<br><sub>Select a packaging method for your host os</sub><br>
- **[Path A: Automated packaging & testing (Recommended for Linux)](#path-a-automated-packaging--testing-recommended-for-linux)**<br><sub>Recommended workflow for linux hosts</sub><br>
- **[Path B: Isolated VM packaging & testing (Recommended for macOS/Windows)](#path-b-isolated-vm-packaging--testing-recommended-for-macoswindows)**<br><sub>Recommended workflow for macos and windows</sub><br>
- **[Shared folders and IDE integration](#shared-folders-and-ide-integration)**<br><sub>Map source repositories to develop in real time</sub><br>
- **[Viewing code coverage](#viewing-code-coverage)**<br><sub>Locate and open local HTML coverage metrics</sub><br>
- **[Next steps](#next-steps)**<br><sub>Contributing to upstream wiki and repository</sub><br>

</details>

---

<a name="key-terms-and-technologies"></a>
## Key terms and technologies

If you are new to packaging applications or working with virtual environments, you will encounter several tools throughout this tutorial:

* **[Snap](https://snapcraft.io/store)**

   A secure, confined software package designed to run consistently across many Linux distributions.
* **[Snapcraft](https://snapcraft.io/)**

    The build tool and command-line utility used to compile and bundle source code into a `.snap` file (see the [Snapcraft documentation](https://snapcraft.io/docs)).
* **[Multipass](https://multipass.run/)**

    A lightweight tool developed by Canonical that lets you launch and manage clean, isolated Ubuntu LTS virtual machines (VMs) with a single command (see the [Multipass website](https://multipass.run/)).
* **Git**

   A version control system used to download ("clone") and track the source code repository of this project.
* **ShellCheck**

   A static analysis (linter) tool that automatically scans shell scripts to detect bugs, syntax issues, and style violations.
* **BATS (Bash Automated Testing System)**

   A testing framework for Bash scripts used to run unit and integration test suites (see [BATS Core](https://bats-core.readthedocs.io/)).
* **`yamllint`**

   A linter for YAML files that checks for syntax validity, key repetition, and cosmetic issues like formatting and indentation.
* **`kcov`**

   A code coverage tool for compiled languages, Python, and shell scripts. It analyzes execution paths during unit testing to report which lines of code were executed (see the [code coverage tool on GitHub](https://github.com/SimonKagstrom/kcov)).

---

<a name="choose-your-pathway"></a>
## Choose your pathway

Depending on your host operating system and development preferences, select one of the following two paths:

* **Path A**

   Automated packaging & testing (recommended if your host computer runs Linux). This path installs development tools directly on your system and runs a unified developer script [`test_multipass.sh`](https://github.com/rajannpatel/snap-pi-hole/blob/main/test_multipass.sh) to automate VM provisioning, linting, building, and verification.
* **Path B**

   Isolated VM packaging & testing (required if your host computer runs Windows or macOS where Snapcraft cannot build Linux snaps natively). This path uses one dedicated virtual machine to compile the snap and a second clean virtual machine to verify it, keeping your host system completely free of development dependencies.

---

<a name="path-a-automated-packaging--testing-recommended-for-linux"></a>
## Path A: Automated packaging & testing (Recommended for Linux)

This path uses a unified utility script `test_multipass.sh` at the root of the repository. It performs linting and unit testing locally on your machine, launches a Multipass VM in the background, builds the snap package, transfers it to the VM, and configures the environment automatically.

### 1. Install host dependencies

Open your terminal and run the following commands to install the required packaging and testing tools on your Linux host:

```bash
# Install Multipass to manage virtual machines
sudo snap install multipass

# Install the same Snapcraft major channel used by CI (using classic confinement: https://snapcraft.io/docs/classic-confinement)
sudo snap install snapcraft --channel=9.x/stable --classic

# Install the Go-based yq tool for YAML parsing
sudo snap install yq

# Install git, bats, shellcheck, pre-commit, yamllint, and kcov for linting, testing, and coverage analysis
sudo apt update
sudo apt install -y git bats shellcheck pre-commit yamllint kcov
```

### 2. Clone the repository

Clone the source code to your machine and change into the project directory:

> [!NOTE]
> **Forking the repository** To contribute changes back to the project, first fork the repository on GitHub and clone the fork instead of the upstream repository. This ensures that changes can be pushed to a personal repository to open a pull request.

```bash
git clone https://github.com/rajannpatel/snap-pi-hole.git
cd snap-pi-hole
```

### 3. Set up pre-commit hooks

Register the pre-commit hook to automatically run ShellCheck on modified shell files before committing:

```bash
pre-commit install
```

### 4. Run the interactive script

Start the developer wizard by running the script:

```bash
./test_multipass.sh
```

> [!TIP]
> **Running Lint and Tests Directly**: If you only want to run static analysis (`shellcheck`) and unit tests (`bats`) with coverage without launching or managing virtual machines, you can run the non-interactive linter directly:
> ```bash
> ./test_multipass.sh --lint
> ```

### 5. What the script does

Once launched, the interactive script guides you through the process:
1. **Pre-flight Check**

   Scans your host system to verify which dependencies (Multipass, Snapcraft, ShellCheck, BATS) are installed.
2. **Background Launch**

   Starts launching the target Multipass VM in the background immediately to save time.
3. **Local Linting & Unit Tests**

   Offers to run ShellCheck and BATS unit tests in the foreground on your host while the VM boots.
4. **Clean & Build**

   Prompts you to build the snap. It runs `snapcraft clean` and `snapcraft` to compile the source code into a `.snap` file using the [`core26`](https://snapcraft.io/docs/base-snaps) build environment.
5. **Transfer & Installation**

   Transfers the newly built snap file into the running VM and installs it.
6. **Interface Connection**

   Automatically connects security interfaces (like network-observe and network-bind).
7. **Alias Configuration**

   Sets up command aliases so you can run standard `pihole` commands directly in the VM shell.
8. **DNS Stub Resolver Handling**

   Disables conflicting DNS listeners on the VM and starts the Pi-hole FTL service.
9. **Success Summary**

   Prints the IP address of the VM, the admin console URL, and asks if you would like to keep the VM running or delete it.

### 6. Verify DNS resolution

Open a second terminal window on your host and perform a DNS lookup against the IP address printed by the script:

```bash
# Replace <VM_IP> with the IP address printed by the script
dig @<VM_IP> example.com
```

Confirm that the lookup returns `status: NOERROR` and successfully resolves the domain. You can also open a web browser and visit `http://<VM_IP>/admin` to access the Pi-hole admin console.

---

<a name="path-b-isolated-vm-packaging--testing-recommended-for-macoswindows"></a>
## Path B: Isolated VM packaging & testing (Recommended for macOS/Windows)

Since macOS and Windows hosts cannot run Snapcraft natively to compile Linux snaps, this path isolates the packaging process within a dedicated builder VM (`snap-packager-vm`) and tests the resulting package inside a separate clean VM (`pihole-vm`).

### 1. Set up your snap packaging environment

Download and run the installer for your operating system from the Multipass website.

Once installed, open your command prompt or terminal and launch a virtual machine named `snap-packager-vm`:

```bash
multipass launch lts --name snap-packager-vm --cpus 4 --memory 8G
```

### 2. Install development tools inside the VM

Run the following commands to install Git, ShellCheck, BATS, Snapcraft, and `yq` inside the newly created virtual machine:

```bash
# Update package lists and install git, bats, shellcheck, pre-commit, yamllint, and kcov
multipass exec snap-packager-vm -- sudo apt update
multipass exec snap-packager-vm -- sudo apt install -y git bats shellcheck pre-commit yamllint kcov

# Install snapcraft package builder inside the VM
multipass exec snap-packager-vm -- sudo snap install snapcraft --channel=9.x/stable --classic

# Install the Go-based yq tool inside the VM
multipass exec snap-packager-vm -- sudo snap install yq
```

### 3. Clone and package the snap inside the VM

Run the following commands from your host terminal to clone, test, and package the snap package inside the VM:

1. **Clone the repository and set up hooks**
   
   Clone the source code repository and register the pre-commit hook to automatically run ShellCheck on modified shell files before committing:
   
   > [!NOTE]
   > **Forking the repository** To contribute changes back to the project, first fork the repository on GitHub and clone the fork instead of the upstream repository. This ensures that changes can be pushed to a personal repository to open a pull request.
   
   ```bash
   multipass exec snap-packager-vm -- git clone https://github.com/rajannpatel/snap-pi-hole.git
   multipass exec snap-packager-vm -- bash -c "cd snap-pi-hole && pre-commit install"
   ```

2. **Lint and test the code**
   
   Run the static analysis tool, unit test suites, and generate coverage reports:
   ```bash
   multipass exec snap-packager-vm -- bash -c "cd snap-pi-hole && shellcheck -x \$(grep -rl '^#!/.*sh' snap/local/runtime/ snap/local/build/ snap/hooks/) && mkdir -p coverage && kcov --include-path=\$PWD/snap/local,\$PWD/snap/hooks --dump-summary \$PWD/coverage bats -r tests/unit/"
   ```
   Confirm that all test cases finish successfully with `0 failures`.

3. **Package the snap package**
   
   Trigger Snapcraft inside the VM to package the snap:
   ```bash
   multipass exec snap-packager-vm -- bash -c "cd snap-pi-hole && snapcraft"
   ```

4. **Identify the built snap filename**
   
   Find the filename of the compiled snap package and store it in a host variable:
   ```bash
   SNAP_FILE=$(multipass exec snap-packager-vm -- bash -c "cd snap-pi-hole && ls -t *.snap | head -n 1")
   ```

### 4. Verify on Ubuntu LTS via Multipass

To verify that your packaged snap behaves correctly under strict confinement, test it inside a fresh [Ubuntu LTS](https://ubuntu.com/) VM.

1. **Retrieve the snap package file**
   
   Copy the packaged snap file from the `snap-packager-vm` VM to your host machine:
   ```bash
   multipass transfer snap-packager-vm:"/home/ubuntu/snap-pi-hole/$SNAP_FILE" .
   ```

2. **Launch a fresh testing VM**
   
   Launch an Ubuntu LTS virtual machine dedicated to testing:
   ```bash
   multipass launch lts --name pihole-vm --cpus 4 --memory 8G
   ```

3. **Transfer and install the snap**
   
   Copy the snap file into the testing virtual machine and install it:
   ```bash
   multipass transfer "$SNAP_FILE" pihole-vm:/home/ubuntu/
   multipass exec pihole-vm -- sudo snap install "/home/ubuntu/$SNAP_FILE" --dangerous
   ```

4. **Disable conflicting resolvers and start the service**
   
   Ubuntu runs a default resolver stub listener on port 53. Disable the stub resolver and start the Pi-hole service:
   ```bash
   # Create systemd-resolved drop-in to disable the stub listener
   multipass exec pihole-vm -- sudo mkdir -p /etc/systemd/resolved.conf.d
   multipass exec pihole-vm -- sh -c 'printf "[Resolve]\nDNS=127.0.0.1\nDNSStubListener=no\n" | sudo tee /etc/systemd/resolved.conf.d/pihole.conf'
   multipass exec pihole-vm -- sudo systemctl restart systemd-resolved

   # Start the Pi-hole daemon
   multipass exec pihole-vm -- sudo snap start --enable pihole-by-rajannpatel.pihole-ftl
   ```

5. **Verify DNS resolution**
   
   Perform a test lookup using `dig` against the local DNS server inside the testing VM:
   ```bash
   multipass exec pihole-vm -- dig @127.0.0.1 example.com
   ```
   Confirm that the lookup returns `status: NOERROR` and resolves the domain successfully.

   To view the web admin console, retrieve the IP address of the testing VM:
   ```bash
   multipass info pihole-vm
   ```
   Open a web browser on your host machine and visit `http://<pihole-vm-IP>/admin`.

---

<a name="shared-folders-and-ide-integration"></a>
## Shared folders and IDE integration

When developing and packaging the snap inside a virtual machine (such as `snap-packager-vm`), mounting the project directory allows the use of an IDE on the host machine while executing builds and tests inside the VM.

### Mount host directories

To synchronize source code between the host operating system and the Multipass VM, use the mount command.

1. **Clone the repository on the host machine**
   
   Clone the repository to a local directory on the host computer:
   ```bash
   git clone https://github.com/rajannpatel/snap-pi-hole.git /path/to/host/snap-pi-hole
   ```

2. **Mount the directory to the VM**
   
   Mount the host directory to a path inside the virtual machine:
   ```bash
   multipass mount /path/to/host/snap-pi-hole snap-packager-vm:/home/ubuntu/snap-pi-hole
   ```
   This mount ensures that any file edits made on the host are immediately reflected inside the VM.

3. **Verify the mount**
   
   List the files inside the VM to confirm the mount is active:
   ```bash
   multipass exec snap-packager-vm -- ls /home/ubuntu/snap-pi-hole
   ```

### Integrate with VS Code and other IDEs

With the directory mounted, developers can interact with the git checkout using their host editor or configure a remote workspace.

---
#### Host-based editing
---

- Open the local folder `/path/to/host/snap-pi-hole` directly in VS Code, IntelliJ, or other host editors.
- Edit code, manage git branches, and view diffs natively on the host machine.
- Run builds or execute BATS tests inside the VM terminal via Multipass commands:
  ```bash
  multipass exec snap-packager-vm -- bash -c "cd snap-pi-hole && snapcraft"
  ```

---
#### Remote development (VS Code)
---

For a more integrated experience, use the **Remote - SSH** extension in VS Code to run the editor environment directly inside the VM.

1. **Generate and copy SSH keys**
   
   To allow secure connection from the host to the VM without a password, add the host SSH public key to the VM:
   ```bash
   # Retrieve the public key contents from the host (typically ~/.ssh/id_rsa.pub or ~/.ssh/id_ed25519.pub)
   # Inside the VM, append this key to the authorized keys file:
   multipass exec snap-packager-vm -- sh -c "echo 'ssh-ed25519 AAAAC3Nza...' >> ~/.ssh/authorized_keys"
   ```

2. **Get the VM IP address**
   
   Find the internal IP address of the virtual machine:
   ```bash
   multipass info snap-packager-vm
   ```

3. **Configure SSH on the host**
   
   Add a host configuration entry in the host SSH configuration file (typically `~/.ssh/config`):
   ```text
   Host snap-packager-vm
       HostName <VM_IP_ADDRESS>
       User ubuntu
       IdentityFile ~/.ssh/id_ed25519
   ```

4. **Connect VS Code**
   
   - Install the **Remote - SSH** extension in VS Code.
   - Click the Remote Explorer icon, select `snap-packager-vm`, and open the `/home/ubuntu/snap-pi-hole` directory.
   - This setup permits running git, terminal commands, and editor tools directly within the VM environment.

<a name="viewing-code-coverage"></a>
## Viewing code coverage

When you run BATS tests with `kcov` (either by running the non-interactive linter `./test_multipass.sh --lint`, using the interactive wizard, or running it manually), a coverage report is compiled inside the `coverage/` directory:

1. **Locate the Report**
   
   The reports are stored in static HTML format inside the repository directory at `coverage/index.html`.

2. **Open in Browser**
   
   Double-click the `coverage/index.html` file or run:
   ```bash
   xdg-open coverage/index.html
   ```
   This opens a line-by-line coverage view highlighting executed vs missed lines for launcher wrappers, setup diagnostics, and hooks.

---

<a name="next-steps"></a>
## Next steps

Now that your development environment is set up and you can build and verify the snap:
* Read the [[Architecture and Rationale|Explanation:-architecture-and-rationale]] to understand how snap layouts map file folders.
* Review [[Build-time Scripting and Patches|Explanation:-build-time-scripting-and-patches]] for details on how upstream scripts are modified for confinement.
