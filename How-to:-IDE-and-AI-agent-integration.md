This guide sets up an editor and AI coding agent workflow for contributing to
the Pi-hole snap. It covers the supported Canonical Workshop path: prepare a
Linux environment, clone the repository there, connect an editor to that
workspace, and run project tools through Workshop actions.

Workshop is the supported development environment for this project. It uses
[LXD](https://documentation.ubuntu.com/lxd/latest/) containers and is managed
with the [Canonical Workshop](https://github.com/canonical/workshop) CLI. On
macOS and Windows, run Workshop inside a Linux environment and connect the
editor to that environment.



## Quick start

After completing the platform-specific setup in the sections below, the usual
workflow is:

```bash
# 1. Clone the repository
git clone https://github.com/YOUR_USERNAME/snap-pi-hole.git
cd snap-pi-hole

# 2. Open in your editor
code .
# or
zed .

# 3. In the editor terminal, launch the Workshop environment (one-time)
workshop launch snap-pi-hole

# 4. Verify everything works
.workshop-local/run.sh context
.workshop-local/run.sh doctor
```

After that, any AI agent you use with this repository automatically loads
the rules from `.agent-rules.md`. For Zed this is configured in
`.zed/settings.json`. The agent runs all project tools through Workshop
inside an isolated LXD container.

### Before you start: configure an AI model

Zed's Assistant requires an API key for the AI model it uses. This is set in
your global Zed settings (`~/.config/zed/settings.json`), not in the project
`.zed/settings.json`. For example with OpenRouter:

```json
{
  "assistant": {
    "version": "2",
    "default_model": {
      "provider": "open_ai",
      "model": "deepseek/deepseek-chat-v4-0714"
    },
    "providers": {
      "open_ai": {
        "api_key": "sk-or-v1-your-key-here",
        "base_url": "https://openrouter.ai/api/v1"
      }
    }
  }
}
```

Zed also supports Anthropic, OpenAI, and Google natively. See the
[Zed Assistant configuration docs](https://zed.dev/docs/assistant/configuration)
for details.

<details>
<summary>&ensp;TABLE OF CONTENTS<br><sup>&emsp;&ensp;&thinsp;&thinsp;CLICK TO EXPAND</sup><br></summary>

- **[Install your IDE](#1-install-your-ide)**<br><sub>Choose VS Code or Zed</sub><br>
- **[Prepare the Linux environment](#2-prepare-the-linux-environment)**<br><sub>Linux, WSL2, or macOS VM setup</sub><br>
- **[Fork and clone the repository](#3-fork-and-clone-the-repository)**<br><sub>Put the checkout in the Linux filesystem</sub><br>
- **[Open the remote workspace](#4-open-the-remote-workspace)**<br><sub>Connect VS Code or Zed to Linux</sub><br>
- **[Launch the Workshop environment](#5-launch-the-workshop-environment)**<br><sub>Start the project workshop</sub><br>
- **[Configure AI coding agents](#6-configure-ai-coding-agents)**<br><sub>Agent rules for Workshop execution</sub><br>
- **[Run the verification loop](#7-run-the-verification-loop)**<br><sub>Test and inspect changes</sub><br>

</details>

---

<a name="1-install-your-ide"></a>
## Install your IDE

Choose one editor for the host desktop experience.

### VS Code

VS Code has mature remote support for WSL and SSH.

* Linux: install via snap:

  ```bash
  sudo snap install code --classic
  ```
* macOS / Windows: download the official installer from the
  [VS Code website](https://code.visualstudio.com/).
* For remote workflows, install the relevant VS Code extension:
  [WSL](https://code.visualstudio.com/docs/remote/wsl) on Windows, or
  [Remote - SSH](https://code.visualstudio.com/docs/remote/ssh) for Linux VMs.

### Zed

Zed supports SSH and WSL remote development on supported platforms. See the
[Zed remote development documentation](https://zed.dev/docs/remote-development)
and [Zed on Windows documentation](https://zed.dev/docs/windows) for current
platform-specific behavior.

* Linux / macOS:

  ```bash
  curl https://zed.dev/install.sh | sh
  ```
* Windows: download the installer from the [Zed website](https://zed.dev/).

### Windows command shell

Before running commands from this documentation on Windows, install
[Git for Windows](https://git-scm.com/download/win) and open **Git Bash**.
Most command blocks in this wiki use Bash syntax. Use Git Bash for Windows
host commands, use the Ubuntu WSL terminal for commands that run inside WSL2,
and use PowerShell only when a command block is explicitly labelled
`powershell`.

---

<a name="2-prepare-the-linux-environment"></a>
## Prepare the Linux environment

All project commands run from a Linux environment that has LXD and Workshop
installed. That environment is one of:

| Host OS | Linux environment |
| --- | --- |
| Linux | Your normal Linux host. |
| Windows | Ubuntu on WSL2 with systemd enabled. |
| macOS | A Linux VM, usually created with Multipass. |

### Linux host

Install and initialize LXD, then install Workshop:

```bash
sudo snap install --channel=6/stable lxd
sudo snap start --enable lxd.daemon
sudo usermod -aG lxd "$USER"
```

Log out and back in, or open a new shell with the `lxd` group active:

```bash
newgrp lxd
```

For a new LXD installation, initialize it:

```bash
lxd init --auto
```

Then install Workshop:

```bash
sudo snap install --classic workshop
```

For more detail, see the official
[LXD installation](https://documentation.ubuntu.com/lxd/latest/installing/) and
[LXD initialization](https://documentation.ubuntu.com/lxd/latest/howto/initialize/)
documentation.

### Windows with WSL2

Start from Git Bash for Windows host commands, then open the Ubuntu WSL terminal
for the Linux setup commands.

Install Ubuntu on WSL2 using Microsoft's
[WSL installation guide](https://learn.microsoft.com/windows/wsl/install).
Workshop needs snapd and LXD services, so systemd must be enabled inside the WSL
distribution. See Microsoft's
[systemd in WSL documentation](https://learn.microsoft.com/windows/wsl/systemd)
and Canonical's [Ubuntu WSL systemd announcement](https://ubuntu.com/blog/ubuntu-wsl-enable-systemd)
for context.

From the Ubuntu WSL terminal, confirm WSL2:

```bash
wsl.exe --list --verbose
```

If systemd is not enabled, add this to `/etc/wsl.conf` inside Ubuntu:

```ini
[boot]
systemd=true
```

Then restart WSL from PowerShell:

```powershell
wsl --shutdown
```

Open Ubuntu again and run the Linux host setup commands from the previous
section inside WSL.

### macOS with a Linux VM

Workshop does not run natively on macOS. Install Multipass using Canonical's
[Multipass installation guide](https://canonical.com/multipass/install), then
create a Linux VM for the development workspace:

```bash
multipass launch 26.04 --name workshop-vm --cpus 4 --memory 8G --disk 40G
```

Enter the VM and install LXD plus Workshop:

```bash
multipass shell workshop-vm
sudo snap install --channel=6/stable lxd
sudo snap start --enable lxd.daemon
sudo usermod -aG lxd "$USER"
newgrp lxd
lxd init --auto
sudo snap install --classic workshop
exit
```

Multipass provides the Linux VM here. It is separate from the host-run
Multipass Ubuntu Core verification flow in the packaging tutorial.

---

<a name="3-fork-and-clone-the-repository"></a>
## Fork and clone the repository

1. Visit the [snap-pi-hole repository](https://github.com/rajannpatel/snap-pi-hole)
   and click **Fork**.
2. Clone your fork in the Linux environment, not inside the Workshop container.

Use these clone locations:

| Host OS | Clone location |
| --- | --- |
| Linux | A normal Linux path such as `~/Projects/snap-pi-hole`. |
| Windows | The WSL filesystem, such as `/home/<user>/Projects/snap-pi-hole`. Avoid `/mnt/c/...` because Windows filesystems are slower and can cause permission issues. |
| macOS | Inside the `workshop-vm` Linux VM, such as `/home/ubuntu/Projects/snap-pi-hole`. |

Clone your fork:

```bash
mkdir -p ~/Projects
cd ~/Projects
git clone https://github.com/YOUR_USERNAME/snap-pi-hole.git
cd snap-pi-hole
```

---

<a name="4-open-the-remote-workspace"></a>
## Open the remote workspace

Open the repository folder from the Linux environment where you cloned it.

### Linux

Open the folder directly:

```bash
code .
# or
zed .
```

### Windows with WSL2

For VS Code, open the repository from the WSL terminal:

```bash
cd ~/Projects/snap-pi-hole
code .
```

VS Code opens on Windows while its server, terminal, extensions, and AI tools run
inside WSL.

For Zed, use its WSL remote workflow from
[Zed on Windows](https://zed.dev/docs/windows). Avoid running the verification
loop from PowerShell or `cmd.exe`; run Windows host commands from Git Bash and
Workshop commands from the WSL terminal attached to the project.

### macOS with a Linux VM

Use SSH-based remote development. First make sure you have an SSH key:

```bash
test -f ~/.ssh/id_ed25519.pub || ssh-keygen -t ed25519 -C "you@example.com"
```

Copy the key into the VM:

```bash
multipass exec workshop-vm -- sh -c "mkdir -p ~/.ssh && echo '$(cat ~/.ssh/id_ed25519.pub)' >> ~/.ssh/authorized_keys && chmod 700 ~/.ssh && chmod 600 ~/.ssh/authorized_keys"
```

Get the VM IP address:

```bash
multipass info workshop-vm
```

Add a host entry to `~/.ssh/config` on macOS:

```text
Host workshop-vm
    HostName <VM_IP>
    User ubuntu
    IdentityFile ~/.ssh/id_ed25519
```

Connect with VS Code Remote - SSH or Zed SSH remote development, then open:

```text
/home/ubuntu/Projects/snap-pi-hole
```

### Zed terminal

Zed has a built-in terminal that opens at the repository root. To access it:

1. Press **Ctrl+`** (or **Cmd+`** on macOS) to toggle the terminal panel.
2. Alternatively, open the command palette with **Ctrl+Shift+P** (or
   **Cmd+Shift+P** on macOS), type `terminal`, and select
   **workspace: toggle terminal**.
3. The terminal defaults to the project root directory, so any Workshop
   commands you run from there target the correct repository.

On Linux, the terminal runs in your host shell. On WSL2, Zed's terminal is
automatically routed into the WSL environment. On macOS with an SSH remote,
the terminal connects through the SSH session to the Linux VM.

---

<a name="5-launch-the-workshop-environment"></a>
## Launch the Workshop environment

From the editor terminal in the repository root, launch Workshop:

```bash
workshop launch snap-pi-hole
```

Then check the environment:

```bash
workshop run snap-pi-hole -- doctor
workshop run snap-pi-hole -- context
```

The launch installs the project toolchain in the Workshop container and
registers the project actions. Your checkout remains in the Linux environment
and is bind-mounted into the container at `/project`.

### Local Workshop customizations

The committed `workshop.yaml` is the project contract. It contains the SDKs,
connections, and actions required for every contributor to build, test, install,
and smoke-test this snap.

Use `.workshop-local/` for personal helpers that should not be committed:

- shell wrappers for `workshop run snap-pi-hole -- ...`
- agent prompt fragments
- aliases for editor and terminal workflows
- host-specific notes, paths, or temporary experiments

The directory is ignored by this repository's `.gitignore`, so it is safe for
local-only files. Create it after the first Workshop launch:

```bash
mkdir -p .workshop-local
```

Do not put alternate Workshop definition files in `.workshop-local/`. Workshop
does not merge local overlays with the committed `workshop.yaml`. If the shared
environment needs a new SDK, mount, connection, or action, update
`workshop.yaml` and validate the change with the project tests.

### Example: local Workshop runner

Create a small runner when repeated commands need local defaults:

```bash
#!/usr/bin/env bash
set -euo pipefail

cd "$(git rev-parse --show-toplevel 2>/dev/null || pwd)"

project="snap-pi-hole"
model="${CLAUDE_MODEL:-sonnet}"

run() {
  workshop run "$project" --env "CLAUDE_MODEL=$model" -- "$@"
}

case "${1:-help}" in
  context)
    run context
    ;;
  lint|test|build|install|smoke|logs|debug|coverage|clean|shellcheck|yamllint)
    run "$@"
    ;;
  quick)
    run context
    run test tests/unit/hooks.bats
    run lint
    ;;
  package)
    run build
    run install
    run smoke
    ;;
  help|*)
    cat <<'USAGE'
Usage: .workshop-local/run.sh <action>

Actions:
  context              Show repository state and available actions.
  lint|test|build      Pass through to Workshop.
  install|smoke|logs   Pass through to Workshop.
  quick                Run context, focused hooks test, and lint.
  package              Build, install, and smoke-test the local snap.
  help                 Show this help.

Environment:
  CLAUDE_MODEL=haiku .workshop-local/run.sh context
USAGE
    ;;
esac
```

Save it as `.workshop-local/run.sh`, make it executable, and run it from the
repository root:

```bash
chmod +x .workshop-local/run.sh
.workshop-local/run.sh quick
.workshop-local/run.sh package
CLAUDE_MODEL=haiku .workshop-local/run.sh context
```

### Example: agent rules reference

`.agent-rules.md` is committed at the repository root and is the
single source of truth for AI agent instructions. Its content is shown
below for reference:

````markdown
# Agent Execution Rules for snap-pi-hole

## Principle
The editor and AI agent run in the host development environment, which may
be Linux, Windows with WSL2, or macOS with a Linux VM. Project tools run in
the Workshop LXD container. Never install or run project tools directly on
the host.

On Windows with WSL2, shell scripts such as `.workshop-local/run.sh` can be
run from the WSL terminal inside the editor, or from Windows using `bash`
provided by Git for Windows. On macOS, connect the editor to the Linux VM
via SSH and run scripts inside that session. On Linux, run scripts directly
in the host terminal.
1. **Read context before planning**
   `.workshop-local/run.sh context`

2. **Run all project checks through Workshop**
   - Environment check:   `.workshop-local/run.sh doctor`
   - Focused BATS test:  `.workshop-local/run.sh test tests/unit/<file>.bats`
   - Full BATS suite:    `.workshop-local/run.sh test`
   - Lint suite:         `.workshop-local/run.sh lint`
   - Build snap:         `.workshop-local/run.sh build`
   - Install local snap: `.workshop-local/run.sh install`
   - Smoke test:         `.workshop-local/run.sh smoke`
   - Ship-shape check:   `.workshop-local/run.sh quick`

3. **Do NOT run**

   `snapcraft`, `bats`, `shellcheck`, `yamllint`, `pre-commit`, `kcov`, or
   `node` on the host. Always use the Workshop wrapper.

4. **Git operations**

   Run on the host with normal git commands. Do not use git inside the
   Workshop container.

5. **Generated artifacts**

   `.snap` files, coverage reports, local-* previews stay out of commits
   unless the task explicitly asks for them.

6. **Respect existing uncommitted changes**

   Do not revert or overwrite work you did not make.

7. **Workshop must be launched before running actions**
   `workshop launch snap-pi-hole`

## Standard verification loop

For normal edits:
```
.workshop-local/run.sh quick
```

For packaging/runtime changes:
```
.workshop-local/run.sh package
```

For pre-submit:
```
.workshop-local/run.sh test
.workshop-local/run.sh lint
```

## Secrets
- Do not read, print, or commit API keys or tokens.
- Pass model choices at runtime:
  `CLAUDE_MODEL=haiku .workshop-local/run.sh context`

## Host tunnel endpoints (after install)
- Admin console: `http://localhost:8080/admin`
- DNS query: `dig @localhost -p 5300 example.com`
````

No action is needed  (the file is already tracked in the repository).
Point your AI tool at `.agent-rules.md` (see the next section for Zed
instructions).

### Example: local aliases for agent and editor workflows

Keep shell aliases in `.workshop-local/` for the same shortcuts in
VS Code, Zed, or a terminal attached to the repository:

```bash
# .workshop-local/agent-aliases.sh
# Source this from your shell:
#   source .workshop-local/agent-aliases.sh

w() {
  workshop run snap-pi-hole -- "$@"
}

wquick() {
  .workshop-local/run.sh quick
}

wpkg() {
  .workshop-local/run.sh package
}

wcontext() {
  .workshop-local/run.sh context | tee .workshop-local/last-context.txt
}

claude-pihole() {
  claude --append-system-prompt .agent-rules.md "$@"
}

aider-pihole() {
  aider \
    --read .agent-rules.md \
    --read CONTRIBUTING.md \
    "$@"
}
```

Adjust the `claude-pihole` and `aider-pihole` functions for the agent command
and flags installed on the local machine. Keep project checks routed through
Workshop.

### Example: temporary action wrapper for an experiment

For local debugging, create a short-lived wrapper that combines an existing
Workshop action with host-side inspection:

```bash
#!/usr/bin/env bash
set -euo pipefail

.workshop-local/run.sh install

printf '\n==> Host DNS check\n'
dig @localhost -p 5300 example.com +time=2 +tries=1

printf '\n==> Workshop service status\n'
.workshop-local/run.sh logs 200
```

For example, save this as `.workshop-local/debug-dns-tunnel.sh`, run it while
investigating DNS tunnel behavior, then remove it:

```bash
chmod +x .workshop-local/debug-dns-tunnel.sh
.workshop-local/debug-dns-tunnel.sh
rm .workshop-local/debug-dns-tunnel.sh
```

If the behavior should be available to every contributor, move the underlying
logic into a committed test, script, or Workshop action and update
`workshop.yaml`.

The committed Workshop actions are intentionally self-describing:

- `doctor` checks every tool used by the actions, including `yq`.
- `context` reads the action list from `workshop.yaml` instead of duplicating it.
- `shellcheck` and `yamllint` fail loudly and only lint the intended project files.
- `build` and `clean` run Snapcraft through `sudo` because destructive-mode
  Snapcraft may need host snap privileges.
- `install` discovers local `.snap` files with shell filename expansion instead
  of parsing `ls` output.
- `logs` uses `snap logs -n="${1:-100}"`, which is supported by the snapd version
  used by the Workshop environment.

Keep secrets out of committed files. Pass tokens and model choices at runtime:

```bash
workshop run snap-pi-hole --env CLAUDE_MODEL=sonnet -- context
```

---

<a name="6-configure-ai-coding-agents"></a>
## Configure AI coding agents

The single source of truth for AI agent instructions is
[`.agent-rules.md`](https://github.com/rajannpatel/snap-pi-hole/blob/main/.agent-rules.md),
committed in the repository. Every contributor should point their AI tool at
this file (see the Zed Assistant integration section below).

The important distinction is execution context:

* The editor and agent run in the host development environment: Linux host,
  Windows with WSL2, or a macOS Linux VM.
* Project tools run in the Workshop container through `.workshop-local/run.sh`,
  which wraps `workshop run snap-pi-hole -- ...`.
* Host Multipass Ubuntu Core verification runs outside the Workshop container.

### Zed Assistant integration

Zed's AI assistant can load a workshop-aware instruction file so the agent
knows to route commands through Workshop. To configure this:

1. Create a `.zed/settings.json` file in the repository root with:

   > [!NOTE]
   > Edit `snap-pi-hole/.zed/settings.json` (inside the repository folder),
   > not `~/.config/zed/settings.json` (your global settings). The project
   > file only holds the `custom_instructions` path. API keys and model
   > choices stay in your global settings.

   ```json
   {
     "custom_instructions": ".agent-rules.md"
   }
   ```
2. The file is committed to the repository (`.zed/` is not in `.gitignore`), so
   every contributor who uses Zed automatically gets the guidance.
3. After saving the file, restart the Zed Assistant or reload the project for
   the change to take effect.

With this configuration, every prompt you send to the Zed Assistant includes
the agent rules from `.agent-rules.md`. The assistant will
use `.workshop-local/run.sh` to run Workshop actions instead of calling
project tools directly on the host.

### VS Code (GitHub Copilot / Cline) integration

VS Code uses per-project settings in `.vscode/settings.json`:

1. Create (or edit) `.vscode/settings.json` in the repository root:
   ```json
   {
     "github.copilot.chat.customInstructions": ".agent-rules.md",
     "cline.customInstructions": ".agent-rules.md",
     "claude.customInstructions": ".agent-rules.md",
     "continue.customInstructions": ".agent-rules.md"
   }
   ```

With this configuration, GitHub Copilot Chat, Cline, Claude, and Continue
all load the same agent
rules from `.agent-rules.md` as Zed. API keys for the AI model are configured
separately in your VS Code or provider settings, not in this project file.

> [!NOTE]
> Edit `snap-pi-hole/.vscode/settings.json` (inside the repository folder),
> not your global VS Code settings. The project file only holds instructions
> paths. API keys and model choices stay in your global settings.

---

<a name="7-run-the-verification-loop"></a>
## Run the verification loop

For normal edits, use a focused loop first:

```bash
workshop run snap-pi-hole -- context
workshop run snap-pi-hole -- test tests/unit/<relevant-file>.bats
workshop run snap-pi-hole -- lint
```

Before submitting broader changes, run:

```bash
workshop run snap-pi-hole -- test
workshop run snap-pi-hole -- lint
```

For packaging, hook, service, or runtime changes, add:

```bash
workshop run snap-pi-hole -- build
workshop run snap-pi-hole -- install
workshop run snap-pi-hole -- smoke
```

### Access the web console and DNS tunnels

After `build` and `install`, the Workshop tunnels expose Pi-hole services to the
host:

* Admin console: `http://localhost:8080/admin`
* DNS query:
  ```bash
  dig @localhost -p 5300 example.com
  ```

<!-- vale Canonical.004-Canonical-product-names = NO -->
For Ubuntu Core or strict-confinement checks, follow the
[[Host Multipass Ubuntu Core verification|Tutorial:-packaging-a-snap-locally#host-multipass-ubuntu-core-verification]]
section of the packaging tutorial.
<!-- vale Canonical.004-Canonical-product-names = YES -->
