Use Multipass to evaluate the Pi-hole snap in a local Ubuntu virtual machine on Linux, macOS, or Windows. This workflow is suitable for testing and development; assign a stable IP address before using a VM as a persistent DNS resolver. For a comparison with other runtime targets, see [Deployment environment comparison](./Reference:-deployment-environment-comparison).

Run `multipass` commands in a terminal on the host. After `multipass shell pihole-vm`, run the following installation commands inside the VM until the guide tells you to return to the host.

> [!WARNING]
> Multipass VM IP addresses are not static by default. Do not point production
> clients at a Multipass VM unless its network address is stable.

<details>
<summary>&ensp;TABLE OF CONTENTS<br><sup>&emsp;&ensp;&thinsp;&thinsp;CLICK TO EXPAND</sup><br></summary>

- **[Prepare Multipass](#prepare-multipass)**<br><sub>Install the local VM runtime</sub><br>
- **[Deploy Ubuntu Core with cloud-init](#deploy-ubuntu-core-with-cloud-init)**<br><sub>Launch a Core VM and wait for snap installation</sub><br>
- **[Deploy Ubuntu LTS with cloud-init](#deploy-ubuntu-lts-with-cloud-init)**<br><sub>Launch a standard Ubuntu VM</sub><br>
- **[Install manually](#install-manually)**<br><sub>Configure the snap inside the VM</sub><br>
- **[Access the web interface](#access-the-web-interface)**<br><sub>Find the VM address and open Pi-hole</sub><br>
- **[Delete the VM](#delete-the-vm)**<br><sub>Remove the test instance</sub><br>

</details>

---

<a name="prepare-multipass"></a>

## Prepare Multipass

Install Multipass on the host:

- Linux

   ```bash
   sudo snap install multipass
   ```

- macOS

   ```bash
   brew install --cask multipass
   ```

- Windows

   Install Multipass with the Windows installer, then run the Bash commands in this guide from Git Bash.

---

<a name="deploy-ubuntu-core-with-cloud-init"></a>

## Deploy Ubuntu Core with cloud-init

Ubuntu Core can reboot during first boot provisioning. Use a wait loop before printing the Pi-hole URL.

On the host, launch the VM:

```bash
multipass launch \
  --name pihole-vm \
  --cpus 4 \
  --memory 8G \
  --cloud-init https://raw.githubusercontent.com/wiki/rajannpatel/snap-pi-hole/cloud-init.yaml \
  core:core26
```

On the host, wait until the snap is installed:

```bash
until multipass exec pihole-vm -- sh -c "snap info pihole-by-rajannpatel 2>/dev/null | grep '^installed:'"; do sleep 5; done
```

On the host, print the admin URL:

```bash
multipass info pihole-vm | awk '/IPv4:/ {print "Pi-hole admin panel: http://" $2 "/admin"}'
```

---

<a name="deploy-ubuntu-lts-with-cloud-init"></a>

## Deploy Ubuntu LTS with cloud-init

On the host, launch an Ubuntu LTS VM:

```bash
multipass launch \
  --name pihole-vm \
  --cpus 4 \
  --memory 8G \
  --cloud-init https://raw.githubusercontent.com/wiki/rajannpatel/snap-pi-hole/cloud-init.yaml \
  lts
```

On the host, print the admin URL:

```bash
multipass info pihole-vm | awk '/IPv4:/ {print "Pi-hole admin panel: http://" $2 "/admin"}'
```

---

<a name="install-manually"></a>

## Install manually

Use this procedure when you want to configure the VM without cloud-init.

1. On the host, launch an Ubuntu LTS VM:

   ```bash
   multipass launch --name pihole-vm --cpus 4 --memory 8G lts
   ```

2. On the host, open a shell in the VM:

   ```bash
   multipass shell pihole-vm
   ```

3. In the VM, disable the `systemd-resolved` stub listener:

   ```bash
   sudo mkdir -p /etc/systemd/resolved.conf.d
   printf '[Resolve]\nDNS=127.0.0.1\nDNSStubListener=no\n' | sudo tee /etc/systemd/resolved.conf.d/pihole.conf
   sudo systemctl restart systemd-resolved
   ```

4. In the VM, install the snap:

   ```bash
   sudo snap install pihole-by-rajannpatel
   ```

5. In the VM, map the `pihole` command alias:

   ```bash
   sudo snap alias pihole-by-rajannpatel.pihole pihole
   ```

6. In the VM, connect optional telemetry interfaces:

   ```bash
   sudo snap connect pihole-by-rajannpatel:system-observe
   sudo snap connect pihole-by-rajannpatel:hardware-observe
   sudo snap connect pihole-by-rajannpatel:mount-observe
   ```

7. In the VM, enable the daemon and set the web password:

   ```bash
   sudo snap start --enable pihole-by-rajannpatel.pihole-ftl
   sudo pihole setpassword
   ```

---

<a name="access-the-web-interface"></a>

## Access the web interface

On the host, list the VM:

```bash
multipass list
```

Open the Pi-hole web interface:

```text
http://<vm-ip>/admin
```

---

<a name="delete-the-vm"></a>

## Delete the VM

On the host, delete and purge the VM:

```bash
multipass delete --purge pihole-vm
```
