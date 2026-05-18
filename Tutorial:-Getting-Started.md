This tutorial will guide you through the process of taking a fresh Ubuntu machine and turning it into a network-wide ad blocker using the Pi-hole snap.

> [!NOTE]
> **Pre-release status.** This snap is currently in pre-release and is available in the `edge` channel of the Snap Store.
<details>
<summary>&ensp;TABLE OF CONTENTS<br><sup>&emsp;&ensp;&thinsp;&thinsp;CLICK TO EXPAND</sup><br></summary>

- **[1. INSTALL THE SNAP](#1-install-the-snap)**
- **[2. FREE UP PORT 53](#2-free-up-port-53)**
- **[3. CONNECT REQUIRED INTERFACES](#3-connect-required-interfaces)**
- **[4. START THE DAEMON](#4-start-the-daemon)**
- **[5. RETRIEVE YOUR ADMIN PASSWORD](#5-retrieve-your-admin-password)**
- **[6. ACCESS THE DASHBOARD](#6-access-the-dashboard)**
- **[7. AUTOMATED GRAVITY UPDATES](#7-automated-gravity-updates)**
- **[8. AUTOMATIC UPDATES (SNAP REFRESHES)](#8-automatic-updates-snap-refreshes)**

</details>

---


<a name="1-install-the-snap"></a>
## 1. Install the snap

Installation is a single command:

```bash
sudo snap install pihole-by-rajannpatel --edge
```

> [!IMPORTANT]
> **Pre-release Aliasing:** Because the snap is published under the developer namespace `pihole-by-rajannpatel` rather than `pihole`, its commands are prefixed to prevent collisions. To use the standard `pihole` commands shown in this documentation, you must map the aliases manually after installation:
> ```bash
> sudo snap alias pihole-by-rajannpatel.pihole pihole
> sudo snap alias pihole-by-rajannpatel.check-system pihole.check-system
> sudo snap alias pihole-by-rajannpatel.health pihole.health
> sudo snap alias pihole-by-rajannpatel.status pihole.status
> sudo snap alias pihole-by-rajannpatel.debug pihole.debug
> sudo snap alias pihole-by-rajannpatel.snapdebug pihole.snapdebug
> ```

<a name="2-free-up-port-53"></a>
## 2. Free up port 53

Pi-hole acts as a DNS resolver, meaning it absolutely must bind to port 53. On modern Ubuntu systems, the `systemd-resolved` local DNS resolver service holds this port for its local stub listener.

You must disable the stub listener so Pi-hole can bind:

```bash
sudo mkdir -p /etc/systemd/resolved.conf.d
printf '[Resolve]\nDNSStubListener=no\n' | sudo tee /etc/systemd/resolved.conf.d/pihole.conf
sudo systemctl restart systemd-resolved
```

> [!TIP]
> **Check your ports!** To proactively verify that port 53 (and port 80 for the web dashboard) is fully available, run the built-in diagnostic tool:
> ```bash
> sudo pihole.check-system
> ```
> It will tell you exactly what is blocking the ports and give you copy-pasteable remediation commands.

<a name="3-connect-required-interfaces"></a>
## 3. Connect required interfaces

Snaps are strictly confined. By default, the Pi-hole daemon cannot bind to privileged network ports. You must explicitly grant it permission:

```bash
sudo snap connect pihole-by-rajannpatel:network-bind
```

*(Note: Depending on your exact needs, you may also want to manually connect the following optional interfaces):*
- `sudo snap connect pihole-by-rajannpatel:time-control`
  *(Allows Pi-hole's embedded NTP client to manage your system clock, which is highly recommended if you are using DNSSEC).*
- `sudo snap connect pihole-by-rajannpatel:system-observe`
  `sudo snap connect pihole-by-rajannpatel:hardware-observe`
  `sudo snap connect pihole-by-rajannpatel:mount-observe`
  *(Allows the Pi-hole web dashboard to display accurate CPU temperature, core counts, total memory, and disk usage telemetry).*
- `sudo snap connect pihole-by-rajannpatel:process-control`
  *(Allows the daemon to set its own scheduler priority to `-10` to process DNS queries faster under high system load).*

<a name="4-start-the-daemon"></a>
## 4. Start the daemon

When the snap is first installed, the Pi-hole daemon is disabled to give you time to free port 53. Now that the port is free and the interfaces are connected, you can enable and start it:

```bash
sudo snap start --enable pihole-by-rajannpatel.pihole-ftl
```

<a name="5-retrieve-your-admin-password"></a>
## 5. Retrieve your admin password

Pi-hole's web interface requires a password. On first startup, the daemon automatically generates a random password and prints it to its logs. 

Retrieve it by checking the logs:

```bash
sudo snap logs pihole-by-rajannpatel-by-rajannpatel.pihole-ftl | grep -i password
```

<a name="6-access-the-dashboard"></a>
## 6. Access the dashboard

You're done! Navigate to `http://<your-machine-ip>/admin` in your browser. You can log in using the password you retrieved in the previous step, and you should now point your router (or your individual clients) to this machine's IP address for DNS resolution!

<a name="7-automated-gravity-updates"></a>
## 7. Automated gravity updates

Out of the box, the snap will automatically update your adlists (the gravity database) once a week, every Sunday between 3:00 AM and 5:00 AM. You do not need to set up any cron jobs manually.

If you ever want to run a gravity update manually, you can use the wrapper script:
```bash
sudo pihole -g
```

<a name="8-automatic-updates-snap-refreshes"></a>
## 8. Automatic updates (snap refreshes)

Snaps automatically update in the background. Because Pi-hole manages DNS for your entire network, these updates have been engineered to be **completely safe and zero-downtime**. The new daemon is started before the old one is stopped, and if any configuration migration or DNS health check fails, the system will automatically abort the update and roll back to the previous working version. You do not need to worry about an update taking your network offline!
