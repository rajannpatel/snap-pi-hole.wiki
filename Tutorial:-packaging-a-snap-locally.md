This tutorial guides you through building the Pi-hole snap locally with Canonical Workshop. You will clone the repository, launch the Workshop environment, run checks, build the snap, install it in the Workshop container, verify DNS behavior, and clean up the local installation.

The tutorial is intended for contributors learning the project workflow. For editor and AI agent setup, see [IDE and AI agent setup](./How-to:-IDE-and-AI-agent-integration). For a command lookup, see [Workshop actions and agent workflows](./Reference:-Workshop-actions-and-agent-workflows).

Completing this tutorial should take approximately 45 minutes after Workshop and LXD are installed.

<details>
<summary>&ensp;TABLE OF CONTENTS<br><sup>&emsp;&ensp;&thinsp;&thinsp;CLICK TO EXPAND</sup><br></summary>

- **[Prepare the development environment](#prepare-the-development-environment)**<br><sub>Install Workshop and clone the repository</sub><br>
- **[Launch Workshop](#launch-workshop)**<br><sub>Create the isolated build environment</sub><br>
- **[Run project checks](#run-project-checks)**<br><sub>Verify tooling, linting, and tests</sub><br>
- **[Build the snap](#build-the-snap)**<br><sub>Create a local snap artifact</sub><br>
- **[Install and smoke-test the snap](#install-and-smoke-test-the-snap)**<br><sub>Run Pi-hole inside Workshop</sub><br>
- **[Inspect coverage](#inspect-coverage)**<br><sub>Generate and open local test coverage</sub><br>
- **[Verify on Ubuntu Core](#verify-on-ubuntu-core)**<br><sub>Use Multipass for external runtime validation</sub><br>
- **[Clean up](#clean-up)**<br><sub>Remove local test resources</sub><br>
- **[Summary](#summary)**<br><sub>Review the completed workflow</sub><br>

</details>

---

<a name="prepare-the-development-environment"></a>

## Prepare the development environment

Workshop runs on Linux and uses LXD containers. On Windows, run Workshop inside Ubuntu on WSL2 with systemd enabled. On macOS, run Workshop inside a Linux VM.

Before starting, make sure the development environment has:

- LXD installed and initialized
- Canonical Workshop installed
- Git installed
- Access to a terminal in the Linux environment
- At least `40G` of disk space available for builds and test artifacts

In the Linux development environment, install and initialize the required tools:

```bash
sudo snap install --channel=6/stable lxd
sudo snap start --enable lxd.daemon
sudo usermod -aG lxd "$USER"
newgrp lxd
lxd init --auto
sudo snap install --classic workshop
```

In the Linux development environment, clone the fork:

```bash
mkdir -p ~/Projects
cd ~/Projects
git clone https://github.com/YOUR_USERNAME/snap-pi-hole.git
cd snap-pi-hole
```

Replace `YOUR_USERNAME` with the GitHub account that owns the fork.

---

<a name="launch-workshop"></a>

## Launch Workshop

In the Linux development environment, launch the project Workshop from the repository root:

```bash
workshop launch snap-pi-hole
```

Workshop creates an LXD container, bind-mounts the repository at `/project`, installs the project toolchain, and registers the project actions.

In the Linux development environment, check that the Workshop environment is ready:

```bash
workshop run snap-pi-hole -- doctor
```

In the Linux development environment, print the project context:

```bash
workshop run snap-pi-hole -- context
```

If `doctor` reports missing tools after pulling repository changes, refresh the Workshop environment:

```bash
workshop refresh snap-pi-hole
workshop run snap-pi-hole -- doctor
```

---

<a name="run-project-checks"></a>

## Run project checks

In the Linux development environment, run the project lint checks inside Workshop:

```bash
workshop run snap-pi-hole -- lint
```

In the Linux development environment, run the unit tests inside Workshop:

```bash
workshop run snap-pi-hole -- test
```

In the Linux development environment, run a focused unit test file inside Workshop when iterating on hook behavior:

```bash
workshop run snap-pi-hole -- test tests/unit/hooks.bats
```

In the Linux development environment, run the dashboard checks inside Workshop:

```bash
workshop run snap-pi-hole -- deps-js
workshop run snap-pi-hole -- lint-js
workshop run snap-pi-hole -- test-jsdom
workshop run snap-pi-hole -- test-playwright-snap
workshop run snap-pi-hole -- format-check
```

The dashboard checks use npm and Playwright-managed Chromium from the Workshop environment.

---

<a name="build-the-snap"></a>

## Build the snap

In the Linux development environment, build a local snap artifact inside Workshop:

```bash
workshop run snap-pi-hole -- build
```

When the build completes, list the generated snap files from the repository root in the Linux development environment:

```bash
ls -1 *.snap
```

The filename includes the snap name, architecture, and build metadata.

---

<a name="install-and-smoke-test-the-snap"></a>

## Install and smoke-test the snap

In the Linux development environment, install the built snap inside the Workshop environment:

```bash
workshop run snap-pi-hole -- install
```

In the Linux development environment, run the smoke test inside Workshop:

```bash
workshop run snap-pi-hole -- smoke
```

The Workshop definition forwards service ports from the container to the Linux development environment:

| Linux development environment endpoint | Workshop service |
| --- | --- |
| `localhost:8080/tcp` | Pi-hole web interface on `localhost:80/tcp` |
| `localhost:5300/tcp` | Pi-hole DNS on `localhost:53/tcp` |
| `localhost:5300/udp` | Pi-hole DNS on `localhost:53/udp` |

Open the web interface from the Linux development environment:

```text
http://localhost:8080/admin
```

If `dig` is available in the Linux development environment, query the Workshop DNS tunnel:

```bash
dig @localhost -p 5300 example.com
```

The response should include `status: NOERROR`.

---

<a name="inspect-coverage"></a>

## Inspect coverage

In the Linux development environment, generate local coverage output inside Workshop:

```bash
workshop run snap-pi-hole -- coverage
```

In the Linux development environment, open the generated report:

```bash
xdg-open local-coverage/index.html
```

The report shows line coverage for the shell launchers, setup diagnostics, hooks, and related test targets.

---

<a name="verify-on-ubuntu-core"></a>

## Verify on Ubuntu Core

Use this section when a change affects confinement, snap interfaces, services, hooks, or Ubuntu Core behavior. Workshop remains the build environment. Run Multipass commands for the external Ubuntu Core target in the Linux development environment.

In the Linux development environment, build the snap first:

```bash
workshop run snap-pi-hole -- build
```

In the Linux development environment, select the newest local snap artifact:

```bash
SNAP_FILE="$(ls -t ./*.snap | head -n 1)"
```

In the Linux development environment, launch an Ubuntu Core VM:

```bash
multipass launch core:core26 --name pihole-core-test --cpus 2 --memory 4G --disk 10G
```

In the Linux development environment, wait for snapd to settle:

```bash
tests/scripts/multipass-wait-snapd-stable.sh pihole-core-test
```

In the Linux development environment, disable the local DNS stub listener in the VM:

```bash
multipass exec pihole-core-test -- sudo mkdir -p /etc/systemd/resolved.conf.d
multipass exec pihole-core-test -- bash -c \
  "printf '[Resolve]\nDNS=127.0.0.1\nDNSStubListener=no\n' | sudo tee /etc/systemd/resolved.conf.d/pihole.conf"
multipass exec pihole-core-test -- sudo systemctl restart systemd-resolved
```

In the Linux development environment, transfer and install the local snap:

```bash
multipass transfer "$SNAP_FILE" pihole-core-test:/home/ubuntu/pihole.snap
multipass exec pihole-core-test -- sudo snap install /home/ubuntu/pihole.snap --dangerous
tests/scripts/multipass-wait-snapd-stable.sh pihole-core-test
```

In the Linux development environment, connect the interfaces used by the Ubuntu Core verification job:

```bash
for plug in network-bind network-control firewall-control network-observe \
            system-observe hardware-observe mount-observe process-control \
            time-control; do
  multipass exec pihole-core-test -- \
    sudo snap connect "pihole-by-rajannpatel:$plug" || true
done
```

In the Linux development environment, start FTL and run diagnostics in the VM:

```bash
multipass exec pihole-core-test -- \
  sudo snap start --enable pihole-by-rajannpatel.pihole-ftl
multipass exec pihole-core-test -- \
  sudo snap alias pihole-by-rajannpatel.pihole pihole
tests/scripts/multipass-wait-snapd-stable.sh pihole-core-test
multipass exec pihole-core-test -- pihole snap-check
```

The diagnostic output should report that the service can bind to the required DNS port.

---

<a name="clean-up"></a>

## Clean up

In the Linux development environment, remove the snap from the Workshop environment:

```bash
workshop run snap-pi-hole -- uninstall
```

In the Linux development environment, remove the Ubuntu Core VM if you created it:

```bash
multipass delete --purge pihole-core-test
```

In the Linux development environment, remove generated build state when it is no longer needed:

```bash
workshop run snap-pi-hole -- clean
```

---

<a name="summary"></a>

## Summary

In this tutorial, you launched the Workshop environment, ran project checks, built the Pi-hole snap, installed it in Workshop, smoke-tested the local service, generated coverage, and optionally verified the snap on Ubuntu Core.

Next, review the supporting contributor documentation:

- [IDE and AI agent setup](./How-to:-IDE-and-AI-agent-integration)
- [Workshop actions and agent workflows](./Reference:-Workshop-actions-and-agent-workflows)
- [Build-time scripting and patches](./Explanation:-build-time-scripting-and-patches)
- [Legacy VM workflows](./Reference:-legacy-VM-workflows)
