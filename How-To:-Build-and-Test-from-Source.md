
If you wish to contribute to this packaging repository, or if you want to build the snap locally yourself, follow these steps.
<details>
<summary>&ensp;TABLE OF CONTENTS<br><sup>&emsp;&ensp;&thinsp;&thinsp;CLICK TO EXPAND</sup><br></summary>

- **[PREREQUISITES](#prerequisites)**
- **[RUNNING THE TEST SUITE](#running-the-test-suite)**
- **[COMPILING THE SNAP](#compiling-the-snap)**
- **[LOCAL END-TO-END SMOKE TEST](#local-end-to-end-smoke-test)**
- **[TESTING IN AN LXC CONTAINER](#testing-in-an-lxc-container)**

</details>

---


<a name="prerequisites"></a>
## Prerequisites

You must have the `snapcraft` packaging tool installed:
```bash
sudo snap install snapcraft --classic
```

To run the unit tests locally, you also need `bats` and `shellcheck`:
```bash
sudo apt update
sudo apt install bats shellcheck
```

<a name="running-the-test-suite"></a>
## Running the test suite

Before building the full snap, it is highly recommended to run the linters and unit tests on the repository's launcher scripts.

1. **Lint the shell scripts:**
   ```bash
   shellcheck snap/local/launcher-ftl snap/local/launcher-pihole \
              snap/hooks/install snap/hooks/configure
   ```

2. **Run the BATS unit tests:**
   ```bash
   bats tests/unit/
   ```

<a name="compiling-the-snap"></a>
## Compiling the snap

Once the tests pass, you can invoke `snapcraft` to compile the snap package natively on your architecture.

```bash
snapcraft
```

This will produce a file matching `pihole-by-rajannpatel_<version>_<arch>.snap` in the current directory.

<a name="local-end-to-end-smoke-test"></a>
## Local end-to-end smoke test

You can manually perform the end-to-end smoke test that runs in the GitHub Actions CI pipeline:

```bash
# 1. Install the newly built snap natively:
sudo snap install --dangerous ./pihole-by-rajannpatel_*.snap

# 2. Connect the interfaces:
sudo snap connect pihole-by-rajannpatel:network-bind
sudo snap connect pihole-by-rajannpatel:system-observe
sudo snap connect pihole-by-rajannpatel:hardware-observe
sudo snap connect pihole-by-rajannpatel:mount-observe

# 3. Start the daemon:
sudo snap start --enable pihole-by-rajannpatel.pihole-ftl

# 4. Verify local resolution:
dig @127.0.0.1 example.com
```

If the `dig` command successfully resolves a name against the `127.0.0.1` interface, the snap's DNS stack has correctly bound to the port and is serving queries.

### Confinement verification

The CI pipeline aggressively enforces strict zero-tolerance for unexpected AppArmor denials. During the end-to-end smoke test, it actively scans `dmesg` to ensure that confinement does not silently break core functionality.

However, certain underlying utilities inherently probe for elevated capabilities that they do not strictly require for basic operation. The CI explicitly filters these benign, non-fatal requests to prevent false test failures:

- **`dac_read_search` and `dac_override`**

   Requested broadly by bash and common `coreutils` when scanning directories or reading files owned by `root`. The shell and utilities gracefully fall back to standard DAC permissions when denied.
- **`net_admin`**

   Requested by `ss` (socket statistics) during `pihole status`. `ss` tries to drop into `net_admin` to fetch deep kernel packet queues and process-level socket ownership. When denied, it successfully falls back to standard unprivileged polling which is sufficient for `pihole status` to verify that port 53 is bound.

<a name="testing-in-an-lxc-container"></a>
## Testing in an LXC container

Instead of installing a locally built snap directly on your host machine, you can test it safely inside an isolated LXC container. This isolates the installation and prevents port conflicts with your host machine.

### 1. Build the snap
```bash
snapcraft pack
```

### 2. Provision the container
Launch a fresh Ubuntu LTS container and wait for its internal `snapd` to seed:
```bash
lxc delete pihole-container --force
lxc launch ubuntu:lts pihole-container
lxc exec pihole-container -- snap wait system seed
```

### 3. Install and expose ports
Push the newly built snap into the container, install it, and use LXC proxy devices to expose the container's web interface (ports 80 and 443) to the host machine `localhost`:
```bash
lxc file push pihole-by-rajannpatel_*.snap pihole-container/root/
lxc exec pihole-container -- snap install /root/pihole-by-rajannpatel_*.snap --dangerous

# If the LXD container needs to be accessible outside the host machine
lxc config device add pihole-container pihole-port-80-tcp proxy listen=tcp:0.0.0.0:80 connect=tcp:127.0.0.1:80
lxc config device add pihole-container pihole-port-443-tcp proxy listen=tcp:0.0.0.0:443 connect=tcp:127.0.0.1:443
lxc config device add pihole-container pihole-port-53-tcp proxy listen=tcp:0.0.0.0:53 connect=tcp:127.0.0.1:53
lxc config device add pihole-container pihole-port-53-udp proxy listen=udp:0.0.0.0:53 connect=udp:127.0.0.1:53
```

### 4. Resolve port 53 conflicts and start
Because the fresh `ubuntu:lts` container uses the `systemd-resolved` local DNS resolver service by default, disable its stub listener before starting Pi-hole, exactly as on a standard host:
```bash
# Disable the container's systemd-resolved stub listener
lxc exec pihole-container -- sudo mkdir -p /etc/systemd/resolved.conf.d
lxc exec pihole-container -- sh -c "printf '[Resolve]\nDNSStubListener=no\n' > /etc/systemd/resolved.conf.d/pihole.conf"
lxc exec pihole-container -- sudo systemctl restart systemd-resolved

# Connect the network-observe plug (required for 'pihole-by-rajannpatel.pihole status' to read sockets)
lxc exec pihole-container -- sudo snap connect pihole-by-rajannpatel:network-observe

# Start the Pi-hole daemon
lxc exec pihole-container -- sudo snap start --enable pihole-by-rajannpatel

# Find the IPv4 Address of pihole-container:
lxc list pihole-container -c 4 --format csv | awk '{print $1}'
```

Navigate to `http://<IPv4-of-pihole-container>/admin` in a web browser, or verify the daemon state inside the container using:
```bash
lxc exec pihole-container -- pihole-by-rajannpatel.pihole status
```
