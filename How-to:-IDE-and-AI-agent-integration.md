Set up an editor and AI coding agent workflow for contributing to the Pi-hole snap. Use Canonical Workshop as the supported execution environment, and run project tools through Workshop actions instead of running them directly on the host. For command and task lookup details, see [[Workshop actions and agent workflows|Reference:-Workshop-actions-and-agent-workflows]].

<details>
<summary>&ensp;TABLE OF CONTENTS<br><sup>&emsp;&ensp;&thinsp;&thinsp;CLICK TO EXPAND</sup><br></summary>

- **[Install an editor](#install-an-editor)**<br><sub>Choose VS Code or Zed</sub><br>
- **[Prepare a Linux environment](#prepare-a-linux-environment)**<br><sub>Use Linux, WSL2, or a macOS VM</sub><br>
- **[Fork and clone the repository](#fork-and-clone-the-repository)**<br><sub>Put the checkout in the Linux filesystem</sub><br>
- **[Open the workspace](#open-the-workspace)**<br><sub>Connect the editor to the Linux checkout</sub><br>
- **[Launch Workshop](#launch-workshop)**<br><sub>Start and verify the project environment</sub><br>
- **[Choose an agent UI mode](#choose-an-agent-UI-mode)**<br><sub>Apply the mandatory Workshop execution policy</sub><br>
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

Launch Workshop immediately after opening a fresh clone in VS Code or Zed. This is the first required project step after the repository is open in the editor.

Run this sequence from the editor terminal or from the matching editor tasks:

1. Launch the Workshop environment.
2. Verify the toolchain.
3. Print repository context and available actions.

From the editor terminal in the repository root, run:

```bash
workshop launch snap-pi-hole
workshop run snap-pi-hole -- doctor
workshop run snap-pi-hole -- context
```

Refresh Workshop after pulling changes that update `workshop.yaml` or `.workshop/tools/`:

```bash
workshop refresh snap-pi-hole
```

Use the committed editor tasks when available. The editor task files include Workshop lifecycle, shell, test, lint, build, install, smoke, and wiki inspection tasks.

- VS Code: `Workshop: Open Check`, `Workshop: Launch`, `Workshop: Doctor`, `Workshop: Refresh`, `Workshop: Context`, and `Workshop: Shell`
- Zed: `Workshop: Doctor`, `Workshop: Launch`, `Workshop: Refresh`, `Workshop: Context`, and `Workshop: Shell`

After the checks pass, choose an agent UI mode before assigning work to an AI coding agent.

See [[Workshop actions and agent workflows|Reference:-Workshop-actions-and-agent-workflows]] for the full action and task reference.

> [!IMPORTANT]
> Treat a failed Workshop preflight as an environment readiness issue. Do not
> run project commands such as `npm`, `snapcraft`, `bats`, or `shellcheck`
> directly on the host as a workaround.

---

<a name="choose-an-agent-UI-mode"></a>

## Choose an agent UI mode

This repository supports two agent UI modes under one mandatory execution policy: every shell command an agent runs for this project must enter Workshop. Native Zed or VS Code agent panels are a UI mode, not a different execution policy.

Use Workshop terminal mode for command-running agents. Open a Workshop shell first, then start the agent CLI or terminal UI from that shell.

From a terminal in the repository root, run:

```bash
tools/workshop-shell
```

From VS Code:

1. Open the Command Palette with `Ctrl+Shift+P` on Linux or Windows, or `Cmd+Shift+P` on macOS.
2. Type `Tasks: Run Task` and run that command.
3. Select `Workshop: Shell` from the task picker.
4. Start the agent CLI or terminal UI from the shell that opens.

From Zed:

1. Open the command palette with `Ctrl+Shift+P` on Linux or Windows, or `Cmd+Shift+P` on macOS.
2. Type `task: spawn` and run that command.
3. Select `Workshop: Shell` from the task picker.
4. Start the agent CLI or terminal UI from the shell that opens.

If `Workshop: Shell` does not appear, confirm that the editor opened the `snap-pi-hole` repository root, not its parent directory. The committed task definitions live in `.vscode/tasks.json` and `.zed/tasks.json`. Use `tools/workshop-shell` from the repository root as the terminal fallback.

Native panel mode may be used for planning, editing, and review, but not arbitrary host shell execution. Configure native panel raw terminal tools in personal editor or agent preferences so they are disabled, denied, or confirmation-gated unless they run one of these entry points:

- `workshop launch snap-pi-hole`
- `workshop refresh snap-pi-hole`
- `workshop run snap-pi-hole -- ...`
- `tools/workshop-shell`

Use terminal enforcement to decide which roles a native panel can safely perform. Architect and Reviewer work can stay in planning and review. Implementer work usually runs commands, so it needs stronger protection against raw host shell execution.

Before assigning a role to a native panel:

1. Check whether the panel can run terminal commands.
2. If it can run terminal commands, configure those tools to allow only Workshop entry points, or require confirmation for every terminal command.
3. Assign Architect or Reviewer to panels that cannot enforce Workshop-only shell commands.
4. Assign Implementer to a panel only when its terminal tools are disabled, denied, or restricted to Workshop entry points.

| Role | Native panel assignment |
| --- | --- |
| Architect | Use panels for planning, reading code, and producing implementation packets. |
| Reviewer | Use panels for diff review, scope review, and follow-up packets. |
| Implementer | Use panels only when raw terminal tools are disabled, denied, or confirmation-gated so the panel can run only Workshop entry points. |
| Inline assistant | Use panels for small human-steered edits without autonomous terminal execution. |

If a panel cannot enforce Workshop-only shell commands, do not assign it the Implementer role. Use it for Architect or Reviewer work, then hand the packet to a terminal-backed implementer launched inside Workshop.

Do not commit personal model choices, tool-permission rules, API keys, local agent server definitions, terminal profile overrides, or editor-specific enforcement settings. These settings are local preferences because available models, panel behavior, and terminal permission controls differ between installations.

> [!IMPORTANT]
> Do not treat native Zed or VS Code agent panels as automatically confined by
> the repository. If a native panel proposes a raw host shell command, deny it,
> require confirmation, or switch to Workshop terminal mode.

---

<a name="configure-ai-coding-agents"></a>

## Configure AI coding agents

Use `.agents/` as the centralized instruction source for AI coding agents. `AGENTS.md` points agents to the mandatory Workshop confinement policy, model-selection policy, wiki workflow, delegation workflow, and scope-control rules.

For Zed, create `.zed/settings.json` in the repository root:

```json
{
  "custom_instructions": "AGENTS.md"
}
```

Keep API keys, provider settings, local agent server definitions, terminal profile overrides, and editor-specific enforcement settings in personal configuration, not in repository settings.

For other agents, point the tool at `.agents/README.md` and `AGENTS.md`. Instruct command-running agents to use Workshop terminal mode and run project tools through:

```bash
workshop run snap-pi-hole -- <action>
```

Use the `.agents/` files when splitting work across planner, implementer, and reviewer threads. Select models from an explicit list supplied by the developer, the IDE model picker, an agent CLI, an inline assistant, a model gateway, or a local runtime. Do not inspect secrets or private provider configuration to infer model access.

| File | Purpose |
| --- | --- |
| `.agents/security/workshop-confinement.md` | Mandatory Workshop confinement policy for AI agent shell commands. |
| `.agents/docs/wiki-workflow.md` | Wiki clone, pull, read-only, proposal, and direct-edit modes. |
| `.agents/models/selection.md` | Model-selection policy that does not inspect secrets or provider configuration. |
| `.agents/workflows/delegation.md` | Architect, implementer, and reviewer workflow. |
| `.agents/policies/scope-and-hygiene.md` | Scope control, generated files, local preferences, and user-change preservation. |
| `.agents/roles/architect.md` | Planning role that inspects the repository and produces one implementation packet. |
| `.agents/roles/implementer.md` | Worker role that applies the packet, runs the listed checks, and stops at blockers. |
| `.agents/roles/reviewer.md` | Review role that checks the diff, scope, and verification results. |

Use `.agents/templates/model-selection.md` before delegating work across multiple models. Use `.agents/templates/implementation-packet.md` for delegated changes. Use `.agents/templates/wiki-update-proposal.md` when a main repository change needs documentation updates but should not edit the wiki directly.

Do not ask an AI agent to discover model access from local configuration. The repository cannot automatically detect which models are available in Zed, VS Code, an agent CLI, a model gateway, an inline assistant, or a local runtime. Agents must not inspect secrets, API keys, provider configuration, account files, or private settings to discover model access.

Provide the available model list manually from what is visible in the IDE model picker, agent CLI, inline assistant, model gateway, or local runtime. After receiving the list, agents use `.agents/models/selection.md` and `.agents/templates/model-selection.md` to assign Architect, Implementer, Reviewer, and Inline assistant roles.

Use this role-selection intent:

| Role | Selection intent |
| --- | --- |
| Architect | Strongest planning and deep-reasoning model available. |
| Implementer | Reliable coding model that follows narrow packets and stops on blockers. |
| Reviewer | Strong reasoning and bug-finding model in a separate review pass. |
| Inline assistant | Editor-native assistant for small human-steered edits. |

Provide the model list in this format:

```md
Available models:

Zed:
- Claude Opus 4.1
- Claude Sonnet 4.5

VS Code:
- GitHub Copilot GPT-5
- Claude Sonnet 4.5

Agent CLI:
- codex gpt-5
- claude sonnet

Inline assistant:
- GitHub Copilot

Model gateway:
- OpenRouter: Claude Opus 4.1, Claude Sonnet 4.5, Gemini 2.5 Pro

Local/open-weights:
- none
```

Use this starter prompt for role assignment:

```text
Using `.agents/models/selection.md` and `.agents/templates/model-selection.md`,
assign Architect, Implementer, Reviewer, and Inline assistant roles from this
available model list. Do not inspect secrets or provider configuration.
```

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
