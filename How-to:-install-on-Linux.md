Install the Pi-hole snap directly on a Linux host when the host will provide DNS service to the local network. Use this method for dedicated devices, home servers, and other machines where Pi-hole can bind to ports `53` and `80`. For a comparison with LXD, Multipass, Ubuntu Core, and cloud-init deployments, see [Deployment environment comparison](./Reference:-deployment-environment-comparison).

Run commands in this guide in a terminal on the target Linux host.

<details>
<summary>&ensp;TABLE OF CONTENTS<br><sup>&emsp;&ensp;&thinsp;&thinsp;CLICK TO EXPAND</sup><br></summary>

- **[Prepare the host](#prepare-the-host)**<br><sub>Install snapd and check network ports</sub><br>
- **[Free port 53](#free-port-53)**<br><sub>Disable conflicting local DNS listeners</sub><br>
- **[Install the snap](#install-the-snap)**<br><sub>Deploy the package and command alias</sub><br>
- **[Connect optional interfaces](#connect-optional-interfaces)**<br><sub>Grant feature-specific permissions</sub><br>
- **[Start and configure Pi-hole](#start-and-configure-pi-hole)**<br><sub>Run the setup flow and set the password</sub><br>
- **[Automate installation](#automate-installation)**<br><sub>Use cloud-init for repeatable deployments</sub><br>
- **[Uninstall the snap](#uninstall-the-snap)**<br><sub>Remove Pi-hole and restore host DNS settings</sub><br>

</details>

---

<a name="prepare-the-host"></a>

## Prepare the host

Install and enable `snapd` before installing the Pi-hole snap.

Use the package command for the target distribution:

| Distribution | Command |
| --- | --- |
| Ubuntu, Linux Mint, Pop!_OS, KDE neon | `sudo apt update && sudo apt install -y snapd` |
| Debian, Raspberry Pi OS | `sudo apt update && sudo apt install -y snapd` |
| Fedora | `sudo dnf install -y snapd` |
| RHEL, Rocky Linux, AlmaLinux | `sudo dnf install -y epel-release && sudo dnf install -y snapd && sudo systemctl enable --now snapd.socket` |
| Arch Linux, Manjaro | `git clone https://aur.archlinux.org/snapd.git && cd snapd && makepkg -si && sudo systemctl enable --now snapd.socket` |
| Alpine Linux | `sudo apk add snapd && sudo rc-update add snapd && sudo rc-service snapd start` |

Log out and back in, or reboot, if the `snap` command is not available after installation.

Check whether another service is already using port `53`:

```bash
sudo ss -tulpn | grep ':53 ' || true
```

---

<a name="free-port-53"></a>

## Free port 53

Pi-hole FTL must bind to port `53`. Many Linux hosts run a local DNS resolver on that port.

> [!WARNING]
> Changing the host resolver can temporarily break DNS on the machine. Keep a
> recovery session available before restarting resolver services remotely.

On `systemd` hosts, disable the `systemd-resolved` stub listener:

```bash
if systemctl is-active --quiet systemd-resolved; then
    sudo mkdir -p /etc/systemd/resolved.conf.d
    printf '[Resolve]\nDNS=127.0.0.1\nDNSStubListener=no\n' | sudo tee /etc/systemd/resolved.conf.d/pihole.conf
    sudo systemctl restart systemd-resolved
fi
```

On non-`systemd` hosts, identify the process that owns the port and stop or reconfigure it:

```bash
if command -v ss >/dev/null 2>&1 && sudo ss -tulpn | grep -q ':53 '; then
    sudo ss -tulpn | grep ':53 '
fi
```

---

<a name="install-the-snap"></a>

## Install the snap

Install the package from the Snap Store:

```bash
sudo snap install pihole-by-rajannpatel
```

Map the standard `pihole` command alias:

```bash
sudo snap alias pihole-by-rajannpatel.pihole pihole
```

Check the automatically connected interfaces:

```bash
snap connections pihole-by-rajannpatel
```

Normal DNS and dashboard operation require `network`, `network-bind`, and `network-observe`.

---

<a name="connect-optional-interfaces"></a>

## Connect optional interfaces

Connect only the interfaces required by the deployment.

For web console host telemetry:

```bash
sudo snap connect pihole-by-rajannpatel:system-observe
sudo snap connect pihole-by-rajannpatel:hardware-observe
sudo snap connect pihole-by-rajannpatel:mount-observe
```

For DNSSEC time checks and process scheduling:

```bash
sudo snap connect pihole-by-rajannpatel:time-control
sudo snap connect pihole-by-rajannpatel:process-control
```

For DHCP server mode:

```bash
sudo snap connect pihole-by-rajannpatel:network-control
sudo snap connect pihole-by-rajannpatel:firewall-control
```

---

<a name="start-and-configure-pi-hole"></a>

## Start and configure Pi-hole

Run the repair and configuration flow:

```bash
sudo pihole -r
```

The wizard checks prerequisites, detects port `53` conflicts, configures upstream DNS servers, prompts for a web administrator password, and enables the `pihole-ftl` service.

To start the daemon and set the password manually instead:

```bash
sudo snap start --enable pihole-by-rajannpatel.pihole-ftl
sudo pihole setpassword
```

Open the web interface:

```text
http://<host-ip>/admin
```

---

<a name="automate-installation"></a>

## Automate installation

Use cloud-init for repeatable Linux, VM, Ubuntu Core, or bare-metal deployments. Follow the [Install using cloud-init](./How-to:-install-using-cloud-init) guide.

---

<a name="uninstall-the-snap"></a>

## Uninstall the snap

Remove the snap:

```bash
sudo snap remove pihole-by-rajannpatel
```

If this guide created a `systemd-resolved` drop-in, remove it and restart the resolver:

```bash
sudo rm -f /etc/systemd/resolved.conf.d/pihole.conf
sudo systemctl restart systemd-resolved
```
