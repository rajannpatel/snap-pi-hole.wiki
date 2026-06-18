If you wish to use Pi-hole as your network's DHCP server, you need to grant the [snap](https://snapcraft.io/store) elevated network privileges and configure the DHCP variables.

> [!WARNING]
> Disable any existing DHCP server on the same LAN before enabling Pi-hole DHCP.
> Two active DHCP servers on one broadcast domain can hand out conflicting
> addresses, routers, or DNS settings.

<details>
<summary>&ensp;TABLE OF CONTENTS<br><sup>&emsp;&ensp;&thinsp;&thinsp;CLICK TO EXPAND</sup><br></summary>

- **[Connect the privileged plugs](#connect-the-privileged-plugs)**<br><sub>Grant network-control and firewall-control permissions</sub><br>
- **[Configure DHCP settings](#configure-dhcp-settings)**<br><sub>Define ranges and leases via snap configuration</sub><br>

</details>

---

<a name="connect-the-privileged-plugs"></a>
## Connect the privileged plugs

DHCP server mode requires two elevated AppArmor interfaces (`network-control` and `firewall-control`). They are deliberately shipped on the same daemon (rather than splitting DHCP into a second app behind a content interface): operators who only want DNS sinkholing never connect them, so the elevated plugs have no security impact.

> [!IMPORTANT]
> Connect `network-control` and `firewall-control` only when this host will serve
> DHCP. DNS-only deployments do not need these elevated interfaces.

Connect them manually:

```bash
sudo snap connect pihole-by-rajannpatel:network-control
sudo snap connect pihole-by-rajannpatel:firewall-control
```

---

<a name="configure-dhcp-settings"></a>
## Configure DHCP settings

Use the `snap set` command to configure your DHCP ranges. The snap's configuration hook will automatically map these keys into `/var/snap/pihole-by-rajannpatel/current/etc/pihole/pihole.toml` and restart the daemon.

```bash
sudo snap set pihole-by-rajannpatel \
    ftl.dhcp.active=true \
    ftl.dhcp.ipv4.active=true \
    ftl.dhcp.ipv4.range.start="192.0.2.50" \
    ftl.dhcp.ipv4.range.end="192.0.2.150" \
    ftl.dhcp.ipv4.router="192.0.2.1" \
    ftl.dhcp.leaseTime="24h" \
    ftl.dns.domain.name="lan"
```

Once configured, verify that your devices are receiving IP addresses from the Pi-hole host.
