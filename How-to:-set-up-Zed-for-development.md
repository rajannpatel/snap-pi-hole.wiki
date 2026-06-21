Set up Zed for contributing to the Pi-hole snap. Use this guide when Zed will open the repository and run the committed Workshop tasks.

<details>
<summary>&ensp;TABLE OF CONTENTS<br><sup>&emsp;&ensp;&thinsp;&thinsp;CLICK TO EXPAND</sup><br></summary>

- **[Install Zed](#install-Zed)**<br><sub>Install the editor</sub><br>
- **[Prepare a Linux environment](#prepare-a-Linux-environment)**<br><sub>Install LXD and Workshop</sub><br>
- **[Fork and clone the repository](#fork-and-clone-the-repository)**<br><sub>Use a Linux filesystem path</sub><br>
- **[Open the workspace](#open-the-workspace)**<br><sub>Open the repository in Zed</sub><br>
- **[Launch Workshop](#launch-Workshop)**<br><sub>Start and verify the project environment</sub><br>
- **[Open a Workshop shell](#open-a-Workshop-shell)**<br><sub>Start terminal-backed agents from Workshop</sub><br>
- **[Continue with AI agent setup](#continue-with-AI-agent-setup)**<br><sub>Choose agent modes and roles</sub><br>

</details>

---

<a name="install-Zed"></a>

## Install Zed

Install Zed on the host desktop.

On Linux or macOS:

```bash
curl https://zed.dev/install.sh | sh
```

On Windows, install the Windows package and use Zed remote development support for WSL.

For editor installation options, see the [Zed installation documentation](https://zed.dev/docs/installation). For Windows and WSL support, see the [Zed on Windows documentation](https://zed.dev/docs/windows).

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
zed .
```

On Windows with WSL2, open the checkout from the Ubuntu WSL terminal. Zed supports opening WSL paths when it is launched from inside WSL:

```bash
cd ~/Projects/snap-pi-hole
zed .
```

For WSL behavior in the Zed CLI, see the [Zed CLI reference](https://zed.dev/docs/reference/cli#wsl-integration-windows).

On macOS, connect to the Multipass VM over SSH. Add a host entry to `~/.ssh/config`:

```text
Host workshop-vm
    HostName <vm-ip>
    User ubuntu
    IdentityFile ~/.ssh/id_ed25519
```

Open the remote project in Zed:

1. Open the [Zed Remote Projects dialog](https://zed.dev/docs/remote-development) with `Ctrl+Cmd+Shift+O` on macOS or `Alt+Ctrl+Shift+O` on Linux and Windows.
2. Select [**Connect New Server**](https://zed.dev/docs/remote-development).
3. Enter the SSH command for `workshop-vm`, such as `ssh workshop-vm`.
4. Open `/home/ubuntu/Projects/snap-pi-hole`.

For remote project controls, see the [Zed remote development documentation](https://zed.dev/docs/remote-development).

---

<a name="launch-Workshop"></a>

## Launch Workshop

Launch Workshop immediately after opening the repository in Zed. This is the first required project step after the workspace opens.

In the Zed terminal, open the repository root and run:

```bash
workshop launch snap-pi-hole
workshop run snap-pi-hole -- doctor
workshop run snap-pi-hole -- context
```

The workspace also defines matching Zed tasks. To run a task:

1. Open the [Zed Command Palette](https://zed.dev/docs/command-palette) with `Ctrl+Shift+P` on Linux or Windows, or `Cmd+Shift+P` on macOS.
2. Type [`task: spawn`](https://zed.dev/docs/tasks) and run that command.
3. Select the Workshop task from the task picker.

For Zed command and task behavior, see the [Zed Command Palette documentation](https://zed.dev/docs/command-palette) and [Zed tasks documentation](https://zed.dev/docs/tasks).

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

From Zed:

1. Open the [Zed Command Palette](https://zed.dev/docs/command-palette) with `Ctrl+Shift+P` on Linux or Windows, or `Cmd+Shift+P` on macOS.
2. Type [`task: spawn`](https://zed.dev/docs/tasks) and run that command.
3. Select `Workshop: Shell` from the task picker.
4. Start the agent CLI or terminal UI in the Workshop shell.

If `Workshop: Shell` does not appear, confirm that Zed opened the `snap-pi-hole` repository root, not its parent directory. The task definition lives in `.zed/tasks.json`.

From the repository root, you can also open a Workshop shell in the Linux development environment:

```bash
tools/workshop-shell
```

---

<a name="continue-with-AI-agent-setup"></a>

## Continue with AI agent setup

After `Workshop: Doctor` and `Workshop: Context` pass, continue with [Configure AI agent workflows](./How-to:-configure-AI-agent-workflows).
