This guide explains how to automate the installation and configuration of the Pi-hole snap using `cloud-init`.

<details>
<summary>&ensp;TABLE OF CONTENTS<br><sup>&emsp;&ensp;&thinsp;&thinsp;CLICK TO EXPAND</sup><br></summary>

- **[CLOUD-INIT CONFIGURATION](#cloud-init-configuration)**
- **[PROVISIONING THE CONTAINER](#provisioning-the-container)**
- **[FREEING PORT 53](#freeing-port-53)**
- **[EXPOSING THE PORTS](#exposing-the-ports)**

</details>

---

<a name="cloud-init-configuration"></a>
## cloud-init configuration

To automate the deployment, define the `cloud-init` configuration. The configuration file installs the Pi-hole snap, configures aliases, connects required interfaces, and starts the service.

The baseline `cloud-init.yaml` file contains the following directives:

<details>
<summary>&ensp;VIEW CLOUD-INIT.YAML<br><sup>&emsp;&ensp;&thinsp;&thinsp;CLICK TO EXPAND</sup><br></summary>

```yaml
#cloud-config
package_update: true
package_upgrade: true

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
    - [alias, pihole-by-rajannpatel.check-system, pihole.check-system]
    - [alias, pihole-by-rajannpatel.health, pihole.health]
    - [alias, pihole-by-rajannpatel.status, pihole.status]
    - [alias, pihole-by-rajannpatel.debug, pihole.debug]
    - [alias, pihole-by-rajannpatel.snapdebug, pihole.snapdebug]
    - [connect, pihole-by-rajannpatel:network-bind]
    - [connect, pihole-by-rajannpatel:network-observe]
    - [connect, pihole-by-rajannpatel:time-control]
    - [connect, pihole-by-rajannpatel:system-observe]
    - [connect, pihole-by-rajannpatel:hardware-observe]
    - [connect, pihole-by-rajannpatel:mount-observe]
    - [connect, pihole-by-rajannpatel:process-control]
    - [connect, pihole-by-rajannpatel:network-control]
    - [connect, pihole-by-rajannpatel:firewall-control]

runcmd:
  - systemctl restart systemd-resolved
  - snap start --enable pihole-by-rajannpatel
```

</details>

---

<a name="provisioning-the-container"></a>
## Provisioning the container

cloud-init can be used to provision Linux instances in many places. For the purposes of this documentation, LXD containers are used to demonstrate this pattern. Note that the same principles can be applied to other cloud platforms such as AWS, Google Cloud, Azure, etc.

Initialize the LXD container, inject the `cloud-init` configuration, and start the container:

```bash
lxc init ubuntu:lts pihole-container && curl -fsSL https://raw.githubusercontent.com/wiki/rajannpatel/snap-pi-hole/cloud-init.yaml | lxc config set pihole-container user.user-data - && lxc start pihole-container
```

---

<a name="freeing-port-53"></a>
## Freeing port 53

Before exposing the DNS ports from the host to the container, check that the host machine does not occupy port 53. Ubuntu hosts run the local DNS resolver service `systemd-resolved`, which binds to this port by default. Failing to free port 53 causes the proxy commands in the next step to fail with an address in use error.

Disable the stub listener on the host machine to free port 53:

```bash
sudo mkdir -p /etc/systemd/resolved.conf.d
printf '[Resolve]\nDNSStubListener=no\n' | sudo tee /etc/systemd/resolved.conf.d/pihole.conf
sudo systemctl restart systemd-resolved
```

---

<a name="exposing-the-ports"></a>
## Exposing the ports

LXC containers reside on an isolated internal bridge network by default. To allow devices on the network to access Pi-hole, proxy traffic from the host machine to the container.

Run the following commands on the host machine to map the web dashboard (HTTP/HTTPS) and DNS traffic:

```bash
lxc config device add pihole-container pihole-port-80-tcp proxy listen=tcp:0.0.0.0:80 connect=tcp:127.0.0.1:80
lxc config device add pihole-container pihole-port-443-tcp proxy listen=tcp:0.0.0.0:443 connect=tcp:127.0.0.1:443
lxc config device add pihole-container pihole-port-53-tcp proxy listen=tcp:0.0.0.0:53 connect=tcp:127.0.0.1:53
lxc config device add pihole-container pihole-port-53-udp proxy listen=udp:0.0.0.0:53 connect=udp:127.0.0.1:53
```

After these steps are completed, the container boots, applies the `cloud-init` configuration, and launches Pi-hole.
