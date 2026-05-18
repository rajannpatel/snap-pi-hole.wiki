# How-To: Quickstart

### 1. Free up Port 53

The local DNS resolver service in Ubuntu, `systemd-resolved`, binds to port 53. Disable its stub listener to free port 53 before starting Pi-hole:

```bash
sudo mkdir -p /etc/systemd/resolved.conf.d
printf '[Resolve]\nDNSStubListener=no\n' | sudo tee /etc/systemd/resolved.conf.d/pihole.conf
sudo systemctl restart systemd-resolved
```

### 2. Install and Connect

Install the snap package and grant required network interface permissions using `snap connect`:

```bash
sudo snap install pihole-by-rajannpatel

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

sudo snap connect pihole-by-rajannpatel:network-bind

# Optional: Connect these if you plan to use Pi-hole as a DHCP server
sudo snap connect pihole-by-rajannpatel:network-control
sudo snap connect pihole-by-rajannpatel:firewall-control
```

### 3. Start and Configure

Enable the daemon and set the web administration password:

```bash
sudo snap start --enable pihole-by-rajannpatel.pihole-ftl
echo "YourSecurePasswordHere" | sudo pihole setpassword
```
Access the web dashboard at `http://<your-host-ip>/admin`.
