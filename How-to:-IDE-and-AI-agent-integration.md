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
workshop run snap-pi-hole -- context
workshop run snap-pi-hole -- doctor
```

After that, any AI agent you use with this repository automatically loads
the rules from `AGENTS.md`. For Zed this is configured in
`.zed/settings.json`. The agent runs all project tools through Workshop
inside an isolated LXD container.

> [!IMPORTANT]
> If you open the checkout in VS Code before launching Workshop, the committed
> `Workshop: Open Check` task warns you that the project environment is not
> ready. In Zed, run `task: spawn` and choose `Workshop: Doctor` before asking
> an agent to build, test, or lint.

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

> [!IMPORTANT]
> Run `workshop run snap-pi-hole -- doctor` before asking an agent to build,
> test, or lint. It validates the Workshop toolchain, snap Chromium, npm
> tooling, and the common agent utilities.

After pulling changes that update `workshop.yaml` or `.workshop/tools/`, refresh
the existing Workshop environment:

```bash
workshop refresh snap-pi-hole
```

Action-only changes in `workshop.yaml` are picked up without a rebuild, but SDK
hook and toolchain changes need a refresh.

> [!TIP]
> Refresh can take several minutes and may be quiet while Workshop installs apt
> packages, snap Chromium, and Snapcraft. If an agent reports a missing command,
> run `workshop refresh snap-pi-hole`, then rerun `doctor`.

### Editor preflight tasks

The repository includes committed editor tasks so users get a clear failure
when the Workshop has not been launched or refreshed.

VS Code uses `.vscode/tasks.json`:

- `Workshop: Open Check` runs automatically when the folder opens.
- `Workshop: Launch` runs `workshop launch snap-pi-hole`.
- `Workshop: Doctor` runs `workshop run snap-pi-hole -- doctor`.
- `Workshop: Refresh` runs `workshop refresh snap-pi-hole`.
- `Workshop: Context` runs `workshop run snap-pi-hole -- context`.

Zed uses `.zed/tasks.json`:

- `Workshop: Doctor`
- `Workshop: Launch`
- `Workshop: Refresh`
- `Workshop: Context`

Run Zed tasks from the command palette with `task: spawn`.

> [!IMPORTANT]
> Treat a failed preflight as a Workshop readiness issue. Do not continue by
> running host-side `npm`, `snapcraft`, `bats`, `shellcheck`, or other project
> tools directly.

> [!NOTE]
> VS Code may ask whether to allow automatic tasks for this workspace the first
> time it opens the folder. Allow the workspace task if you want the open-time
> Workshop warning. Zed currently exposes these as manual project tasks rather
> than an automatic folder-open check.

### If you forget to launch Workshop

Opening the `snap-pi-hole` directory in VS Code or Zed does not automatically
create the Workshop container. The source files still open normally because the
editor is looking at the host checkout, but project commands are not ready until
Workshop is launched and `doctor` passes.

In VS Code, the committed `Workshop: Open Check` task runs when the folder
opens. If Workshop is missing, not launched, or stale, VS Code opens a terminal
with the failure and the recovery command to run next.

In Zed, there is no automatic folder-open warning. Open the command palette,
run `task: spawn`, and choose `Workshop: Doctor`. If it fails, run
`Workshop: Launch` or `Workshop: Refresh`, then run `Workshop: Doctor` again.

> [!WARNING]
> A failed or skipped preflight means the editor can still edit files, but the
> AI agent must not run project tools on the host. Launch or refresh Workshop
> first, then rerun `workshop run snap-pi-hole -- doctor`.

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
  workshop run --env "CLAUDE_MODEL=$model" "$project" -- "$@"
}

case "${1:-help}" in
  context)
    run context
    ;;
  doctor|lint|deps-js|lint-js|format-check|test|test-jsdom|test-playwright-snap|build|install|smoke|logs|debug|coverage|clean|shellcheck|yamllint|uninstall)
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
  doctor               Check the Workshop toolchain.
  lint|test|build      Pass through to Workshop.
  deps-js              Install dashboard test dependencies.
  lint-js|format-check Pass through to Workshop.
  test-jsdom           Run dashboard logic tests.
  test-playwright-snap Run dashboard Playwright tests with snap Chromium.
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

`AGENTS.md` is committed at the repository root and is the single source of
truth for AI agent instructions. It tells agents which Workshop commands to use,
which generated paths to avoid, and how to keep formatting separate from behavior
changes.

No action is needed because the file is already tracked in the repository.
Point your AI tool at `AGENTS.md` (see the next section for Zed instructions).
Do not create or point tooling at the old `.agent-rules.md` filename.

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
  claude --append-system-prompt AGENTS.md "$@"
}

aider-pihole() {
  aider \
    --read AGENTS.md \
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

- `doctor` checks every tool used by the actions, including `yq`, `npm`, and
  `npx`, plus common agent utilities: `rg`, `fd`, `tree`, `jq`, `git`, `gh`,
  `sed`, `awk`, `ruby`, `node`, `nodejs`, `python3`, `uv`, `curl`, `wget`,
  `gcc`, `g++`, and `make`.
- `fd` is provided by Ubuntu's `fd-find` package and normalized to the `fd`
  command inside Workshop.
- `context` reads the action list from `workshop.yaml` instead of duplicating it.
- `shellcheck` and `yamllint` fail loudly and only lint the intended project files.
- `deps-js`, `test-jsdom`, `test-playwright-snap`, `lint-js`, and
  `format-check` make dashboard checks available as named Workshop actions;
  `test-playwright-snap` uses snap Chromium installed by the Workshop SDK.
- JavaScript package management uses npm. Yarn is not installed by this
  Workshop.
- `gh` is installed but not pre-authenticated. Authenticate inside Workshop or
  pass tokens at runtime; do not commit tokens or editor secrets.
- `build` and `clean` run Snapcraft through `sudo` because destructive-mode
  Snapcraft may need host snap privileges.
- `install` discovers local `.snap` files with shell filename expansion instead
  of parsing `ls` output.
- `logs` uses `snap logs -n="${1:-100}"`, which is supported by the snapd version
  used by the Workshop environment.

Keep secrets out of committed files. Pass tokens and model choices at runtime:

```bash
workshop run --env CLAUDE_MODEL=sonnet snap-pi-hole -- context
```

---

<a name="6-configure-ai-coding-agents"></a>
## Configure AI coding agents

The single source of truth for AI agent instructions is
[`AGENTS.md`](https://github.com/rajannpatel/snap-pi-hole/blob/main/AGENTS.md),
committed in the repository. Every contributor should point their AI tool at
this file (see the Zed Assistant integration section below).

The important distinction is execution context:

* The editor and agent run in the host development environment: Linux host,
  Windows with WSL2, or a macOS Linux VM.
* Project tools run in the Workshop container through named actions such as
  `workshop run snap-pi-hole -- test-jsdom`. Optional local helpers in
  `.workshop-local/` should only wrap those actions.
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
     "custom_instructions": "AGENTS.md"
   }
   ```
2. The file is committed to the repository (`.zed/` is not in `.gitignore`), so
   every contributor who uses Zed automatically gets the guidance.
3. After saving the file, restart the Zed Assistant or reload the project for
   the change to take effect.

With this configuration, every prompt you send to the Zed Assistant includes
the agent rules from `AGENTS.md`. The assistant will use
`workshop run snap-pi-hole -- ...` to run Workshop actions instead of calling
project tools directly on the host.

Project tasks are also committed in `.zed/tasks.json`. Before using the
assistant, open the command palette, run `task: spawn`, and choose
`Workshop: Doctor`. If it fails, run `Workshop: Launch` or `Workshop: Refresh`,
then rerun `Workshop: Doctor`.

### VS Code (GitHub Copilot / Cline) integration

VS Code uses per-project settings in `.vscode/settings.json`:

1. Create (or edit) `.vscode/settings.json` in the repository root:
   ```json
   {
     "github.copilot.chat.customInstructions": "AGENTS.md",
     "cline.customInstructions": "AGENTS.md",
     "claude.customInstructions": "AGENTS.md",
     "continue.customInstructions": "AGENTS.md"
   }
   ```

With this configuration, GitHub Copilot Chat, Cline, Claude, and Continue
all load the same agent
rules from `AGENTS.md` as Zed. API keys for the AI model are configured
separately in your VS Code or provider settings, not in this project file.

> [!NOTE]
> Edit `snap-pi-hole/.vscode/settings.json` (inside the repository folder),
> not your global VS Code settings. The project file only holds instructions
> paths. API keys and model choices stay in your global settings.

VS Code also uses `.vscode/tasks.json` for Workshop preflight tasks. The
`Workshop: Open Check` task runs on folder open and warns when `workshop` is not
available, the project was not launched, or the existing Workshop needs
refreshing. Use **Terminal > Run Task** to run `Workshop: Launch`, `Workshop:
Doctor`, `Workshop: Refresh`, or `Workshop: Context` manually.

> [!TIP]
> If VS Code opens a terminal with the preflight failure, fix that first and
> rerun `Workshop: Doctor` before starting an agent session. A passing preflight
> means the agent can safely delegate project commands to Workshop.

---

<a name="7-run-the-verification-loop"></a>
## Run the verification loop

For normal edits, use a focused loop first:

```bash
workshop run snap-pi-hole -- context
workshop run snap-pi-hole -- test tests/unit/<relevant-file>.bats
workshop run snap-pi-hole -- deps-js
workshop run snap-pi-hole -- test-jsdom
workshop run snap-pi-hole -- lint
```

> [!NOTE]
> Run `workshop run snap-pi-hole -- deps-js` after pulling changes to
> `tests/package-lock.json`. The project uses npm and does not install Yarn.

Before submitting broader changes, run:

```bash
workshop run snap-pi-hole -- test
workshop run snap-pi-hole -- deps-js
workshop run snap-pi-hole -- test-jsdom
workshop run snap-pi-hole -- test-playwright-snap
workshop run snap-pi-hole -- lint
workshop run snap-pi-hole -- lint-js
workshop run snap-pi-hole -- format-check
```

> [!WARNING]
> If `test-playwright-snap` fails because `/snap/bin/chromium` is missing,
> rerun `doctor`. A missing Chromium check means the current Workshop was built
> before the Chromium SDK change and needs `workshop refresh snap-pi-hole`.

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
