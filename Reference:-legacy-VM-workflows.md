This reference preserves historical virtual-machine workflows for building and
testing the Pi-hole snap with [Multipass](https://canonical.com/multipass/install).

These workflows are not the supported contributor development environment.
Use [[Packaging a snap locally|Tutorial:-packaging-a-snap-locally]] for the
current Canonical Workshop workflow. Use the
[[host Multipass Ubuntu Core verification|Tutorial:-packaging-a-snap-locally#host-ubuntu-core-verification]]
flow in that tutorial when strict-confinement runtime validation is needed.

<details>
<summary>&ensp;TABLE OF CONTENTS<br><sup>&emsp;&ensp;&thinsp;&thinsp;CLICK TO EXPAND</sup><br></summary>

- **[Legacy Multipass helper](#legacy-multipass-helper)**<br><sub>Historical helper script workflow</sub><br>
- **[Legacy manual Multipass workflow](#legacy-manual-multipass-workflow)**<br><sub>Manual VM build and verification flow</sub><br>
- **[Shared folders and IDE integration](#shared-folders-and-ide-integration)**<br><sub>Host editing with VM execution</sub><br>
- **[Legacy coverage reports](#legacy-coverage-reports)**<br><sub>Coverage output from historical VM flows</sub><br>

</details>

---

<a name="legacy-multipass-helper"></a>
## Legacy Multipass helper

<!-- vale Canonical.004-Canonical-product-names = no -->
The historical Multipass helper script remains in the repository for diagnostics
and VM workflow reference. It is not the supported contributor development
environment. Use Workshop for normal development and pull request verification,
then use the host Multipass Ubuntu Core flow in the packaging tutorial when
strict-confinement runtime verification is needed.
<!-- vale Canonical.004-Canonical-product-names = yes -->

### 1. Install host dependencies

Open your terminal and run the following commands to install the required
packaging and testing tools on your Linux host:

For current product installation details, see the
<a href="https://canonical.com/multipass/install">Multipass installation guide</a>
and [Snapcraft documentation](https://snapcraft.io/docs).

```bash
# Install Multipass to manage virtual machines
sudo snap install multipass

# Install the same Snapcraft major channel used by CI
sudo snap install snapcraft --channel=9.x/stable --classic

# Install the Go-based yq tool for YAML parsing
sudo snap install yq

# Install git, bats, shellcheck, pre-commit, yamllint, and kcov
sudo apt update
sudo apt install -y git bats shellcheck pre-commit yamllint kcov
```

### 2. Clone the repository

Clone the source code to your machine and change into the project directory:

> [!NOTE]
> **Forking the repository** To contribute changes back to the project, first
> fork the repository on GitHub and clone the fork instead of the upstream
> repository. This ensures that changes can be pushed to a personal repository
> to open a pull request.

```bash
git clone https://github.com/rajannpatel/snap-pi-hole.git
cd snap-pi-hole
```

### 3. Set up pre-commit hooks

Register the pre-commit hook to automatically run ShellCheck on modified shell
files before committing:

```bash
pre-commit install
```

### 4. Run the interactive script

Start the developer wizard by running the script:

```bash
./test_multipass.sh
```

> [!TIP]
> **Running lint and tests directly**: If you only want to run static analysis
> (`shellcheck`) and unit tests (`bats`) with coverage without launching or
> managing virtual machines, you can run the non-interactive linter directly:
>
> ```bash
> ./test_multipass.sh --lint
> ```

### 5. What the script does

Once launched, the interactive script guides you through the process:

1. **Pre-flight check**

   Scans your host system to verify which dependencies are installed.

2. **Background launch**

   Starts launching the target Multipass VM in the background immediately.

3. **Local linting and unit tests**

   Offers to run ShellCheck and BATS unit tests on your host while the VM boots.

4. **Clean and build**

   Prompts you to build the snap. It runs `snapcraft clean` and `snapcraft` to
   compile the source code into a `.snap` file using the
   [`core26`](https://snapcraft.io/docs/base-snaps) build environment.

5. **Transfer and installation**

   Transfers the newly built snap file into the running VM and installs it.

6. **Interface connection**

   Automatically connects security interfaces such as `network-observe` and
   `network-bind`.

7. **Alias configuration**

   Sets up command aliases so you can run standard `pihole` commands directly
   in the VM shell.

8. **DNS stub resolver handling**

   Disables conflicting DNS listeners on the VM and starts the Pi-hole FTL
   service.

9. **Success summary**

   Prints the IP address of the VM, the admin console URL, and asks if you
   would like to keep the VM running or delete it.

### 6. Verify DNS resolution

Open a second terminal window on your host and perform a DNS lookup against the
IP address printed by the script:

```bash
# Replace <VM_IP> with the IP address printed by the script
dig @<VM_IP> example.com
```

Confirm that the lookup returns `status: NOERROR` and successfully resolves the
domain. You can also open a web browser and visit `http://<VM_IP>/admin` to
access the Pi-hole admin console.

---

<a name="legacy-manual-multipass-workflow"></a>
## Legacy manual Multipass workflow

This historical workflow isolates packaging inside a dedicated builder VM
(`snap-packager-vm`) and tests the resulting package inside a separate clean VM
(`pihole-vm`). It is retained for reference only. Contributors should use
Workshop.

### 1. Set up your snap packaging environment

Download and run the installer for your operating system from Canonical's
[Multipass installation guide](https://canonical.com/multipass/install).

Once installed, open your command prompt or terminal and launch a virtual
machine named `snap-packager-vm`:

```bash
multipass launch lts --name snap-packager-vm --cpus 4 --memory 8G
```

### 2. Install VM tools

Run the following commands to install Git, ShellCheck, BATS, Snapcraft, and `yq`
inside the newly created virtual machine:

```bash
multipass exec snap-packager-vm -- sudo apt update
multipass exec snap-packager-vm -- sudo apt install -y git bats shellcheck pre-commit yamllint kcov
multipass exec snap-packager-vm -- sudo snap install snapcraft --channel=9.x/stable --classic
multipass exec snap-packager-vm -- sudo snap install yq
```

### 3. Clone and package the snap inside the VM

Run the following commands from your host terminal to clone, test, and package
the snap package inside the VM:

1. **Clone the repository and set up hooks**

   Clone the source code repository and register the pre-commit hook:

   > [!NOTE]
   > **Forking the repository** To contribute changes back to the project,
   > first fork the repository on GitHub and clone the fork instead of the
   > upstream repository.

   ```bash
   multipass exec snap-packager-vm -- git clone https://github.com/rajannpatel/snap-pi-hole.git
   multipass exec snap-packager-vm -- bash -c "cd snap-pi-hole && pre-commit install"
   ```

2. **Lint and test the code**

   Run static analysis, unit tests, and coverage:

   ```bash
   multipass exec snap-packager-vm -- bash -c "cd snap-pi-hole && shellcheck -x \$(grep -rl '^#!/.*sh' snap/local/runtime/ snap/local/build/ snap/hooks/) && mkdir -p coverage && kcov --include-path=\$PWD/snap/local,\$PWD/snap/hooks --dump-summary \$PWD/coverage bats -r tests/unit/"
   ```

   Confirm that all test cases finish successfully with `0 failures`.

3. **Package the snap**

   Trigger Snapcraft inside the VM:

   ```bash
   multipass exec snap-packager-vm -- bash -c "cd snap-pi-hole && snapcraft"
   ```

4. **Identify the built snap filename**

   Find the compiled snap package filename:

   ```bash
   SNAP_FILE=$(multipass exec snap-packager-vm -- bash -c "cd snap-pi-hole && ls -t *.snap | head -n 1")
   ```

### 4. Verify on Ubuntu LTS via Multipass

To verify that your packaged snap behaves correctly under strict confinement,
test it inside a fresh Ubuntu LTS VM.

1. **Retrieve the snap package file**

   Copy the packaged snap file from the builder VM to your host machine:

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

   Ubuntu runs a default resolver stub listener on port 53. Disable the stub
   resolver and start the Pi-hole service:

   ```bash
   multipass exec pihole-vm -- sudo mkdir -p /etc/systemd/resolved.conf.d
   multipass exec pihole-vm -- sh -c 'printf "[Resolve]\nDNS=127.0.0.1\nDNSStubListener=no\n" | sudo tee /etc/systemd/resolved.conf.d/pihole.conf'
   multipass exec pihole-vm -- sudo systemctl restart systemd-resolved
   multipass exec pihole-vm -- sudo snap start --enable pihole-by-rajannpatel.pihole-ftl
   ```

5. **Verify DNS resolution**

   Perform a test lookup using `dig` against the local DNS server inside the
   testing VM:

   ```bash
   multipass exec pihole-vm -- dig @127.0.0.1 example.com
   ```

   Confirm that the lookup returns `status: NOERROR` and resolves the domain
   successfully. To view the web admin console, retrieve the IP address:

   ```bash
   multipass info pihole-vm
   ```

   Open a web browser on your host machine and visit
   `http://<pihole-vm-IP>/admin`.

---

<a name="shared-folders-and-ide-integration"></a>
## Shared folders and IDE integration

When using the legacy VM workflow, mounting the project directory allows the
use of an IDE on the host machine while executing builds and tests inside the
VM.

### Mount host directories

To synchronize source code between the host operating system and the Multipass
VM, use the mount command.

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

   This mount ensures that any file edits made on the host are immediately
   reflected inside the VM.

3. **Verify the mount**

   List the files inside the VM to confirm the mount is active:

   ```bash
   multipass exec snap-packager-vm -- ls /home/ubuntu/snap-pi-hole
   ```

### Integrate with VS Code and other IDEs

With the directory mounted, developers can interact with the git checkout using
their host editor or configure a remote workspace.

**Host-based editing**

- Open the local folder `/path/to/host/snap-pi-hole` directly in VS Code,
  IntelliJ, or other host editors.
- Edit code, manage git branches, and view diffs natively on the host machine.
- Run builds or execute BATS tests inside the VM terminal via Multipass
  commands:

  ```bash
  multipass exec snap-packager-vm -- bash -c "cd snap-pi-hole && snapcraft"
  ```

**Remote development with VS Code**

For a more integrated experience, use the
[Remote - SSH extension in VS Code](https://code.visualstudio.com/docs/remote/ssh)
to run the editor environment directly inside the VM.

1. **Generate and copy SSH keys**

   To allow secure connection from the host to the VM without a password, add
   the host SSH public key to the VM:

   ```bash
   multipass exec snap-packager-vm -- sh -c "echo 'ssh-ed25519 AAAAC3Nza...' >> ~/.ssh/authorized_keys"
   ```

2. **Get the VM IP address**

   Find the internal IP address of the virtual machine:

   ```bash
   multipass info snap-packager-vm
   ```

3. **Configure SSH on the host**

   Add a host configuration entry in the host SSH configuration file, typically
   `~/.ssh/config`:

   ```text
   Host snap-packager-vm
       HostName <VM_IP_ADDRESS>
       User ubuntu
       IdentityFile ~/.ssh/id_ed25519
   ```

4. **Connect VS Code**

   Install the Remote - SSH extension in VS Code, select `snap-packager-vm`, and
   open `/home/ubuntu/snap-pi-hole`.

---

<a name="legacy-coverage-reports"></a>
## Legacy coverage reports

When you run BATS tests with `kcov` in the historical VM flows, a coverage
report is compiled inside the `coverage/` directory:

1. **Locate the report**

   The reports are stored in static HTML format inside the repository directory
   at `coverage/index.html`.

2. **Open in browser**

   Open the file directly, or run:

   ```bash
   xdg-open coverage/index.html
   ```

   This opens a line-by-line coverage view highlighting executed and missed
   lines for launcher wrappers, setup diagnostics, and hooks.
