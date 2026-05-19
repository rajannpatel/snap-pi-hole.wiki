LXD containers provide an excellent, lightweight environment for deploying the Pi-hole snap in production or staging environments. This guide outlines how to deploy a dedicated Pi-hole instance inside an LXD container.

<details>
<summary>&ensp;TABLE OF CONTENTS<br><sup>&emsp;&ensp;&thinsp;&thinsp;CLICK TO EXPAND</sup><br></summary>

- **[MANUAL DEPLOYMENT SCRIPT](#manual-deployment-script)**
- **[STEP-BY-STEP BREAKDOWN](#step-by-step-breakdown)**
- **[AUTOMATED DEPLOYMENT VIA CLOUD-INIT](#automated-deployment-via-cloud-init)**

</details>

---

<a name="manual-deployment-script"></a>
## Manual deployment script

If you want to get up and running immediately, here is a complete copy/pasteable script that performs all the required steps interactively:

```bash
# Install or refresh LXD
snap list lxd &> /dev/null && sudo snap refresh lxd --channel latest/stable || sudo snap install lxd --channel latest/stable

# Add current user to lxd group
sudo usermod -aG lxd $USER
newgrp lxd

# Initialize LXD with default settings
lxd init --auto


# Launch a new Ubuntu LTS container
lxc launch ubuntu:lts pihole-container
lxc exec pihole-container -- snap wait system seed

# Disable systemd-resolved stub listener in the container
lxc exec pihole-container -- sudo mkdir -p /etc/systemd/resolved.conf.d
lxc exec pihole-container -- sh -c "printf '[Resolve]\nDNSStubListener=no\n' > /etc/systemd/resolved.conf.d/pihole.conf"
lxc exec pihole-container -- sudo systemctl restart systemd-resolved

# Expose ports to the host machine
lxc config device add pihole-container pihole-port-80-tcp proxy listen=tcp:0.0.0.0:80 connect=tcp:127.0.0.1:80
lxc config device add pihole-container pihole-port-443-tcp proxy listen=tcp:0.0.0.0:443 connect=tcp:127.0.0.1:443

# Expose ports to the host machine, but only if the host machine's systemd-resolved stub listener is disabled
lxc config device add pihole-container pihole-port-53-tcp proxy listen=tcp:0.0.0.0:53 connect=tcp:127.0.0.1:53
lxc config device add pihole-container pihole-port-53-udp proxy listen=udp:0.0.0.0:53 connect=udp:127.0.0.1:53

# Install and configure the Pi-hole snap
lxc exec pihole-container -- snap install pihole-by-rajannpatel

# Map aliases to remove the pihole-by-rajannpatel prefix
lxc exec pihole-container -- snap alias pihole-by-rajannpatel.pihole pihole
lxc exec pihole-container -- snap alias pihole-by-rajannpatel.check-system pihole.check-system
lxc exec pihole-container -- snap alias pihole-by-rajannpatel.health pihole.health
lxc exec pihole-container -- snap alias pihole-by-rajannpatel.status pihole.status
lxc exec pihole-container -- snap alias pihole-by-rajannpatel.debug pihole.debug
lxc exec pihole-container -- snap alias pihole-by-rajannpatel.snapdebug pihole.snapdebug

# [REQUIRED] Allow Pi-hole to bind to port 53 (DNS) and 80/443 (Web Interface)
lxc exec pihole-container -- sudo snap connect pihole-by-rajannpatel:network-bind
# [REQUIRED] Allow Pi-hole to observe system network interfaces for configuration
lxc exec pihole-container -- sudo snap connect pihole-by-rajannpatel:network-observe

# [OPTIONAL] Allow Pi-hole to enforce accurate time synchronization for DNSSEC validation
lxc exec pihole-container -- sudo snap connect pihole-by-rajannpatel:time-control

# [OPTIONAL] Allow Pi-hole to elevate its DNS resolution threads to real-time priority
lxc exec pihole-container -- sudo snap connect pihole-by-rajannpatel:process-control

# [OPTIONAL] Allow the Web Dashboard to read and display host CPU, RAM, and disk telemetry
lxc exec pihole-container -- sudo snap connect pihole-by-rajannpatel:system-observe
lxc exec pihole-container -- sudo snap connect pihole-by-rajannpatel:hardware-observe
lxc exec pihole-container -- sudo snap connect pihole-by-rajannpatel:mount-observe

# [OPTIONAL] Elevate permissions for DHCP broadcasting if Pi-hole is your router
lxc exec pihole-container -- sudo snap connect pihole-by-rajannpatel:network-control
lxc exec pihole-container -- sudo snap connect pihole-by-rajannpatel:firewall-control

lxc exec pihole-container -- sudo snap start --enable pihole-by-rajannpatel

# Print the access URL
lxc list pihole-container -c 4 --format csv | awk '{print "\nvisit pihole at http://"$1"/admin\n"}'
```

<a name="step-by-step-breakdown"></a>
## Step-by-step breakdown

### 1. Install and initialize LXD
First, ensure the `lxd` snap is installed (or refreshed to the latest stable version). Then add the current user to the `lxd` group to allow managing containers without `sudo`, and initialize LXD with the default configuration (`--auto`).

### 2. Launch the container
Create a fresh Ubuntu LTS container named `pihole-container`. Since snaps require the core `snapd` environment to be seeded on first boot, wait for this to complete.

### 3. Disable the systemd-resolved stub listener
Ubuntu uses the `systemd-resolved` local DNS resolver service by default, which binds to port 53. Since Pi-hole needs to bind to port 53 to act as a DNS server, the `systemd-resolved` local DNS resolver service must be configured in the container to free up that port.

### 4. Expose ports
By adding proxy devices, map the container's ports (80 for HTTP, 443 for HTTPS, and 53 for DNS) to the host machine. This allows you to access the web dashboard and send DNS queries directly to the host's IP address.

### 5. Install and start Pi-hole
Install the `pihole-by-rajannpatel` snap. Next, connect the required `network-observe` plug, and start the daemon. *Note: Upon starting for the first time, a background worker will automatically build the gravity adlist database. It may take 10-15 seconds for database-related errors in the web UI to vanish.*

### 6. Access the dashboard
Finally, the script prints the IP address of the container and provides a convenient link to the admin interface.

<a name="automated-deployment-via-cloud-init"></a>
## Automated deployment via cloud-init

For automated provisioning of the LXD container and non-interactive installation of the Pi-hole snap, refer to the [[Install using cloud-init|How-To:-Install-using-cloud-init]] guide.

<br>

<a name="tearing-down"></a>
## Tearing down

If you want to start over, or simply clean up your system, you can completely eradicate the container and all of its associated Pi-hole data (including logs and databases) with a single command:

```bash
lxc delete pihole-container --force
```
