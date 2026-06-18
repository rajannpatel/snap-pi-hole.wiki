[Ubuntu Core](https://ubuntu.com/core) is a transaction-based, minimal operating system designed for IoT and edge devices. It runs snaps exclusively, making it an excellent platform for deploying the strictly confined Pi-hole snap.

<details>
<summary>&ensp;TABLE OF CONTENTS<br><sup>&emsp;&ensp;&thinsp;&thinsp;CLICK TO EXPAND</sup><br></summary>

- **[Free up port 53](#free-up-port-53)**<br><sub>Resolve systemd-resolved conflicts</sub><br>
- **[Install and connect](#install-and-connect)**<br><sub>Deploy from snap store and grant interfaces</sub><br>
- **[Start and configure](#start-and-configure)**<br><sub>Initialize database and configure FTL</sub><br>
- **[Automated deployment](#automated-deployment)**<br><sub>Non-interactive installation flows</sub><br>
- **[Custom Ubuntu Core images](#custom-ubuntu-core-images)**<br><sub>Pre-configured and board-specific provisioning</sub><br>

</details>

---

<a name="free-up-port-53"></a>
## Free up port 53

Like standard Ubuntu installations, Ubuntu Core runs the local DNS stub resolver `systemd-resolved` by default, which binds to port 53. The stub resolver listener must be disabled to allow the Pi-hole snap to bind to port 53.

> [!WARNING]
> Disabling the local stub resolver can temporarily break DNS on the device. Make
> this change from a session you can recover, and verify another resolver path
> before deploying remotely.

Because Ubuntu Core features a read-only root filesystem, standard system configuration files cannot be modified directly. However, the `/etc` directory is writable and persistent. The stub resolver can be disabled by writing a configuration drop-in file:

```bash
sudo mkdir -p /etc/systemd/resolved.conf.d
printf '[Resolve]\nDNS=127.0.0.1\nDNSStubListener=no\n' | sudo tee /etc/systemd/resolved.conf.d/pihole.conf
sudo systemctl restart systemd-resolved
```

---

<a name="install-and-connect"></a>
## Install and connect

Install the snap package from the Snap Store:

```bash
sudo snap install pihole-by-rajannpatel
```

> [!IMPORTANT]
> **Command Aliases** Because the snap is currently published under the developer namespace `pihole-by-rajannpatel` rather than `pihole`, its commands are prefixed to prevent collisions. To use the standard `pihole` commands shown in this documentation, the aliases must be mapped manually after installation:
> ```bash
> sudo snap alias pihole-by-rajannpatel.pihole pihole
> ```

### Default networking interfaces
The following [interfaces](https://snapcraft.io/docs/supported-interfaces) are expected for normal DNS and dashboard operation. Store installs usually connect them automatically, but operators should verify the real state with [`snap connections`](https://snapcraft.io/docs/interface-management) `pihole-by-rajannpatel`, especially after local `--dangerous` installs or manual disconnections:
* **`network`**
 
   Allows Pi-hole to make outbound connections (e.g. forwarding queries to upstream DNS).
* **`network-bind`**
 
   Allows Pi-hole to bind to ports on physical interfaces to serve inbound DNS and Admin Console traffic.
* **`network-observe`**

   Allows diagnostic tools (like `pihole status` and `pihole snap-check`) to inspect local sockets and query routing parameters.

### Feature-specific interface connections
Connect additional host-reaching permissions only for the deployment features that require them:

---
#### Optional telemetry (Web Console status)
---

Connect these interfaces to allow the web administrator console to read and display host CPU load, RAM usage, and disk capacity metrics:
```bash
sudo snap connect pihole-by-rajannpatel:system-observe
sudo snap connect pihole-by-rajannpatel:hardware-observe
sudo snap connect pihole-by-rajannpatel:mount-observe
```

---
#### Optional system optimizations
---

* **`time-control`**
 
   Allows the embedded NTP client to sync the host clock (critical for verifying DNSSEC signature validity).
* **`process-control`**
 
   Allows FTL to elevate its query-resolving threads to real-time priority under high load.
```bash
sudo snap connect pihole-by-rajannpatel:time-control
sudo snap connect pihole-by-rajannpatel:process-control
```

---
#### Optional DHCP server features
---

Connect these interfaces to use Pi-hole as the local DHCP server to allocate IP leases:
```bash
sudo snap connect pihole-by-rajannpatel:network-control
sudo snap connect pihole-by-rajannpatel:firewall-control
```

---

<a name="start-and-configure"></a>
## Start and configure

Enable the daemon and set the web administration password:

```bash
sudo snap start --enable pihole-by-rajannpatel.pihole-ftl
sudo pihole setpassword
```

> [!NOTE]
> **Why does the snap daemon install in a disabled state?**
> The service is intentionally disabled on initial installation ([`install-mode: disable`](https://snapcraft.io/docs/services-and-daemons)) rather than starting automatically. This ensures:
> 1. **Port 53 Collision Prevention**: It prevents the daemon from crash-looping on hosts where `systemd-resolved` or another local resolver is already binding port 53.
> 2. **Sandbox Interface Configuration**: It allows the operator to configure manual interface connections (such as `system-observe` or `network-control`) before the daemon boots.
> 3. **Web Dashboard Security**: It allows the administrator to set the web admin password (`sudo pihole setpassword`) before the web server is exposed to the local network.

Finally, access the web dashboard at `http://<your-host-ip>/admin`.

---

<a name="automated-deployment"></a>
## Automated deployment

For automated deployments (such as provisioning an Ubuntu Core instance on KVM, [Multipass](https://multipass.run/), or bare-metal edge devices), all the above installation and configuration steps can be automated using [cloud-init](https://canonical.com/cloud-init). For details, refer to the [[Install using cloud-init|How-to:-install-using-cloud-init]] guide.

---

<a name="custom-ubuntu-core-images"></a>
## Custom Ubuntu Core images

While standard prebuilt Ubuntu Core images are sufficient for evaluation, local development, and basic deployments, certain production use cases require building a custom Ubuntu Core image using `ubuntu-image`. For a step-by-step tutorial, refer to the [Ubuntu Core tutorial on building your first image](https://documentation.ubuntu.com/core/tutorials/build-your-first-image/).

### Scenarios requiring custom images

You must build a custom Ubuntu Core image if a deployment falls into any of the following scenarios:

* **Air-gapped or offline deployments**

   Official prebuilt images must download the Pi-hole snap from the Snap Store over the network on initial boot. In air-gapped, offline, or factory-flashing environments, you need a custom image with the Pi-hole snap pre-installed on the boot media to ensure immediate out-of-the-box functionality.
* **Pre-configured connections and settings**

   Pi-hole relies on several manual interface connections (e.g. `system-observe`, `network-control`, and `firewall-control`) to handle diagnostics and DHCP services. Manually running `snap connect` commands on a fleet of devices is not scalable. Building a custom image with a custom gadget snap allows you to auto-connect these interfaces and define default configurations on boot.
* **Custom SBCs or industrial gateway hardware**

   Canonical only provides prebuilt images for standard x86_64 and reference Raspberry Pi hardware. If you are deploying Pi-hole on custom Single Board Computers (SBCs) or industrial IoT gateways (such as BeagleBone, Odroid, or proprietary hardware), you must compile a custom kernel and gadget snap, then build a custom image tailored to that hardware.

### Image build process

To build a custom Ubuntu Core image containing the Pi-hole snap, follow these steps:

1. **Install prerequisites**
   
   Install the required snap development tools on an Ubuntu host system:
   ```bash
   sudo snap install --classic snapcraft
   sudo snap install --classic ubuntu-image
   ```

2. **Create the model assertion**
   
   A model assertion is a signed JSON-like document defining the target architecture, base system (`core26`), essential system snaps (snapd, gadget, kernel), and any pre-installed application snaps. It is one type of snap [assertion](https://snapcraft.io/docs/explanation/security/assertions).
   
   Ubuntu Core enforces security constraints depending on the model `grade`:
   * **`signed`**
   
      The default production grade. No unasserted (unsigned) snaps or snaps not mentioned in the model can be used. Every snap fetched from the Snap Store must include its official `id` field.
   * **`dangerous`**
   
      The development grade. Relax constraints to allow local, unasserted snaps for custom development. The `id` fields can be omitted.
   
   To create the model definition:
   
   1. Retrieve the developer ID (required for `authority-id` and `brand-id`):
      ```bash
      snapcraft login
      snapcraft whoami
      ```
   2. Retrieve the official snap IDs for the target packages if building a production `signed` image:
      ```bash
      # Retrieve the snap ID (e.g. 2jrR40wTkMgV4rH1ixNcpRNYCINMDe6t for pihole-by-rajannpatel)
      snap info pihole-by-rajannpatel | grep snap-id
      ```
   3. Create a model definition file named `model.json`. The following template is configured for a production-ready `signed` build on a Raspberry Pi 4/5:
      ```json
      {
          "type": "model",
          "series": "16",
          "model": "pihole-ubuntu-core-26",
          "architecture": "arm64",
          "base": "core26",
          "grade": "signed",
          "authority-id": "<your-developer-id>",
          "brand-id": "<your-developer-id>",
          "snaps": [
              {
                  "name": "snapd",
                  "type": "snapd",
                  "default-channel": "latest/stable",
                  "id": "PMrrV4ml8uWuEUDBT8dSGnKUYbevVhc4"
              },
              {
                  "name": "core26",
                  "type": "base",
                  "default-channel": "latest/stable",
                  "id": "cUqM61hRuZAJYmIS898Ux66VY61gBbZf"
              },
              {
                  "name": "pi",
                  "type": "gadget",
                  "default-channel": "26/stable",
                  "id": "YbGa9O3dAXl88YLI6Y1bGG74pwBxZyKg"
              },
              {
                  "name": "pi-kernel",
                  "type": "kernel",
                  "default-channel": "26/stable",
                  "id": "jeIuP6tfFrvAdic8DMWqHmoaoukAPNbJ"
              },
              {
                  "name": "console-conf",
                  "type": "app",
                  "default-channel": "26/stable",
                  "id": "ASctKBEHzVt3f1pbZLoekCvcigRjtuqw"
              },
              {
                  "name": "pihole-by-rajannpatel",
                  "type": "app",
                  "default-channel": "latest/stable",
                  "id": "2jrR40wTkMgV4rH1ixNcpRNYCINMDe6t"
              }
          ],
          "timestamp": "2026-05-23T12:00:00+00:00"
      }
      ```
      *(Note: Generate the `timestamp` using `date -Iseconds --utc`. If building a local development image, change `grade` to `"dangerous"` and omit the `id` fields.)*

3. **Sign the model assertion**
   
   The model must be cryptographically signed by a registered developer key before it can be used to compile the image. [Brand accounts](https://snapcraft.io/docs/store-brand-accounts) manage the signing keys used for Ubuntu Core infrastructure:
   ```bash
   # Register a GPG key if one is not already registered
   snapcraft register-key <key-name>

   # Sign the model assertion
   cat model.json | snap sign -k <key-name> > pihole.model
   ```

4. **Compile the image**
   
   Run the `ubuntu-image` tool with the signed model assertion to compile a bootable disk image:
   ```bash
   sudo ubuntu-image snap pihole.model
   ```
   
   This generates a `.img` file (e.g. `pihole-ubuntu-core-26.img`), which you can flash directly onto the target storage media (SD card, eMMC, or SSD) using `dd` or flash tools like Raspberry Pi Imager.
