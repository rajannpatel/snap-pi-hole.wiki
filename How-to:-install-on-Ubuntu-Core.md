Install the Pi-hole snap on Ubuntu Core when the target device runs snaps exclusively and needs a strictly confined DNS appliance. Use cloud-init for repeatable provisioning, or build a custom Ubuntu Core image when the snap must be present on first boot. For a comparison with other runtime targets, see [Deployment environment comparison](./Reference:-deployment-environment-comparison).

Run device setup commands on the Ubuntu Core device. Run image-building commands on the Ubuntu build host.

<details>
<summary>&ensp;TABLE OF CONTENTS<br><sup>&emsp;&ensp;&thinsp;&thinsp;CLICK TO EXPAND</sup><br></summary>

- **[Free port 53](#free-port-53)**<br><sub>Disable the local DNS stub listener</sub><br>
- **[Install the snap](#install-the-snap)**<br><sub>Deploy Pi-hole and map the command alias</sub><br>
- **[Connect optional interfaces](#connect-optional-interfaces)**<br><sub>Grant feature-specific permissions</sub><br>
- **[Start and configure Pi-hole](#start-and-configure-pi-hole)**<br><sub>Enable FTL and set the web password</sub><br>
- **[Automate installation](#automate-installation)**<br><sub>Provision devices with cloud-init</sub><br>
- **[Build a custom Ubuntu Core image](#build-a-custom-ubuntu-core-image)**<br><sub>Include Pi-hole in a signed model</sub><br>

</details>

---

<a name="free-port-53"></a>

## Free port 53

Ubuntu Core runs `systemd-resolved`, which can bind the local DNS stub listener to port `53`. Disable the stub listener before starting Pi-hole.

> [!WARNING]
> Disabling the local stub resolver can temporarily break DNS on the device.
> Make this change from a session that can be recovered if name resolution
> stops.

Create a resolver drop-in:

```bash
sudo mkdir -p /etc/systemd/resolved.conf.d
printf '[Resolve]\nDNS=127.0.0.1\nDNSStubListener=no\n' | sudo tee /etc/systemd/resolved.conf.d/pihole.conf
sudo systemctl restart systemd-resolved
```

---

<a name="install-the-snap"></a>

## Install the snap

Install the package:

```bash
sudo snap install pihole-by-rajannpatel
```

Map the standard `pihole` command alias:

```bash
sudo snap alias pihole-by-rajannpatel.pihole pihole
```

Check connected interfaces:

```bash
snap connections pihole-by-rajannpatel
```

---

<a name="connect-optional-interfaces"></a>

## Connect optional interfaces

Connect only the interfaces needed by the device role.

For web console telemetry:

```bash
sudo snap connect pihole-by-rajannpatel:system-observe
sudo snap connect pihole-by-rajannpatel:hardware-observe
sudo snap connect pihole-by-rajannpatel:mount-observe
```

For DNSSEC time checks and process scheduling:

```bash
sudo snap connect pihole-by-rajannpatel:time-control
sudo snap connect pihole-by-rajannpatel:process-control
```

For DHCP server mode:

```bash
sudo snap connect pihole-by-rajannpatel:network-control
sudo snap connect pihole-by-rajannpatel:firewall-control
```

---

<a name="start-and-configure-pi-hole"></a>

## Start and configure Pi-hole

Enable the daemon and set the web administrator password:

```bash
sudo snap start --enable pihole-by-rajannpatel.pihole-ftl
sudo pihole setpassword
```

Open the web interface:

```text
http://<device-ip>/admin
```

---

<a name="automate-installation"></a>

## Automate installation

Use cloud-init for repeatable Ubuntu Core deployments on KVM, Multipass, or bare-metal devices. Follow the [Install using cloud-init](./How-to:-install-using-cloud-init) guide.

---

<a name="build-a-custom-ubuntu-core-image"></a>

## Build a custom Ubuntu Core image

Build a custom image when the deployment must boot with Pi-hole already included, when devices are air-gapped, or when a custom gadget snap must define default connections and settings.

1. Install the image-building tools on an Ubuntu host:

   ```bash
   sudo snap install --classic snapcraft
   sudo snap install --classic ubuntu-image
   ```

2. Sign in to Snapcraft:

   ```bash
   snapcraft login
   snapcraft whoami
   ```

3. Retrieve snap IDs for a production `signed` image:

   ```bash
   snap info pihole-by-rajannpatel | grep snap-id
   ```

4. Create `model.json`.

   Use `grade: "signed"` for production images that use asserted snaps from the Snap Store. Use `grade: "dangerous"` for local development images that include unasserted snaps.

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

   Generate a current timestamp with:

   ```bash
   date -Iseconds --utc
   ```

5. Register a signing key if one is not already registered:

   ```bash
   snapcraft register-key <key-name>
   ```

6. Sign the model assertion:

   ```bash
   cat model.json | snap sign -k <key-name> > pihole.model
   ```

7. Build the image:

   ```bash
   sudo ubuntu-image snap pihole.model
   ```

8. Flash the generated `.img` file to the target storage media with the imaging tool used for the device.
