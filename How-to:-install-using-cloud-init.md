Use cloud-init to install and configure the Pi-hole snap during first boot. This workflow supports Ubuntu LTS, Ubuntu Core, Multipass, LXD, and public cloud instances that accept cloud-init user data. For a comparison of those runtime targets, see [Deployment environment comparison](./Reference:-deployment-environment-comparison).

Run launch commands from the host that manages the VM, container, or cloud instance. Commands in the cloud-init file run on the target system during first boot.

<details>
<summary>&ensp;TABLE OF CONTENTS<br><sup>&emsp;&ensp;&thinsp;&thinsp;CLICK TO EXPAND</sup><br></summary>

- **[Create the cloud-init file](#create-the-cloud-init-file)**<br><sub>Define resolver, snap, and service setup</sub><br>
- **[Launch with Multipass](#launch-with-multipass)**<br><sub>Provision a local virtual machine</sub><br>
- **[Launch with LXD](#launch-with-lxd)**<br><sub>Provision a Linux system container</sub><br>
- **[Launch on a public cloud](#launch-on-a-public-cloud)**<br><sub>Provide user data to a cloud instance</sub><br>

</details>

---

<a name="create-the-cloud-init-file"></a>

## Create the cloud-init file

Save the following configuration as `cloud-init.yaml`:

```yaml
#cloud-config

write_files:
  - path: /etc/systemd/resolved.conf.d/pihole.conf
    content: |
      [Resolve]
      DNS=127.0.0.1
      DNSStubListener=no

snap:
  commands:
    - [install, pihole-by-rajannpatel]
    - [alias, pihole-by-rajannpatel.pihole, pihole]

    # Connect optional telemetry interfaces.
    # - [connect, pihole-by-rajannpatel:system-observe]
    # - [connect, pihole-by-rajannpatel:hardware-observe]
    # - [connect, pihole-by-rajannpatel:mount-observe]

    # Connect optional optimization interfaces.
    # - [connect, pihole-by-rajannpatel:time-control]
    # - [connect, pihole-by-rajannpatel:process-control]

runcmd:
  - systemctl restart systemd-resolved
  - snap start --enable pihole-by-rajannpatel.pihole-ftl
```

> [!IMPORTANT]
> Review `runcmd` before using this file on a reachable network. It starts the
> daemon automatically, so set a web administrator password or restrict access
> before exposing the dashboard beyond a trusted LAN.

---

<a name="launch-with-multipass"></a>

## Launch with Multipass

Launch an Ubuntu Core VM:

```bash
multipass launch --name pihole-core-vm --cpus 4 --memory 8G --cloud-init cloud-init.yaml core:core26
```

Or launch an Ubuntu LTS VM:

```bash
multipass launch --name pihole-lts-vm --cpus 4 --memory 8G --cloud-init cloud-init.yaml lts
```

List the instances and note the IP address:

```bash
multipass list
```

Open the web interface:

```text
http://<vm-ip>/admin
```

---

<a name="launch-with-lxd"></a>

## Launch with LXD

Create the container:

```bash
lxc init ubuntu:lts pihole-container
```

Inject the cloud-init file:

```bash
lxc config set pihole-container user.user-data - < cloud-init.yaml
```

Start the container:

```bash
lxc start pihole-container
```

If clients must reach Pi-hole through the LXD host, free the host DNS port and add proxy devices:

```bash
sudo mkdir -p /etc/systemd/resolved.conf.d
printf '[Resolve]\nDNSStubListener=no\n' | sudo tee /etc/systemd/resolved.conf.d/pihole.conf
sudo systemctl restart systemd-resolved

lxc config device add pihole-container pihole-port-80-tcp proxy listen=tcp:0.0.0.0:80 connect=tcp:127.0.0.1:80
lxc config device add pihole-container pihole-port-443-tcp proxy listen=tcp:0.0.0.0:443 connect=tcp:127.0.0.1:443
lxc config device add pihole-container pihole-port-53-tcp proxy listen=tcp:0.0.0.0:53 connect=tcp:127.0.0.1:53
lxc config device add pihole-container pihole-port-53-udp proxy listen=udp:0.0.0.0:53 connect=udp:127.0.0.1:53
```

---

<a name="launch-on-a-public-cloud"></a>

## Launch on a public cloud

Use this procedure for cloud platforms that accept cloud-init user data, such as Amazon EC2, Azure Virtual Machines, and Google Compute Engine.

1. Select a supported Ubuntu LTS or Ubuntu Core image.
2. Paste the contents of `cloud-init.yaml` into the instance user data field.
3. Configure the cloud firewall or security group to allow required inbound traffic.
4. Allow inbound TCP and UDP traffic on port `53` for DNS clients.
5. Allow inbound TCP traffic on port `80` for the web interface, or use a reverse proxy for HTTPS.
6. Boot the instance and open `http://<instance-ip>/admin`.
