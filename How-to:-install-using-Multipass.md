Multipass is a lightweight virtual machine manager for macOS, Windows, and Linux. It allows you to quickly launch and manage Ubuntu virtual machines locally—making it the ideal platform for testing and developing the Pi-hole snap across different environments.

<details>
<summary>&ensp;TABLE OF CONTENTS<br><sup>&emsp;&ensp;&thinsp;&thinsp;CLICK TO EXPAND</sup><br></summary>

- **[PREREQUISITES](#prerequisites)**
- **[AUTOMATED DEPLOYMENT VIA CLOUD-INIT](#automated-deployment-via-cloud-init)**
- **[MANUAL INSTALLATION PATHWAY](#manual-installation-pathway)**
- **[ACCESS THE DASHBOARD](#access-the-dashboard)**
- **[TEARING DOWN](#tearing-down)**

</details>

---

<a name="prerequisites"></a>
## Prerequisites

Before starting, ensure you have Multipass installed on your host system:
* **Windows**: Install via `winget install Canonical.Multipass` or download from the official installer.
* **macOS**: Install via `brew install --cask multipass` or download from the official installer.
* **Linux**: Install via snap: `sudo snap install multipass`.

For detailed, OS-specific installation instructions, refer to the [Multipass installation documentation](https://multipass.run/docs/install-multipass).

---

<a name="automated-deployment-via-cloud-init"></a>
## Automated deployment via cloud-init

The fastest way to get a pre-configured Pi-hole instance running is to pass the `cloud-init.yaml` blueprint directly to the `multipass launch` command.

### Launch command

Launch either an Ubuntu Core or standard Ubuntu LTS virtual machine:

To launch an Ubuntu Core VM:
```bash
multipass launch \
  --name pihole-vm \
  --cpus 4 \
  --memory 8G \
  --cloud-init https://raw.githubusercontent.com/wiki/rajannpatel/snap-pi-hole/cloud-init.yaml \
  core24
```

To launch a standard Ubuntu LTS Server VM:
```
multipass launch \
  --name pihole-vm \
  --cpus 4 \
  --memory 8G \
  --cloud-init https://raw.githubusercontent.com/wiki/rajannpatel/snap-pi-hole/cloud-init.yaml \
  lts
```

> [!NOTE]
> **Ubuntu Core Provisioning:** Ubuntu Core has a reboot baked into its initial provisioning process, so be patient until the system is ready. It may temporarily appear as though Multipass has lost connectivity to the VM.

### Verify readiness

To check if the instance has finished provisioning, run:

```bash
multipass exec pihole-vm -- cat /var/lib/cloud/data/result.json
```

Once provisioning is successful, the output will look similar to this:
```json
{
 "v1": {
  "datasource": "DataSourceNoCloud [seed=/dev/sr0]",
  "errors": []
 }
}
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
