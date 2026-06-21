This reference preserves historical Multipass-based build and test workflows for the Pi-hole snap. These workflows are retained for comparison and troubleshooting. The supported contributor workflow is [Packaging a snap locally](./Tutorial:-packaging-a-snap-locally) with Canonical Workshop.

Historical commands in this reference run from the host unless the command uses `multipass exec`, which runs inside the named VM. Current Workshop commands run from the Linux host and execute the project action inside Workshop.

<!-- vale Canonical.004-Canonical-product-names = NO -->

<details>
<summary>&ensp;TABLE OF CONTENTS<br><sup>&emsp;&ensp;&thinsp;&thinsp;CLICK TO EXPAND</sup><br></summary>

- **[Workflow status](#workflow-status)**<br><sub>Supported and historical development paths</sub><br>
- **[Historical helper script](#historical-helper-script)**<br><sub>Helper script behavior and commands</sub><br>
- **[Manual builder VM workflow](#manual-builder-vm-workflow)**<br><sub>Former snap-packager-vm command map</sub><br>
- **[Manual test VM workflow](#manual-test-vm-workflow)**<br><sub>Former pihole-vm validation command map</sub><br>
- **[Shared folder workflow](#shared-folder-workflow)**<br><sub>Host editing with VM execution</sub><br>
- **[Legacy coverage output](#legacy-coverage-output)**<br><sub>Historical coverage report location</sub><br>

</details>

---

<a name="workflow-status"></a>

## Workflow status

| Workflow | Status | Replacement |
| --- | --- | --- |
| Canonical Workshop | Supported | Current contributor workflow. |
| Host Multipass Ubuntu Core verification | Supported for external runtime validation | Covered in [Packaging a snap locally](./Tutorial:-packaging-a-snap-locally#verify-on-ubuntu-core). |
| `test_multipass.sh` helper | Historical | Use Workshop actions for build, test, install, and smoke checks. |
| Manual `snap-packager-vm` workflow | Historical | Use Workshop `build`, `install`, and `smoke` actions. |
| Shared-folder Multipass workflow | Historical | Use the Workshop bind-mounted project workspace. |

---

<a name="historical-helper-script"></a>

## Historical helper script

| Item | Value |
| --- | --- |
| Script | `./test_multipass.sh` |
| Lint-only mode | `./test_multipass.sh --lint` |
| Former host dependencies | Multipass, Snapcraft, `yq`, Git, BATS, ShellCheck, pre-commit, `yamllint`, and `kcov` |
| Former responsibilities | Dependency checks, VM launch, local linting, unit tests, snap build, VM transfer, snap installation, interface connection, resolver configuration, service start, and DNS verification |

Historical host setup commands:

```bash
sudo snap install multipass
sudo snap install snapcraft --channel=9.x/stable --classic
sudo snap install yq
sudo apt update
sudo apt install -y git bats shellcheck pre-commit yamllint kcov
```

Historical script invocation:

```bash
./test_multipass.sh
```

---

<a name="manual-builder-vm-workflow"></a>

## Manual builder VM workflow

The historical manual workflow used a builder VM named `snap-packager-vm`.

| Task | Historical command |
| --- | --- |
| Launch builder VM | `multipass launch lts --name snap-packager-vm --cpus 4 --memory 8G` |
| Install VM packages | `multipass exec snap-packager-vm -- sudo apt install -y git bats shellcheck pre-commit yamllint kcov` |
| Install Snapcraft | `multipass exec snap-packager-vm -- sudo snap install snapcraft --channel=9.x/stable --classic` |
| Install `yq` | `multipass exec snap-packager-vm -- sudo snap install yq` |
| Clone repository | `multipass exec snap-packager-vm -- git clone https://github.com/rajannpatel/snap-pi-hole.git` |
| Build snap | `multipass exec snap-packager-vm -- bash -c "cd snap-pi-hole && snapcraft"` |
| Identify snap file | `SNAP_FILE=$(multipass exec snap-packager-vm -- bash -c "cd snap-pi-hole && ls -t *.snap \| head -n 1")` |

---

<a name="manual-test-vm-workflow"></a>

## Manual test VM workflow

The historical manual workflow used a separate test VM named `pihole-vm`.

| Task | Historical command |
| --- | --- |
| Transfer built snap to host | `multipass transfer snap-packager-vm:"/home/ubuntu/snap-pi-hole/$SNAP_FILE" .` |
| Launch test VM | `multipass launch lts --name pihole-vm --cpus 4 --memory 8G` |
| Transfer snap to test VM | `multipass transfer "$SNAP_FILE" pihole-vm:/home/ubuntu/` |
| Install snap | `multipass exec pihole-vm -- sudo snap install "/home/ubuntu/$SNAP_FILE" --dangerous` |
| Create resolver override directory | `multipass exec pihole-vm -- sudo mkdir -p /etc/systemd/resolved.conf.d` |
| Restart resolver | `multipass exec pihole-vm -- sudo systemctl restart systemd-resolved` |
| Start FTL | `multipass exec pihole-vm -- sudo snap start --enable pihole-by-rajannpatel.pihole-ftl` |
| Verify DNS | `multipass exec pihole-vm -- dig @127.0.0.1 example.com` |
| Show VM address | `multipass info pihole-vm` |

The resolver override content used this `systemd-resolved` drop-in:

```ini
[Resolve]
DNS=127.0.0.1
DNSStubListener=no
```

---

<a name="shared-folder-workflow"></a>

## Shared folder workflow

The historical shared-folder workflow mounted a host checkout into the builder VM.

| Task | Historical command |
| --- | --- |
| Mount host checkout | `multipass mount /path/to/host/snap-pi-hole snap-packager-vm:/home/ubuntu/snap-pi-hole` |
| Verify mount | `multipass exec snap-packager-vm -- ls /home/ubuntu/snap-pi-hole` |
| Run build from mounted checkout | `multipass exec snap-packager-vm -- bash -c "cd snap-pi-hole && snapcraft"` |

Remote editor access used SSH configuration for the `snap-packager-vm` host and opened `/home/ubuntu/snap-pi-hole` inside the VM.

---

<a name="legacy-coverage-output"></a>

## Legacy coverage output

| Item | Value |
| --- | --- |
| Coverage tool | `kcov` |
| Test framework | BATS |
| Historical output path | `coverage/index.html` |
| Current Workshop action | `workshop run snap-pi-hole -- coverage` |
| Current output path | `local-coverage/index.html` |

<!-- vale Canonical.004-Canonical-product-names = YES -->
