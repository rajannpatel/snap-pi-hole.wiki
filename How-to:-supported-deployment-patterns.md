Enterprise deployments require standardized patterns. This page outlines the three officially supported architectural patterns for the [Pi-hole snap](https://snapcraft.io/pihole-by-rajannpatel).

<details>
<summary>&ensp;TABLE OF CONTENTS<br><sup>&emsp;&ensp;&thinsp;&thinsp;CLICK TO EXPAND</sup><br></summary>

- **[Pattern A: standalone DNS forwarder](#pattern-a-standalone-dns-forwarder)**<br><sub>Dedicated internal name resolution</sub><br>
- **[Pattern B: edge DHCP server](#pattern-b-edge-dhcp-server)**<br><sub>Granular IP leasing and client stats</sub><br>
- **[Pattern C: cloud-init automated replica](#pattern-c-cloud-init-automated-replica)**<br><sub>Declarative configuration driven deployment</sub><br>

</details>

---

<a name="pattern-a-standalone-dns-forwarder"></a>
## Pattern A: standalone DNS forwarder
**Best For**: Most home and enterprise networks where an existing router or firewall handles DHCP.

**Architecture**: 
- Pi-hole only handles DNS (Port 53) and HTTP (Port 80).
- DHCP is disabled.
- The router's DHCP settings are configured to hand out the Pi-hole host's IP address as the primary DNS server.

**Implementation**:
```bash
sudo snap install pihole-by-rajannpatel

# [OPTIONAL] Allow Pi-hole to enforce accurate time synchronization for DNSSEC validation
sudo snap connect pihole-by-rajannpatel:time-control

# [OPTIONAL] Allow Pi-hole to elevate its DNS resolution threads to real-time priority
sudo snap connect pihole-by-rajannpatel:process-control

# [OPTIONAL] Allow the Web Dashboard to read and display host CPU, RAM, and disk telemetry
sudo snap connect pihole-by-rajannpatel:system-observe
sudo snap connect pihole-by-rajannpatel:hardware-observe
sudo snap connect pihole-by-rajannpatel:mount-observe

# [OPTIONAL] Elevate permissions for DHCP broadcasting if Pi-hole is your router
sudo snap connect pihole-by-rajannpatel:network-control
sudo snap connect pihole-by-rajannpatel:firewall-control
sudo snap start --enable pihole-by-rajannpatel.pihole-ftl
```

<a name="pattern-b-edge-dhcp-server"></a>
## Pattern B: edge DHCP server
**Best For**: Flat networks where the router cannot assign custom DNS servers, or where granular per-client statistics are required.

**Architecture**:
- Pi-hole handles both DNS (Port 53) and DHCP (Ports 67/546).
- The existing router's DHCP server MUST be disabled to prevent IP address conflicts.
- The [snap](https://snapcraft.io/store) requires elevated plugs to broadcast DHCP packets.

> [!WARNING]
> Run only one DHCP server per broadcast network. Disable the router's DHCP
> service before enabling Pi-hole DHCP, otherwise clients can receive conflicting
> leases and lose network connectivity.

**Implementation**:
```bash
sudo snap install pihole-by-rajannpatel

# [OPTIONAL] Allow Pi-hole to enforce accurate time synchronization for DNSSEC validation
sudo snap connect pihole-by-rajannpatel:time-control

# [OPTIONAL] Allow Pi-hole to elevate its DNS resolution threads to real-time priority
sudo snap connect pihole-by-rajannpatel:process-control

# [OPTIONAL] Allow the Web Dashboard to read and display host CPU, RAM, and disk telemetry
sudo snap connect pihole-by-rajannpatel:system-observe
sudo snap connect pihole-by-rajannpatel:hardware-observe
sudo snap connect pihole-by-rajannpatel:mount-observe

# [OPTIONAL] Elevate permissions for DHCP broadcasting if Pi-hole is your router
sudo snap connect pihole-by-rajannpatel:network-control
sudo snap connect pihole-by-rajannpatel:firewall-control

# Start the daemon
sudo snap start --enable pihole-by-rajannpatel.pihole-ftl

# Enable DHCP natively via snap set
sudo snap set pihole-by-rajannpatel ftl.dhcp.active=true
sudo snap set pihole-by-rajannpatel ftl.dhcp.ipv4.active=true
sudo snap set pihole-by-rajannpatel ftl.dhcp.ipv4.range.start="192.168.1.100"
sudo snap set pihole-by-rajannpatel ftl.dhcp.ipv4.range.end="192.168.1.200"
sudo snap set pihole-by-rajannpatel ftl.dhcp.ipv4.router="192.168.1.1"
```

<a name="pattern-c-cloud-init-automated-replica"></a>
## Pattern C: cloud-init automated replica
**Best For**: Highly automated infrastructure where Pi-hole instances are provisioned and configured programmatically.

**Architecture**:
- Pi-hole is automatically installed and configured upon boot.
- The [cloud-init](https://canonical.com/cloud-init) configuration defines the required commands, including installing the package, aliasing commands, and connecting interfaces.

**Implementation**:
For a step-by-step guide on setting up this pattern, refer to the [[Install using cloud-init|How-to:-install-using-cloud-init]] guide.
