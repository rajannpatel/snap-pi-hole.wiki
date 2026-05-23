[Multipass](https://multipass.run/) is a lightweight virtual machine manager for macOS, Windows, and Linux. It allows you to quickly launch and manage [Ubuntu](https://ubuntu.com/) virtual machines locally—making it the ideal platform for testing and developing the [Pi-hole snap](https://snapcraft.io/pihole-by-rajannpatel) across different environments.

> [!WARNING]
> **Tinkering and development only** Multipass virtual machine IP addresses are not static by default. This guide is intended for installing Pi-hole into a virtual machine on a Windows, macOS, or Linux desktop for learning, tinkering, and experimenting. It is not well suited for running a persistent, production network service.

<details>
<summary>&ensp;TABLE OF CONTENTS<br><sup>&emsp;&ensp;&thinsp;&thinsp;CLICK TO EXPAND</sup><br></summary>

- **[Prerequisites](#prerequisites)**<br><sub>Launching the virtual machine</sub><br>
- **[Automated deployment via cloud-init](#automated-deployment-via-cloud-init)**<br><sub>Zero-touch bootstrapping with cloud-init</sub><br>
- **[Manual installation pathway](#manual-installation-pathway)**<br><sub>Step-by-step snap deployment</sub><br>
- **[Access the dashboard](#access-the-dashboard)**<br><sub>Locating the VM IP and logging in</sub><br>
- **[Tearing down](#tearing-down)**<br><sub>Cleaning up VM resources</sub><br>

</details>

---

<a name="prerequisites"></a>
## Prerequisites

Before starting, ensure you have Multipass installed on your host system:
* **Windows**: Install via `winget install Canonical.Multipass` or download from the official installer.
* **macOS**: Install via `brew install --cask multipass` or download from the official installer.
* **Linux**: Install via [snap](https://snapcraft.io/store): `sudo snap install multipass`.

For detailed, OS-specific installation instructions, refer to the [Multipass installation documentation](https://multipass.run/docs/install-multipass).

---

<a name="automated-deployment-via-cloud-init"></a>
## Automated deployment via cloud-init

The fastest way to get a pre-configured Pi-hole instance running is to pass the `cloud-init.yaml` blueprint directly to the `multipass launch` command.

### Ubuntu Core VM deployment

To deploy on [Ubuntu Core](https://ubuntu.com/core) 24, follow the steps below based on the host operating system.

> [!NOTE]
> Ubuntu Core instances automatically reboot immediately after they are provisioned, which is often unexpected. This reboot requires the polling loop in Step 2 to wait for the VM to become fully operational and finish the snap installation.

#### Linux and macOS

Run the following commands:

```bash
# 1. spin up the Ubuntu Core 24 VM
multipass launch \
  --name pihole-vm \
  --cpus 4 \
  --memory 8G \
  --cloud-init https://raw.githubusercontent.com/wiki/rajannpatel/snap-pi-hole/cloud-init.yaml \
  core24


# 2. wait until snap installs
until multipass exec pihole-vm -- sh -c "snap info pihole-by-rajannpatel 2>/dev/null | grep '^installed:'"; do sleep 5; done


# 3. print the Pi-hole admin URL
multipass info pihole-vm | awk '/IPv4:/ {print "Pi-hole admin panel: http://" $2 "/admin"}'
```

#### Windows

On Windows, run the launch command and the PowerShell-specific polling statement:

```powershell
# 1. spin up the Ubuntu Core 24 VM
multipass launch `
  --name pihole-vm `
  --cpus 4 `
  --memory 8G `
  --cloud-init https://raw.githubusercontent.com/wiki/rajannpatel/snap-pi-hole/cloud-init.yaml `
  core24

# 2. wait until snap installs (Windows PowerShell syntax)
while (((multipass exec pihole-vm -- sh -c "snap info pihole-by-rajannpatel 2>$null") -join "`n") -notmatch "^installed:") { Start-Sleep -Seconds 5 }; multipass exec pihole-vm -- sh -c "snap info pihole-by-rajannpatel 2>/dev/null | grep '^installed:'"

# 3. print the Pi-hole admin URL
multipass info pihole-vm | awk '/IPv4:/ {print "Pi-hole admin panel: http://" $2 "/admin"}'
```

### Ubuntu LTS VM deployment

Starting a standard [Ubuntu LTS](https://ubuntu.com/) instance does not require these polling steps because standard Ubuntu LTS VMs do not perform an automatic reboot immediately after provisioning. To launch a standard Ubuntu LTS Server VM:

```bash
multipass launch \
  --name pihole-vm \
  --cpus 4 \
  --memory 8G \
  --cloud-init https://raw.githubusercontent.com/wiki/rajannpatel/snap-pi-hole/cloud-init.yaml \
  lts
```

Once launched, print the admin panel URL:

```bash
multipass info pihole-vm | awk '/IPv4:/ {print "Pi-hole admin panel: http://" $2 "/admin"}'
```

---

<a name="manual-installation-pathway"></a>
## Manual installation pathway

If you prefer to configure the virtual machine step-by-step, follow the manual workflow:

### 1. Launch the VM
Start a clean Ubuntu LTS instance:
```bash
multipass launch --name pihole-vm --cpus 4 --memory 8G lts
```

### 2. Access the VM shell
Open an interactive shell inside the newly created virtual machine:
```bash
multipass shell pihole-vm
```

### 3. Free port 53
Within the VM shell, disable the local `systemd-resolved` stub listener on port 53 so Pi-hole can bind to it:
```bash
sudo mkdir -p /etc/systemd/resolved.conf.d
printf '[Resolve]\nDNS=127.0.0.1\nDNSStubListener=no\n' | sudo tee /etc/systemd/resolved.conf.d/pihole.conf
sudo systemctl restart systemd-resolved
```

### 4. Install the snap
Install the `pihole-by-rajannpatel` package inside the VM:
```bash
sudo snap install pihole-by-rajannpatel
```

### 5. Configure aliases
Map convenience command aliases:
```bash
sudo snap alias pihole-by-rajannpatel.pihole pihole
sudo snap alias pihole-by-rajannpatel.check-system pihole.check-system
sudo snap alias pihole-by-rajannpatel.health pihole.health
sudo snap alias pihole-by-rajannpatel.status pihole.status
sudo snap alias pihole-by-rajannpatel.debug pihole.debug
sudo snap alias pihole-by-rajannpatel.snapdebug pihole.snapdebug
```

### 6. Connect interfaces
Connect the diagnostics interface:
```bash
sudo snap connect pihole-by-rajannpatel:network-observe
```

*(Optional)* Connect additional system observation or optimization interfaces:
```bash
sudo snap connect pihole-by-rajannpatel:system-observe
sudo snap connect pihole-by-rajannpatel:hardware-observe
sudo snap connect pihole-by-rajannpatel:mount-observe
```

### 7. Start the daemon
Enable and start the Pi-hole FTL DNS engine service:
```bash
sudo snap start --enable pihole-by-rajannpatel.pihole-ftl
sudo pihole setpassword
```

---

<a name="access-the-dashboard"></a>
## Access the dashboard

1. **Get the VM IP address**
   
    From your host machine's terminal, list the active virtual machines:
    ```bash
    multipass list
    ```
    Note the IPv4 address listed for your VM (e.g. `10.123.45.67`).

2. **Open the web dashboard**
   
    Open your host machine's web browser and navigate to `http://<vm-ip>/admin`.

---

<a name="tearing-down"></a>
## Tearing down

To delete a virtual machine and erase all associated data, run:
```bash
# Delete and completely purge a specific VM (e.g. pihole-vm)
multipass delete --purge pihole-vm
```
