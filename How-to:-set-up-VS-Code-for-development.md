Set up VS Code for contributing to the Pi-hole snap. Use this guide when VS Code will open the repository and run the committed Workshop tasks.

<details>
<summary>&ensp;TABLE OF CONTENTS<br><sup>&emsp;&ensp;&thinsp;&thinsp;CLICK TO EXPAND</sup><br></summary>

- **[Install VS Code](#install-VS-Code)**<br><sub>Install the editor and remote extension</sub><br>
- **[Prepare a Linux environment](#prepare-a-Linux-environment)**<br><sub>Install LXD and Workshop</sub><br>
- **[Fork and clone the repository](#fork-and-clone-the-repository)**<br><sub>Use a Linux filesystem path</sub><br>
- **[Open the workspace](#open-the-workspace)**<br><sub>Open the repository in VS Code</sub><br>
- **[Launch Workshop](#launch-Workshop)**<br><sub>Start and verify the project environment</sub><br>
- **[Open a Workshop shell](#open-a-Workshop-shell)**<br><sub>Start terminal-backed agents from Workshop</sub><br>
- **[Continue with AI agent setup](#continue-with-AI-agent-setup)**<br><sub>Choose agent modes and roles</sub><br>

</details>

---

<a name="install-VS-Code"></a>

## Install VS Code

Install VS Code on the host desktop.

On Linux:

```bash
sudo snap install code --classic
```

On Windows, install the official VS Code package and the WSL extension. On macOS, install the official VS Code package and the Remote - SSH extension when using a Linux VM.

For editor installation options, see the [VS Code setup documentation](https://code.visualstudio.com/docs/setup/setup-overview). For the WSL extension, Remote - SSH extension, and other remote development extensions, see the [VS Code Remote Development documentation](https://code.visualstudio.com/docs/remote/remote-overview).

---

<a name="prepare-a-Linux-environment"></a>

## Prepare a Linux environment

Run project commands from a Linux environment.

| Host OS | Linux environment |
| --- | --- |
| Linux | The local Linux host |
| Windows | Ubuntu on WSL2 with systemd enabled |
| macOS | A Linux VM, usually created with Multipass |

In the Linux development environment, install and initialize LXD, then install Workshop. On Windows, use the Ubuntu WSL2 terminal:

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

On macOS, use the local macOS terminal to create a Linux VM. The commands after `multipass shell workshop-vm` run inside the Linux VM, outside Workshop:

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

In the Linux development environment, clone the fork:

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

On Linux, run:

```bash
code .
```

On Windows with WSL2, open VS Code from the Ubuntu WSL terminal:

```bash
cd ~/Projects/snap-pi-hole
code .
```

For WSL editor behavior, see the [VS Code WSL documentation](https://code.visualstudio.com/docs/remote/wsl).

On macOS, connect to the Multipass VM over SSH. Add a host entry to `~/.ssh/config`:

```text
Host workshop-vm
    HostName <vm-ip>
    User ubuntu
    IdentityFile ~/.ssh/id_ed25519
```

Open the remote project through VS Code Remote - SSH:

1. Open the [VS Code Command Palette](https://code.visualstudio.com/docs/getstarted/userinterface#_command-palette) with `Ctrl+Shift+P` on Linux or Windows, or `Cmd+Shift+P` on macOS.
2. Run [`Remote-SSH: Connect to Host...`](https://code.visualstudio.com/docs/remote/ssh#_connect-to-a-remote-host).
3. Select `workshop-vm`.
4. Open `/home/ubuntu/Projects/snap-pi-hole` from the remote VS Code window.

For SSH remote controls, see the [VS Code Remote SSH documentation](https://code.visualstudio.com/docs/remote/ssh).

---

<a name="launch-Workshop"></a>

## Launch Workshop

Launch Workshop immediately after opening the repository in VS Code. This is the first required project step after the workspace opens.

In the VS Code terminal, open the repository root and run:

```bash
workshop launch snap-pi-hole
workshop run snap-pi-hole -- doctor
workshop run snap-pi-hole -- context
```

The workspace also defines matching VS Code tasks. To run a task:

1. Open the [VS Code Command Palette](https://code.visualstudio.com/docs/getstarted/userinterface#_command-palette) with `Ctrl+Shift+P` on Linux or Windows, or `Cmd+Shift+P` on macOS.
2. Type [`Tasks: Run Task`](https://code.visualstudio.com/docs/debugtest/tasks) and run that command.
3. Select the Workshop task from the task picker.

For VS Code command and task behavior, see the [VS Code Command Palette documentation](https://code.visualstudio.com/docs/getstarted/userinterface#_command-palette) and [VS Code tasks documentation](https://code.visualstudio.com/docs/debugtest/tasks).

Run these tasks after opening a fresh clone:

1. `Workshop: Launch`
2. `Workshop: Doctor`
3. `Workshop: Context`

In the Linux development environment, refresh Workshop after pulling changes that update `workshop.yaml` or `.workshop/tools/`:

```bash
workshop refresh snap-pi-hole
```

Or run the `Workshop: Refresh` task.

> [!IMPORTANT]
> Treat a failed Workshop preflight as an environment readiness issue. Do not
> run project commands such as `npm`, `snapcraft`, `bats`, or `shellcheck`
> directly on the host as a workaround.

---

<a name="open-a-Workshop-shell"></a>

## Open a Workshop shell

Use `Workshop: Shell` when a terminal-backed AI agent will run commands inside Workshop.

From VS Code:

1. Open the [VS Code Command Palette](https://code.visualstudio.com/docs/getstarted/userinterface#_command-palette) with `Ctrl+Shift+P` on Linux or Windows, or `Cmd+Shift+P` on macOS.
2. Type [`Tasks: Run Task`](https://code.visualstudio.com/docs/debugtest/tasks) and run that command.
3. Select `Workshop: Shell` from the task picker.
4. Start the agent CLI or terminal UI in the Workshop shell.

If `Workshop: Shell` does not appear, confirm that VS Code opened the `snap-pi-hole` repository root, not its parent directory. The task definition lives in `.vscode/tasks.json`.

From the repository root, you can also open a Workshop shell in the Linux development environment:

```bash
tools/workshop-shell
```

---

<a name="continue-with-AI-agent-setup"></a>

## Continue with AI agent setup

After `Workshop: Doctor` and `Workshop: Context` pass, continue with [Configure AI agent workflows](./How-to:-configure-AI-agent-workflows).
