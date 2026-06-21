Install Pi-hole in an LXD container when the host also runs other services or when container snapshots and migration are useful. The container runs the Pi-hole snap, and LXD proxy devices expose DNS and web ports to the network. For a comparison with other runtime targets, see [Deployment environment comparison](./Reference:-deployment-environment-comparison).

Run `lxc` and `lxd` commands on the LXD host. Commands passed through `lxc exec` run inside the container.

<details>
<summary>&ensp;TABLE OF CONTENTS<br><sup>&emsp;&ensp;&thinsp;&thinsp;CLICK TO EXPAND</sup><br></summary>

- **[Prepare LXD](#prepare-lxd)**<br><sub>Install and initialize the container runtime</sub><br>
- **[Deploy with cloud-init](#deploy-with-cloud-init)**<br><sub>Launch a pre-configured container</sub><br>
- **[Install manually](#install-manually)**<br><sub>Create the container and install the snap</sub><br>
- **[Expose Pi-hole ports](#expose-pi-hole-ports)**<br><sub>Forward DNS and web traffic from the host</sub><br>
- **[Access the web interface](#access-the-web-interface)**<br><sub>Open the dashboard from a browser</sub><br>
- **[Delete the container](#delete-the-container)**<br><sub>Remove the LXD instance and its data</sub><br>

</details>

---

<a name="prepare-lxd"></a>

## Prepare LXD

Install LXD on the host:

```bash
sudo snap install lxd --channel latest/stable
```

Add the current user to the `lxd` group:

```bash
sudo usermod -aG lxd "$USER"
newgrp lxd
```

Initialize LXD with default storage and networking:

```bash
lxd init --auto
```

---

<a name="deploy-with-cloud-init"></a>

## Deploy with cloud-init

Launch an Ubuntu LTS container with the published cloud-init configuration:

```bash
lxc launch ubuntu:lts pihole-container --config user.user-data="$(curl -fsSL https://raw.githubusercontent.com/wiki/rajannpatel/snap-pi-hole/cloud-init.yaml)"
```

Follow the [Install using cloud-init](./How-to:-install-using-cloud-init) guide to customize the cloud-init file before launch.

---

<a name="install-manually"></a>

## Install manually

Use this procedure when you need to inspect or change each setup step.

1. Launch the container:

   ```bash
   lxc launch ubuntu:lts pihole-container
   lxc exec pihole-container -- snap wait system seed
   ```

2. Disable the container `systemd-resolved` stub listener:

   ```bash
   lxc exec pihole-container -- sudo mkdir -p /etc/systemd/resolved.conf.d
   lxc exec pihole-container -- sh -c "printf '[Resolve]\nDNS=127.0.0.1\nDNSStubListener=no\n' > /etc/systemd/resolved.conf.d/pihole.conf"
   lxc exec pihole-container -- sudo systemctl restart systemd-resolved
   ```

3. Install the snap:

   ```bash
   lxc exec pihole-container -- sudo snap install pihole-by-rajannpatel
   ```

4. Map the `pihole` command alias:

   ```bash
   lxc exec pihole-container -- sudo snap alias pihole-by-rajannpatel.pihole pihole
   ```

5. Connect optional telemetry interfaces if the web console must show host metrics:

   ```bash
   lxc exec pihole-container -- sudo snap connect pihole-by-rajannpatel:system-observe
   lxc exec pihole-container -- sudo snap connect pihole-by-rajannpatel:hardware-observe
   lxc exec pihole-container -- sudo snap connect pihole-by-rajannpatel:mount-observe
   ```

6. Enable the daemon and set the web password:

   ```bash
   lxc exec pihole-container -- sudo snap start --enable pihole-by-rajannpatel.pihole-ftl
   lxc exec pihole-container -- sudo pihole setpassword
   ```

---

<a name="expose-pi-hole-ports"></a>

## Expose Pi-hole ports

Add proxy devices so clients can reach Pi-hole through the LXD host:

```bash
lxc config device add pihole-container pihole-port-80-tcp proxy listen=tcp:0.0.0.0:80 connect=tcp:127.0.0.1:80
lxc config device add pihole-container pihole-port-443-tcp proxy listen=tcp:0.0.0.0:443 connect=tcp:127.0.0.1:443
lxc config device add pihole-container pihole-port-53-tcp proxy listen=tcp:0.0.0.0:53 connect=tcp:127.0.0.1:53
lxc config device add pihole-container pihole-port-53-udp proxy listen=udp:0.0.0.0:53 connect=udp:127.0.0.1:53
```

> [!NOTE]
> Free the same ports on the LXD host before adding these proxy devices. Another
> host service listening on port `53` or `80` will prevent the proxy from
> binding.

---

<a name="access-the-web-interface"></a>

## Access the web interface

List the container and note its IPv4 address:

```bash
lxc list pihole-container
```

Open one of the following URLs:

```text
http://<container-ip>/admin
http://<host-ip>/admin
```

Use the host IP address when traffic is exposed through the proxy devices.

---

<a name="delete-the-container"></a>

## Delete the container

Delete the container and its data:

```bash
lxc delete pihole-container --force
```
