This tutorial will guide you through the process of taking a fresh Ubuntu machine and turning it into a network-wide ad blocker using the Pi-hole snap.

> [!NOTE]
> **Pre-release status.** This snap is currently in pre-release and is available in the `edge` channel of the Snap Store.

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
> sudo snap alias pihole-by-rajannpatel.gravity-sync pihole.gravity-sync
> ```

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

## 3. Connect required interfaces

Snaps are strictly confined. By default, the Pi-hole daemon cannot bind to privileged network ports. You must explicitly grant it permission:

```bash
sudo snap connect pihole-by-rajannpatel:network-bind
```

*(Note: Depending on your exact needs, you may also want to connect `system-observe`, `hardware-observe`, and `mount-observe` for full web dashboard functionality).*

## 4. Start the daemon

When the snap is first installed, the Pi-hole daemon is disabled to give you time to free port 53. Now that the port is free and the interfaces are connected, you can enable and start it:

```bash
sudo snap start --enable pihole-by-rajannpatel.pihole-ftl
```

## 5. Retrieve your admin password

Pi-hole's web interface requires a password. On first startup, the daemon automatically generates a random password and prints it to its logs. 

Retrieve it by checking the logs:

```bash
sudo snap logs pihole-by-rajannpatel-by-rajannpatel.pihole-ftl | grep -i password
```

## 6. Access the dashboard

You're done! Navigate to `http://<your-machine-ip>/admin` in your browser. You can log in using the password you retrieved in the previous step, and you should now point your router (or your individual clients) to this machine's IP address for DNS resolution!

## 7. Automated Gravity Updates

Out of the box, the snap will automatically update your adlists (the gravity database) once a week, every Sunday between 3:00 AM and 5:00 AM. You do not need to set up any cron jobs manually.

If you ever want to run a gravity update manually, you can use the wrapper script:
```bash
sudo pihole -g
```

## 8. Automatic Updates (Snap Refreshes)

Snaps automatically update in the background. Because Pi-hole manages DNS for your entire network, these updates have been engineered to be **completely safe and zero-downtime**. The new daemon is started before the old one is stopped, and if any configuration migration or DNS health check fails, the system will automatically abort the update and roll back to the previous working version. You do not need to worry about an update taking your network offline!
