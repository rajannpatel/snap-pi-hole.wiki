This tutorial guides you through building the [Pi-hole snap](https://snapcraft.io/pihole-by-rajannpatel) locally, linting and testing the code, and verifying its functionality in Canonical Workshop.

By the end of this tutorial, you will have packaged a local build of the snap and verified its DNS resolution in the same clean Workshop environment used by contributors and coding agents.

<details>
<summary>&ensp;TABLE OF CONTENTS<br><sup>&emsp;&ensp;&thinsp;&thinsp;CLICK TO EXPAND</sup><br></summary>

- **[Key terms and technologies](#key-terms-and-technologies)**<br><sub>Core concepts and platform terminology</sub><br>
- **[Contributor development workflow](#contributor-development-workflow)**<br><sub>Use Workshop for snap package development</sub><br>
- **[Canonical Workshop environment](#canonical-workshop-environment)**<br><sub>Supported contributor and AI agent workflow</sub><br>
- **[Host Multipass Ubuntu Core verification](#host-multipass-ubuntu-core-verification)**<br><sub>External strict-confinement runtime checks</sub><br>
- **[Legacy VM-based workflows](#legacy-vm-based-workflows)**<br><sub>Historical VM workflow reference</sub><br>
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
* **[Canonical Workshop](https://github.com/canonical/workshop)**

    A developer environment manager by Canonical that builds isolated development containers using LXD, bind-mounting your project files and automating setups via SDKs.
* **[LXD](https://documentation.ubuntu.com/lxd/latest/)**

    Canonical's system container and virtual machine manager. Workshop uses LXD to create the project's isolated Linux development container.
* **[Multipass](https://multipass.run/)**

    A lightweight tool developed by Canonical that lets you launch and manage clean, isolated Ubuntu LTS virtual machines (VMs) with a single command (see the [Multipass website](https://multipass.run/)).
* **[Ubuntu Core](https://ubuntu.com/core)**

    A snap-based Ubuntu variant used here as an external runtime target for strict-confinement verification.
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

<a name="contributor-development-workflow"></a>
## Contributor development workflow

For contributor development, use Canonical Workshop. It is the only documented
and supported environment for building, testing, packaging, installing, and
smoke-testing changes to this snap package.

For detailed steps on installing your editor, preparing LXD and Workshop,
connecting to WSL2 or a Linux VM, and configuring AI coding agents to delegate
commands through `workshop run`, follow the
[[IDE and AI agent setup|How-to:-IDE-and-AI-agent-integration]] guide.

Historical VM build workflows are retained separately in the
[[Legacy VM workflows reference|Reference:-legacy-VM-workflows]]. They are not
the recommended contributor development environment.

Workshop runs builds in destructive mode inside an Ubuntu 26.04 LTS LXD container,
runs the unit test suite, installs the local snap, and forwards service ports
back to your host for browser and DNS verification.

Multipass still has an important role: it is the host-managed external runtime
target for Ubuntu Core and strict-confinement verification. Build the snap in
Workshop first, then test the resulting `.snap` in a Multipass Ubuntu Core VM
from the host.

---

<a name="canonical-workshop-environment"></a>
## Canonical Workshop environment

This path uses **Canonical Workshop** to construct an isolated LXD container for developing, testing, packaging, and smoke-testing the snap. The repository includes a `workshop.yaml` and a local `project-tools` SDK so contributors and coding agents get the same reproducible environment.

### 1. Install Workshop on your host

Install and initialize LXD, then install Workshop in your Linux environment:

```bash
sudo snap install --channel=6/stable lxd
sudo snap start --enable lxd.daemon
sudo usermod -aG lxd "$USER"
newgrp lxd
lxd init --auto
sudo snap install --classic workshop
```

For more background, see Canonical's
[LXD installation](https://documentation.ubuntu.com/lxd/latest/installing/) and
[LXD initialization](https://documentation.ubuntu.com/lxd/latest/howto/initialize/)
documentation.

> [!IMPORTANT]
> **Cross-Platform Compatibility (macOS & Windows)**:
> Canonical Workshop and LXD require Linux container primitives and cannot run natively on macOS or Windows.
> - **Windows**: Install [Git for Windows](https://git-scm.com/download/win) and use Git Bash for Windows host commands. Use Ubuntu on WSL2 with systemd enabled, then run the Linux setup commands inside the Ubuntu WSL terminal.
> - **macOS**: Use a Linux VM, for example with [Multipass](https://canonical.com/multipass/install), then run the Linux setup commands inside that VM.
>
> See [[IDE and AI agent setup|How-to:-IDE-and-AI-agent-integration]] for the full cross-platform setup.

### 2. Fork and clone the repository
Fork the repository on GitHub and clone your fork:
```bash
git clone https://github.com/YOUR_USERNAME/snap-pi-hole.git
cd snap-pi-hole
```

### 3. Launch the Workshop environment

Run the following command at the root of the project:

```bash
workshop launch snap-pi-hole
```

If this is the only Workshop definition in the project, `workshop launch` is also enough.

This command starts the container, mounts your repository inside it at `/project`, installs all dependencies (`bats`, `shellcheck`, Node.js, `npm`, `npx`, dashboard test dependencies, snap Chromium, `rg`, `fd`, `tree`, `jq`, `yq`, `git`, `gh`, `sed`, `awk`, `ruby`, `python3`, `uv`, `curl`, `wget`, `build-essential`, `make`, `kcov`, `pre-commit`, `yamllint`, DNS utilities, and Snapcraft 9.x), configures port 53 inside the container for Pi-hole, and registers pre-commit hooks automatically. The JavaScript workflow uses npm; Yarn is not installed by this Workshop.

> [!IMPORTANT]
> Run `workshop run snap-pi-hole -- doctor` before other actions. It checks
> snap Chromium, npm tooling, Snapcraft, and the agent utilities installed by
> the Workshop SDK.

After pulling changes that update `workshop.yaml` or `.workshop/tools/`, refresh
the existing Workshop environment:

```bash
workshop refresh snap-pi-hole
```

Action-only changes in `workshop.yaml` are picked up without a rebuild, but SDK
hook and toolchain changes need a refresh.

> [!TIP]
> `workshop refresh snap-pi-hole` can take several minutes and may be quiet while
> it installs apt packages, snap Chromium, and Snapcraft. If `doctor` reports a
> missing tool after a pull, refresh first and then rerun `doctor`.

> [!NOTE]
> The repository includes editor preflight tasks. VS Code warns on folder open
> if Workshop is not ready. In Zed, run `task: spawn` and choose
> `Workshop: Doctor` before asking an AI agent to build, test, or lint.

### 4. Run Developer Actions

Run named actions inside the isolated container:

* **Check the environment**

   ```bash
   workshop run snap-pi-hole -- doctor
   ```
* **Print repository and snap context**

   ```bash
   workshop run snap-pi-hole -- context
   ```
* **Linting and pre-commit checks**

   ```bash
   workshop run snap-pi-hole -- lint
   ```
* **Run BATS unit tests**

   ```bash
   workshop run snap-pi-hole -- test
   ```

   To narrow scope, pass a test path:

   ```bash
   workshop run snap-pi-hole -- test tests/unit/hooks.bats
   ```
* **Run dashboard JavaScript checks**

   ```bash
   workshop run snap-pi-hole -- deps-js
   workshop run snap-pi-hole -- test-jsdom
   workshop run snap-pi-hole -- test-playwright-snap
   workshop run snap-pi-hole -- lint-js
   workshop run snap-pi-hole -- format-check
   ```

   > [!NOTE]
   > Run `deps-js` after pulling changes to `tests/package-lock.json`. The
   > project uses npm and does not install Yarn in Workshop.

   > [!WARNING]
   > If `test-playwright-snap` fails because `/snap/bin/chromium` is missing,
   > run `workshop run snap-pi-hole -- doctor`. A missing Chromium check means
   > the Workshop needs `workshop refresh snap-pi-hole`.
* **Run unit tests with code coverage**

   ```bash
   workshop run snap-pi-hole -- coverage
   ```
* **Compile the Snap package**

   ```bash
   workshop run snap-pi-hole -- build
   ```
* **Install and run the snap inside the Workshop**

   ```bash
   workshop run snap-pi-hole -- install
   ```
* **Smoke-test the installed snap**

   ```bash
   workshop run snap-pi-hole -- smoke
   ```
* **View recent service logs**

   ```bash
   workshop run snap-pi-hole -- logs 200
   ```

### 5. Access and Test from your Host

The Workshop definition sets up tunnel connections from the Pi-hole services in the container to your host machine:

| Host endpoint | Workshop service |
| --- | --- |
| `localhost:8080/tcp` | Pi-hole admin web service on `localhost:80/tcp` |
| `localhost:5300/tcp` | Pi-hole DNS on `localhost:53/tcp` |
| `localhost:5300/udp` | Pi-hole DNS on `localhost:53/udp` |

After building and installing the snap, open the Admin Web Console from your host:

```text
http://localhost:8080/admin
```

Run a DNS lookup on your host targeting port 5300:

```bash
dig @localhost -p 5300 example.com
```

This is also the supported path for agentic AI development. Under this model:
* **Host Execution**

   The AI agent (running inside VS Code or Zed extensions) runs on the host (or inside the WSL/VM environment).
* **Wrapper Delegation**

   The agent delegates all actions (`context`, `test`, `lint`, `build`, `install`, and `smoke`) into the container using the `workshop run` command rather than invoking local shell utilities directly.
* **Instant Parity**

   Any changes made by the agent are reflected immediately in the container because the project workspace is bind-mounted.

---

<a name="host-multipass-ubuntu-core-verification"></a>
## Host Multipass Ubuntu Core verification
<a name="host-ubuntu-core-verification"></a>

Use this flow when a change affects confinement, interfaces, services, hooks, or
Ubuntu Core behavior. Workshop remains the build environment; Multipass runs on
the host as the external strict-confinement target.

Build the snap in Workshop:

```bash
workshop run snap-pi-hole -- build
```

From the host, launch an Ubuntu Core VM and install the built snap:

```bash
SNAP_FILE="$(ls -t ./*.snap | head -n 1)"
multipass launch core26 --name pihole-core-test --cpus 2 --memory 4G --disk 10G
tests/scripts/multipass-wait-snapd-stable.sh pihole-core-test
multipass exec pihole-core-test -- sudo mkdir -p /etc/systemd/resolved.conf.d
multipass exec pihole-core-test -- bash -c \
  "printf '[Resolve]\nDNS=127.0.0.1\nDNSStubListener=no\n' | sudo tee /etc/systemd/resolved.conf.d/pihole.conf"
multipass exec pihole-core-test -- sudo systemctl restart systemd-resolved
multipass transfer "$SNAP_FILE" pihole-core-test:/home/ubuntu/pihole.snap
multipass exec pihole-core-test -- sudo snap install /home/ubuntu/pihole.snap --dangerous
tests/scripts/multipass-wait-snapd-stable.sh pihole-core-test
```

Connect the interfaces used by the CI Ubuntu Core job, start FTL, and run the
snap diagnostic command:

```bash
for plug in network-bind network-control firewall-control network-observe \
            system-observe hardware-observe mount-observe process-control \
            time-control; do
  multipass exec pihole-core-test -- \
    sudo snap connect "pihole-by-rajannpatel:$plug" || true
done

multipass exec pihole-core-test -- \
  sudo snap start --enable pihole-by-rajannpatel.pihole-ftl
multipass exec pihole-core-test -- \
  sudo snap alias pihole-by-rajannpatel.pihole pihole
tests/scripts/multipass-wait-snapd-stable.sh pihole-core-test
multipass exec pihole-core-test -- pihole snap-check
```

Remove the VM when finished:

```bash
multipass delete --purge pihole-core-test
```

---

<a name="legacy-vm-based-workflows"></a>
## Legacy VM-based workflows

Historical VM build workflows, including `test_multipass.sh`, manual
`snap-packager-vm` packaging, shared folders, and remote IDE setup, have moved
to [[Legacy VM workflows|Reference:-legacy-VM-workflows]].

Those workflows are retained for reference only. Contributors should use
Workshop for development and the host Multipass Ubuntu Core flow above for
strict-confinement runtime verification.

---

<a name="viewing-code-coverage"></a>
## Viewing code coverage

Run the Workshop coverage action:

```bash
workshop run snap-pi-hole -- coverage
```

The action runs BATS tests through `kcov`, applies the local report styling, and
writes static HTML output to `local-coverage/`.

1. **Locate the Report**
   
   The report is stored at `local-coverage/index.html`.

2. **Open in Browser**
   
   Open the file directly or run:
   ```bash
   xdg-open local-coverage/index.html
   ```
   This opens a line-by-line coverage view highlighting executed vs missed lines for launcher wrappers, setup diagnostics, and hooks.

---

<a name="next-steps"></a>
## Next steps

Now that your Workshop environment is set up and you can build and verify the snap:
* Read the [[Architecture and Rationale|Explanation:-architecture-and-rationale]] to understand how snap layouts map file folders.
* Review [[Build-time Scripting and Patches|Explanation:-build-time-scripting-and-patches]] for details on how upstream scripts are modified for confinement.
