This guide explains how to automate the installation and configuration of the Pi-hole snap using `cloud-init`.

<details>
<summary>&ensp;TABLE OF CONTENTS<br><sup>&emsp;&ensp;&thinsp;&thinsp;CLICK TO EXPAND</sup><br></summary>

- **[OS FLAVOR BLUEPRINTS](#os-flavor-blueprints)**
- **[PROVISIONING PATHWAYS](#provisioning-pathways)**

</details>

---

`cloud-init` is the industry-standard multi-distribution method for cross-platform cloud instance initialization. It allows you to bootstrap and configure your Pi-hole snap environment automatically on boot—completely hands-off.

When deploying via `cloud-init`, you must select the appropriate blueprint configuration based on your operating system flavor:

* **Ubuntu Core**
  
   The transaction-safe, minimal, snap-only operating system. System updates are managed automatically by the snap daemon, so traditional package manager commands (`apt`) are invalid and omitted.

* **Ubuntu LTS / Server**
  
   The traditional, mutable operating system. Includes package manager upgrades (`apt`) to ensure host operating system security updates are applied at boot.

---

<a name="os-flavor-blueprints"></a>
## OS flavor blueprints

Choose the configuration blueprint below that matches your target operating system.

### Ubuntu Core blueprint

Save the following YAML structure as `cloud-init-immutable.yaml`. This configuration uses snapd native directives to configure interface connections and aliases without invoking non-existent APT package managers:

<details>
<summary>&ensp;VIEW UBUNTU CORE CLOUD-INIT.YAML<br><sup>&emsp;&ensp;&thinsp;&thinsp;CLICK TO EXPAND</sup><br></summary>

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
    # 1. Install the Pi-hole snap
    - [install, pihole-by-rajannpatel]
    
    # 2. Configure convenience aliases
    - [alias, pihole-by-rajannpatel.pihole, pihole]
    - [alias, pihole-by-rajannpatel.check-system, pihole.check-system]
    - [alias, pihole-by-rajannpatel.health, pihole.health]
    - [alias, pihole-by-rajannpatel.status, pihole.status]
    - [alias, pihole-by-rajannpatel.debug, pihole.debug]
    - [alias, pihole-by-rajannpatel.snapdebug, pihole.snapdebug]
    
    # 3. Connect required diagnostics plug
    - [connect, pihole-by-rajannpatel:network-observe]
    
    # 4. Connect optional telemetry plugs
    - [connect, pihole-by-rajannpatel:system-observe]
    - [connect, pihole-by-rajannpatel:hardware-observe]
    - [connect, pihole-by-rajannpatel:mount-observe]
    
    # 5. Connect optional optimization plugs
    - [connect, pihole-by-rajannpatel:time-control]
    - [connect, pihole-by-rajannpatel:process-control]

runcmd:
  # Restart resolver to free port 53 and enable the daemon service
  - systemctl restart systemd-resolved
  - snap start --enable pihole-by-rajannpatel.pihole-ftl
```

</details>

### Ubuntu LTS blueprint

Save the following YAML structure as `cloud-init-mutable.yaml`. This configuration updates and upgrades the host OS before installing the snap package:

<details>
<summary>&ensp;VIEW UBUNTU LTS CLOUD-INIT.YAML<br><sup>&emsp;&ensp;&thinsp;&thinsp;CLICK TO EXPAND</sup><br></summary>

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
    # 1. Install the Pi-hole snap
    - [install, pihole-by-rajannpatel]
    
    # 2. Configure convenience aliases
    - [alias, pihole-by-rajannpatel.pihole, pihole]
    - [alias, pihole-by-rajannpatel.check-system, pihole.check-system]
    - [alias, pihole-by-rajannpatel.health, pihole.health]
    - [alias, pihole-by-rajannpatel.status, pihole.status]
    - [alias, pihole-by-rajannpatel.debug, pihole.debug]
    - [alias, pihole-by-rajannpatel.snapdebug, pihole.snapdebug]
    
    # 3. Connect required diagnostics plug
    - [connect, pihole-by-rajannpatel:network-observe]
    
    # 4. Connect optional telemetry plugs
    - [connect, pihole-by-rajannpatel:system-observe]
    - [connect, pihole-by-rajannpatel:hardware-observe]
    - [connect, pihole-by-rajannpatel:mount-observe]
    
    # 5. Connect optional optimization plugs
    - [connect, pihole-by-rajannpatel:time-control]
    - [connect, pihole-by-rajannpatel:process-control]

runcmd:
  # Restart resolver to free port 53 and enable the daemon service
  - systemctl restart systemd-resolved
  - snap start --enable pihole-by-rajannpatel.pihole-ftl
```

</details>

---

<a name="provisioning-pathways"></a>
## Provisioning pathways

Deploy your cloud-init configurations using either of the following platforms.

### Pathway A: Multipass (cross-platform VMs)

Multipass is a lightweight VM manager for macOS, Windows, and Linux. It is the recommended path for local testing and multi-platform development:

1. **Launch the instance**
   
    Pass your cloud-init YAML file directly to the Multipass CLI:
    ```bash
    # To launch an Ubuntu Core 24 instance:
    multipass launch --name pihole-core --cloud-init cloud-init-immutable.yaml core24
    
    # To launch a standard Ubuntu LTS Server instance:
    multipass launch --name pihole-lts --cloud-init cloud-init-mutable.yaml lts
    ```

2. **Find the IP address**
   
    Verify the instance is running and query its IP address:
    ```bash
    multipass list
    ```

3. **Access the dashboard**
   
    Open your web browser and navigate to `http://<vm-ip>/admin`.

### Pathway B: LXD (Linux system containers)

LXD is a high-performance system container manager designed for density and low-overhead environments. It is ideal for local infrastructure on Linux:

1. **Initialize the container**
   
    Create a container shell mapping using the Ubuntu LTS image:
    ```bash
    lxc init ubuntu:lts pihole-container
    ```

2. **Inject the cloud-init metadata**
   
    Set the container's `user.user-data` property to match the cloud-init configuration:
    ```bash
    # Inject our Ubuntu LTS configuration
    curl -fsSL https://raw.githubusercontent.com/wiki/rajannpatel/snap-pi-hole/cloud-init-mutable.yaml | lxc config set pihole-container user.user-data -
    ```

3. **Launch the container**
   
    Start the container to trigger the cloud-init installer:
    ```bash
    lxc start pihole-container
    ```

4. **Free port 53 on the host machine**
   
    To route external DNS queries, disable the host machine's `systemd-resolved` stub listener on port 53:
    ```bash
    sudo mkdir -p /etc/systemd/resolved.conf.d
    printf '[Resolve]\nDNSStubListener=no\n' | sudo tee /etc/systemd/resolved.conf.d/pihole.conf
    sudo systemctl restart systemd-resolved
    ```

5. **Proxy traffic to the container**
   
    Map ports 80, 443, and 53 from the host machine directly to the LXD container's localhost interface:
    ```bash
    lxc config device add pihole-container pihole-port-80-tcp proxy listen=tcp:0.0.0.0:80 connect=tcp:127.0.0.1:80
    lxc config device add pihole-container pihole-port-443-tcp proxy listen=tcp:0.0.0.0:443 connect=tcp:127.0.0.1:443
    lxc config device add pihole-container pihole-port-53-tcp proxy listen=tcp:0.0.0.0:53 connect=tcp:127.0.0.1:53
    lxc config device add pihole-container pihole-port-53-udp proxy listen=udp:0.0.0.0:53 connect=udp:127.0.0.1:53
    ```
