Use one of the supported deployment patterns below to install the Pi-hole snap in a predictable network role. Choose the pattern before installing the snap so that port usage, DHCP responsibility, and interface connections are clear. For environment-level tradeoffs, see [Deployment environment comparison](./Reference:-deployment-environment-comparison).

Run the snap commands in this guide on the target Pi-hole host.

<details>
<summary>&ensp;TABLE OF CONTENTS<br><sup>&emsp;&ensp;&thinsp;&thinsp;CLICK TO EXPAND</sup><br></summary>

- **[Deploy a standalone DNS forwarder](#deploy-a-standalone-dns-forwarder)**<br><sub>Use an existing router for DHCP</sub><br>
- **[Deploy an edge DHCP server](#deploy-an-edge-dhcp-server)**<br><sub>Serve DNS and DHCP from Pi-hole</sub><br>
- **[Deploy an automated replica](#deploy-an-automated-replica)**<br><sub>Provision Pi-hole with cloud-init</sub><br>

</details>

---

<a name="deploy-a-standalone-dns-forwarder"></a>

## Deploy a standalone DNS forwarder

Use this pattern when an existing router, firewall, or DHCP server already assigns IP addresses on the network. Pi-hole handles DNS on port `53` and the web interface on port `80`; DHCP remains disabled.

To deploy this pattern:

1. Install the snap:

   ```bash
   sudo snap install pihole-by-rajannpatel
   ```

2. Connect optional interfaces only when the deployment needs them:

   ```bash
   sudo snap connect pihole-by-rajannpatel:time-control
   sudo snap connect pihole-by-rajannpatel:process-control
   sudo snap connect pihole-by-rajannpatel:system-observe
   sudo snap connect pihole-by-rajannpatel:hardware-observe
   sudo snap connect pihole-by-rajannpatel:mount-observe
   ```

3. Enable and start the daemon:

   ```bash
   sudo snap start --enable pihole-by-rajannpatel.pihole-ftl
   ```

4. Configure the existing DHCP service to hand out the Pi-hole host IP address as the primary DNS server.

---

<a name="deploy-an-edge-dhcp-server"></a>

## Deploy an edge DHCP server

Use this pattern when the router cannot assign a custom DNS server, or when Pi-hole must provide per-client DHCP leases and statistics. Pi-hole handles DNS on port `53` and DHCP on ports `67` and `546`.

> [!WARNING]
> Run only one DHCP server per broadcast network. Disable the router DHCP
> service before enabling Pi-hole DHCP, otherwise clients can receive conflicting
> leases and lose network connectivity.

To deploy this pattern:

1. Install the snap:

   ```bash
   sudo snap install pihole-by-rajannpatel
   ```

2. Connect the DHCP interfaces:

   ```bash
   sudo snap connect pihole-by-rajannpatel:network-control
   sudo snap connect pihole-by-rajannpatel:firewall-control
   ```

3. Enable and start the daemon:

   ```bash
   sudo snap start --enable pihole-by-rajannpatel.pihole-ftl
   ```

4. Enable DHCP and set the IPv4 lease range:

   ```bash
   sudo snap set pihole-by-rajannpatel \
       ftl.dhcp.active=true \
       ftl.dhcp.ipv4.active=true \
       ftl.dhcp.ipv4.range.start="192.168.1.100" \
       ftl.dhcp.ipv4.range.end="192.168.1.200" \
       ftl.dhcp.ipv4.router="192.168.1.1"
   ```

5. Verify that client devices receive leases from the Pi-hole host.

---

<a name="deploy-an-automated-replica"></a>

## Deploy an automated replica

Use this pattern for repeatable deployments on VMs, containers, public cloud instances, or Ubuntu Core devices. The cloud-init configuration installs the snap, configures the resolver, maps command aliases, and starts the daemon during first boot.

Follow the [Install using cloud-init](./How-to:-install-using-cloud-init) guide to deploy this pattern.
