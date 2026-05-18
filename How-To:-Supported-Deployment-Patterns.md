Enterprise deployments require standardized patterns. This page outlines the three officially supported architectural patterns for the Pi-hole snap.

<details>
<summary>&ensp;TABLE OF CONTENTS<br><sup>&emsp;&ensp;&thinsp;&thinsp;CLICK TO EXPAND</sup><br></summary>

- **[PATTERN A: STANDALONE DNS FORWARDER](#pattern-a-standalone-dns-forwarder)**
- **[PATTERN B: EDGE DHCP SERVER](#pattern-b-edge-dhcp-server)**
- **[PATTERN C: CLOUD-INIT AUTOMATED REPLICA](#pattern-c-cloud-init-automated-replica)**

</details>

---

<a name="pattern-a-standalone-dns-forwarder"></a>
## PATTERN A: STANDALONE DNS FORWARDER
**Best For**: Most home and enterprise networks where an existing router or firewall handles DHCP.

**Architecture**: 
- Pi-hole only handles DNS (Port 53) and HTTP (Port 80).
- DHCP is disabled.
- The router's DHCP settings are configured to hand out the Pi-hole host's IP address as the primary DNS server.

**Implementation**:
```bash
sudo snap install pihole-by-rajannpatel
sudo snap connect pihole-by-rajannpatel:network-bind
# DHCP is disabled by default in FTL v6.
sudo snap start --enable pihole-by-rajannpatel.pihole-ftl-by-rajannpatel.pihole-ftl
```

<a name="pattern-b-edge-dhcp-server"></a>
## PATTERN B: EDGE DHCP SERVER
**Best For**: Flat networks where the router cannot assign custom DNS servers, or where granular per-client statistics are required.

**Architecture**:
- Pi-hole handles both DNS (Port 53) and DHCP (Ports 67/546).
- The existing router's DHCP server MUST be disabled to prevent subnet overlap.
- The snap requires elevated plugs to broadcast DHCP packets.

**Implementation**:
```bash
sudo snap install pihole-by-rajannpatel
# Elevate permissions for DHCP broadcasting
sudo snap connect pihole-by-rajannpatel:network-bind
sudo snap connect pihole-by-rajannpatel:network-control
sudo snap connect pihole-by-rajannpatel:firewall-control

# Start the daemon
sudo snap start --enable pihole-by-rajannpatel.pihole-ftl-by-rajannpatel.pihole-ftl

# Enable DHCP natively via snap set
sudo snap set pihole ftl.dhcp.active=true
sudo snap set pihole ftl.dhcp.ipv4.active=true
sudo snap set pihole ftl.dhcp.ipv4.range.start="192.168.1.100"
sudo snap set pihole ftl.dhcp.ipv4.range.end="192.168.1.200"
sudo snap set pihole ftl.dhcp.ipv4.router="192.168.1.1"
```

<a name="pattern-c-cloud-init-automated-replica"></a>
## PATTERN C: CLOUD-INIT AUTOMATED REPLICA
**Best For**: High-availability enterprise setups deploying secondary/tertiary DNS nodes via Terraform, Ansible, or cloud-init.

**Architecture**:
- The snap is installed non-interactively.
- Configurations are piped directly into FTL.
- Web passwords are set without human intervention to avoid plaintext config exposure via `snapd`.

**Implementation (cloud-init snippet)**:
```yaml
#cloud-config
runcmd:
  - snap install pihole-by-rajannpatel
  - snap connect pihole-by-rajannpatel:network-bind
  - systemctl restart systemd-resolved # assuming stub listener dropped
  - snap start --enable pihole-by-rajannpatel.pihole-ftl-by-rajannpatel.pihole-ftl
  # Non-interactive password injection via stdin
  - echo "EnterpriseSecret123" | pihole setpassword
  # Non-interactive config sync
  - snap set pihole ftl.dns.upstreams="9.9.9.9,149.112.112.112"
  - snap set pihole ftl.dns.listeningMode="all"
```
