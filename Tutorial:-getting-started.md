This tutorial guides you through installing the Pi-hole snap in a disposable Ubuntu LTS virtual machine with Multipass. You will install the snap, start the DNS service, open the web interface, verify basic DNS behavior, and remove the tutorial environment.

The tutorial is intended for learning and experimentation. For persistent or production deployments, see [Supported deployment patterns](./How-to:-supported-deployment-patterns).

Completing this tutorial should take approximately 20 minutes.

<details>
<summary>&ensp;TABLE OF CONTENTS<br><sup>&emsp;&ensp;&thinsp;&thinsp;CLICK TO EXPAND</sup><br></summary>

- **[Prepare the host](#prepare-the-host)**<br><sub>Install Multipass and create a test VM</sub><br>
- **[Install Pi-hole](#install-pi-hole)**<br><sub>Install the snap and command alias</sub><br>
- **[Free the DNS port](#free-the-dns-port)**<br><sub>Disable the local resolver stub inside the VM</sub><br>
- **[Start Pi-hole](#start-pi-hole)**<br><sub>Enable FTL and configure the web password</sub><br>
- **[Open the web interface](#open-the-web-interface)**<br><sub>Use the VM address in a browser</sub><br>
- **[Verify DNS resolution](#verify-dns-resolution)**<br><sub>Query Pi-hole from the VM</sub><br>
- **[Clean up](#clean-up)**<br><sub>Remove the tutorial VM</sub><br>
- **[Summary](#summary)**<br><sub>Review what the tutorial covered</sub><br>

</details>

---

<a name="prepare-the-host"></a>

## Prepare the host

This tutorial uses a Multipass VM so the Pi-hole installation does not change DNS behavior on the host workstation.

Before starting, make sure the host has:

- Multipass installed
- At least `2` CPUs available for the VM
- At least `2G` RAM available for the VM
- At least `8G` disk space available for the VM
- Internet access

On Linux, use a terminal on the Linux host to install Multipass if it is not already available:

```bash
sudo snap install multipass
```

On macOS or Windows, install Multipass using the [Multipass installation guide](https://documentation.ubuntu.com/multipass/stable/how-to-guides/install-multipass/). On Windows, run the Bash commands in this tutorial from Git Bash.

On the host, create the tutorial VM:

```bash
multipass launch lts --name pihole-tutorial --cpus 2 --memory 2G --disk 8G
```

On the host, get the VM address:

```bash
multipass info pihole-tutorial
```

Copy the IPv4 address from the output. This tutorial uses `<vm-ip>` as a placeholder for that address.

On the host, open a shell in the VM:

```bash
multipass shell pihole-tutorial
```

After this command, run the remaining installation commands inside the VM until the tutorial tells you to return to the host.

---

<a name="install-pi-hole"></a>

## Install Pi-hole

In the VM, install the Pi-hole snap:

```bash
sudo snap install pihole-by-rajannpatel
```

In the VM, map the standard `pihole` command alias:

```bash
sudo snap alias pihole-by-rajannpatel.pihole pihole
```

In the VM, check the snap services:

```bash
snap services pihole-by-rajannpatel
```

The `pihole-ftl` service is installed but not started yet. This prevents the service from starting before port `53` is available.

---

<a name="free-the-dns-port"></a>

## Free the DNS port

Pi-hole needs port `53` for DNS. Ubuntu LTS usually runs `systemd-resolved`, which can reserve that port through its local stub listener.

In the VM, disable the stub listener:

```bash
sudo mkdir -p /etc/systemd/resolved.conf.d
printf '[Resolve]\nDNS=127.0.0.1\nDNSStubListener=no\n' | sudo tee /etc/systemd/resolved.conf.d/pihole.conf
sudo systemctl restart systemd-resolved
```

In the VM, run the snap diagnostic check:

```bash
sudo pihole snap-check
```

If the diagnostic reports another process using port `53`, stop or reconfigure that process before continuing. In a fresh tutorial VM, the `systemd-resolved` change should be sufficient.

---

<a name="start-pi-hole"></a>

## Start Pi-hole

In the VM, enable and start the FTL daemon:

```bash
sudo snap start --enable pihole-by-rajannpatel.pihole-ftl
```

In the VM, set a temporary web administrator password:

```bash
sudo pihole setpassword
```

When prompted, enter a password for the tutorial environment.

In the VM, check the service state:

```bash
snap services pihole-by-rajannpatel
```

The `pihole-ftl` service should be active.

---

<a name="open-the-web-interface"></a>

## Open the web interface

In the VM, exit the VM shell and return to the host:

```bash
exit
```

Open the Pi-hole web interface in a browser:

```text
http://<vm-ip>/admin
```

Replace `<vm-ip>` with the IPv4 address from `multipass info pihole-tutorial`. Sign in with the password configured in the previous section.

The dashboard may take a short time to show query activity in a new environment.

---

<a name="verify-dns-resolution"></a>

## Verify DNS resolution

On the host, run a DNS lookup inside the VM:

```bash
multipass exec pihole-tutorial -- getent hosts example.com
```

The output should include one or more IP addresses for `example.com`.

On the host, run the Pi-hole diagnostic check inside the VM:

```bash
multipass exec pihole-tutorial -- sudo pihole snap-check
```

The check should report that the required DNS service is available.

---

<a name="clean-up"></a>

## Clean up

On the host, delete the tutorial VM when finished:

```bash
multipass delete --purge pihole-tutorial
```

This removes the VM and frees the disk space used by the tutorial environment.

---

<a name="summary"></a>

## Summary

In this tutorial, you installed the Pi-hole snap in a Multipass VM, freed port `53`, started the FTL daemon, opened the web interface, and verified basic DNS resolution.

Next, choose a deployment path:

- Use [Install on Linux](./How-to:-install-on-Linux) for a direct host installation.
- Use [Install on Ubuntu Core](./How-to:-install-on-Ubuntu-Core) for strict confinement with snap rollback capability.
- Use [Install using cloud-init](./How-to:-install-using-cloud-init) for repeatable provisioning.
- Use [Configure DHCP](./How-to:-configure-DHCP) if Pi-hole should assign IP leases.
