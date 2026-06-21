Configure DHCP only when the Pi-hole host will assign IP leases on the local network. DNS-only deployments do not need the elevated DHCP interfaces.

Run commands in this guide from the Pi-hole host.

> [!WARNING]
> Disable any existing DHCP server on the same LAN before enabling Pi-hole DHCP.
> Two active DHCP servers on one broadcast domain can assign conflicting
> addresses, routers, or DNS settings.

<details>
<summary>&ensp;TABLE OF CONTENTS<br><sup>&emsp;&ensp;&thinsp;&thinsp;CLICK TO EXPAND</sup><br></summary>

- **[Connect the DHCP interfaces](#connect-the-dhcp-interfaces)**<br><sub>Grant network-control and firewall-control permissions</sub><br>
- **[Set the DHCP configuration](#set-the-dhcp-configuration)**<br><sub>Define lease ranges and network options</sub><br>
- **[Verify DHCP leases](#verify-dhcp-leases)**<br><sub>Confirm clients receive addresses</sub><br>

</details>

---

<a name="connect-the-dhcp-interfaces"></a>

## Connect the DHCP interfaces

Pi-hole needs `network-control` and `firewall-control` to broadcast DHCP packets from the strictly confined snap.

Connect the interfaces:

```bash
sudo snap connect pihole-by-rajannpatel:network-control
sudo snap connect pihole-by-rajannpatel:firewall-control
```

Check the connection state:

```bash
snap connections pihole-by-rajannpatel
```

---

<a name="set-the-dhcp-configuration"></a>

## Set the DHCP configuration

Use `snap set` to configure the DHCP range and network options. The snap configuration hook maps these keys into `/var/snap/pihole-by-rajannpatel/current/etc/pihole/pihole.toml` and restarts the daemon.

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

Replace the example addresses with values from the target LAN.

---

<a name="verify-dhcp-leases"></a>

## Verify DHCP leases

After enabling DHCP:

1. Renew the DHCP lease on a client device.
2. Confirm that the client receives an address from the configured range.
3. Open the Pi-hole web interface at `http://<pihole-host-ip>/admin`.
4. Check that the client appears in the lease or query views.
