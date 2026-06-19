Set up an editor and AI coding agent workflow for contributing to the Pi-hole snap. Use Canonical Workshop as the supported execution environment, and run project tools through Workshop actions instead of running them directly on the host. For command and task lookup details, see [[Workshop actions and agent workflows|Reference:-Workshop-actions-and-agent-workflows]].

<details>
<summary>&ensp;TABLE OF CONTENTS<br><sup>&emsp;&ensp;&thinsp;&thinsp;CLICK TO EXPAND</sup><br></summary>

- **[Install an editor](#install-an-editor)**<br><sub>Choose VS Code or Zed</sub><br>
- **[Prepare a Linux environment](#prepare-a-linux-environment)**<br><sub>Use Linux, WSL2, or a macOS VM</sub><br>
- **[Fork and clone the repository](#fork-and-clone-the-repository)**<br><sub>Put the checkout in the Linux filesystem</sub><br>
- **[Open the workspace](#open-the-workspace)**<br><sub>Connect the editor to the Linux checkout</sub><br>
- **[Launch Workshop](#launch-workshop)**<br><sub>Start and verify the project environment</sub><br>
- **[Configure AI coding agents](#configure-ai-coding-agents)**<br><sub>Load AGENTS.md and route commands through Workshop</sub><br>
- **[Prepare wiki context](#prepare-wiki-context)**<br><sub>Clone the documentation repository when needed</sub><br>
- **[Run verification commands](#run-verification-commands)**<br><sub>Build, test, and lint through Workshop</sub><br>

</details>

---

<a name="install-an-editor"></a>

## Install an editor

Install one supported editor for the host desktop.

For VS Code on Linux:

```bash
sudo snap install code --classic
```

For VS Code on macOS or Windows, install the official desktop package and add the relevant remote extension:

- WSL extension for Windows with WSL2
- Remote - SSH extension for Linux VMs

For Zed on Linux or macOS:

```bash
curl https://zed.dev/install.sh | sh
```

For Zed on Windows, install the Windows package and use its WSL remote workflow.

On Windows, install Git for Windows and run host-side Bash commands from Git Bash. Run Linux setup and Workshop commands inside the Ubuntu WSL terminal.

---

<a name="prepare-a-linux-environment"></a>

## Prepare a Linux environment

Run project commands from one of these Linux environments:

| Host OS | Linux environment |
| --- | --- |
| Linux | The local Linux host |
| Windows | Ubuntu on WSL2 with systemd enabled |
| macOS | A Linux VM, usually created with Multipass |

On a Linux host or inside WSL2, install and initialize LXD, then install Workshop:

```bash
sudo snap install --channel=6/stable lxd
sudo snap start --enable lxd.daemon
sudo usermod -aG lxd "$USER"
newgrp lxd
lxd init --auto
sudo snap install --classic workshop
```

On Windows, enable systemd in Ubuntu WSL if it is not already enabled. Add this to `/etc/wsl.conf` inside Ubuntu:

```ini
[boot]
systemd=true
```

Then restart WSL from PowerShell:

```powershell
wsl --shutdown
```

On macOS, create a Linux VM and install LXD plus Workshop inside it:

```bash
multipass launch 26.04 --name workshop-vm --cpus 4 --memory 8G --disk 40G
multipass shell workshop-vm
sudo snap install --channel=6/stable lxd
sudo snap start --enable lxd.daemon
sudo usermod -aG lxd "$USER"
newgrp lxd
lxd init --auto
sudo snap install --classic workshop
exit
```

---

<a name="fork-and-clone-the-repository"></a>

## Fork and clone the repository

Fork the `snap-pi-hole` repository, then clone the fork in the Linux environment.

Use a Linux filesystem path:

| Host OS | Recommended checkout path |
| --- | --- |
| Linux | `~/Projects/snap-pi-hole` |
| Windows | `/home/<user>/Projects/snap-pi-hole` inside WSL2 |
| macOS | `/home/ubuntu/Projects/snap-pi-hole` inside `workshop-vm` |

Clone the fork:

```bash
mkdir -p ~/Projects
cd ~/Projects
git clone https://github.com/YOUR_USERNAME/snap-pi-hole.git
cd snap-pi-hole
```

---

<a name="open-the-workspace"></a>

## Open the workspace

Open the repository from the Linux environment where it was cloned.

On Linux:

```bash
code .
```

Or:

```bash
zed .
```

On Windows with WSL2, open VS Code from the WSL terminal:

```bash
cd ~/Projects/snap-pi-hole
code .
```

For Zed on Windows, use the Zed WSL remote workflow and keep project commands in the WSL terminal.

On macOS, connect to the Multipass VM over SSH. Add a host entry to `~/.ssh/config`:

```text
Host workshop-vm
    HostName <vm-ip>
    User ubuntu
    IdentityFile ~/.ssh/id_ed25519
```

Open this remote folder in VS Code Remote - SSH or Zed SSH remote development:

```text
/home/ubuntu/Projects/snap-pi-hole
```

---

<a name="launch-workshop"></a>

## Launch Workshop

From the editor terminal in the repository root, launch Workshop:

```bash
workshop launch snap-pi-hole
```

Check the environment:

```bash
workshop run snap-pi-hole -- doctor
workshop run snap-pi-hole -- context
```

Refresh Workshop after pulling changes that update `workshop.yaml` or `.workshop/tools/`:

```bash
workshop refresh snap-pi-hole
```

Use the committed editor tasks when available. The editor task files include Workshop lifecycle, test, lint, build, install, smoke, and wiki inspection tasks.

- VS Code: `Workshop: Open Check`, `Workshop: Launch`, `Workshop: Doctor`, `Workshop: Refresh`, and `Workshop: Context`
- Zed: `Workshop: Doctor`, `Workshop: Launch`, `Workshop: Refresh`, and `Workshop: Context`

See [[Workshop actions and agent workflows|Reference:-Workshop-actions-and-agent-workflows]] for the full action and task reference.

> [!IMPORTANT]
> Treat a failed Workshop preflight as an environment readiness issue. Do not
> run project commands such as `npm`, `snapcraft`, `bats`, or `shellcheck`
> directly on the host as a workaround.

---

<a name="configure-ai-coding-agents"></a>

## Configure AI coding agents

Use `AGENTS.md` as the instruction source for AI coding agents. The file tells agents which generated paths to avoid, which Workshop commands to use, and how to select roles by model capability.

For Zed, create `.zed/settings.json` in the repository root:

```json
{
  "custom_instructions": "AGENTS.md"
}
```

Keep API keys and provider settings in the global Zed settings file, not in repository settings.

For other agents, point the tool at `AGENTS.md` and instruct it to run project tools through:

```bash
workshop run snap-pi-hole -- <action>
```

Use the `.agents/` files when splitting work across planner, implementer, and reviewer threads. Select models from an explicit list supplied by the developer, the IDE model picker, an agent CLI, an inline assistant, a model gateway, or a local runtime. Do not inspect secrets or private provider configuration to infer model access.

| Role | File | Purpose |
| --- | --- | --- |
| Architect | `.agents/roles/architect.md` | Inspect the repository and produce one implementation packet. |
| Implementer | `.agents/roles/implementer.md` | Apply the packet, run the listed checks, and stop at blockers. |
| Reviewer | `.agents/roles/reviewer.md` | Review the diff, scope, and verification results. |

Use `.agents/templates/model-selection.md` before delegating work across multiple models. Use `.agents/templates/implementation-packet.md` for delegated changes. Use `.agents/templates/wiki-update-proposal.md` when a main repository change needs documentation updates but should not edit the wiki directly.

Keep secrets out of committed files. Pass tokens and runtime selections through the configured tool or environment:

```bash
workshop run --env MODEL_NAME=<model-name> snap-pi-hole -- context
```

---

<a name="prepare-wiki-context"></a>

## Prepare wiki context

The main repository does not clone the wiki automatically. Clone the separate wiki repository into `.wiki/` only when the task requires current documentation context:

```bash
git clone https://github.com/rajannpatel/snap-pi-hole.wiki.git .wiki
```

Pull the latest wiki content before reading it:

```bash
git -C .wiki pull --ff-only
```

Treat `.wiki/` as read-only unless a maintainer explicitly assigns direct wiki edits. For contributor changes, include a wiki update proposal in the agent response instead of committing `.wiki/` changes from the main repository checkout.

Use the committed wiki tasks when available:

- VS Code and Zed: `Wiki: Pull Latest`, `Wiki: Status`, and `Wiki: Diff`

---

<a name="run-verification-commands"></a>

## Run verification commands

Run common project checks through Workshop:

```bash
workshop run snap-pi-hole -- doctor
workshop run snap-pi-hole -- lint
workshop run snap-pi-hole -- test
workshop run snap-pi-hole -- build
```

Run JavaScript dashboard checks through named actions:

```bash
workshop run snap-pi-hole -- deps-js
workshop run snap-pi-hole -- lint-js
workshop run snap-pi-hole -- test-jsdom
workshop run snap-pi-hole -- test-playwright-snap
```

Inspect available actions:

```bash
workshop run snap-pi-hole -- context
```
