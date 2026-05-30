
If you wish to use Pi-hole as your network's DHCP server, you need to grant the [snap](https://snapcraft.io/store) elevated network privileges and configure the DHCP variables.

## 1. Connect the privileged plugs

DHCP server mode requires two elevated AppArmor interfaces (`network-control` and `firewall-control`). They are deliberately shipped on the same daemon (rather than splitting DHCP into a second app behind a content interface): operators who only want DNS sinkholing never connect them, so the elevated plugs have no security impact.

Connect them manually:

```bash
sudo snap connect pihole-by-rajannpatel:network-control
sudo snap connect pihole-by-rajannpatel:firewall-control
```

## 2. Configure DHCP settings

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
