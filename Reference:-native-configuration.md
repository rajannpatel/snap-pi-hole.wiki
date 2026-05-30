

This page contains reference materials for configuring the [Pi-hole snap](https://snapcraft.io/pihole-by-rajannpatel) ecosystem.

<details>
<summary>&ensp;TABLE OF CONTENTS<br><sup>&emsp;&ensp;&thinsp;&thinsp;CLICK TO EXPAND</sup><br></summary>

- **[Native snap configuration](#native-snap-configuration)**<br><sub>Manage Pi-hole settings through snapctl</sub><br>
  - **[Common configuration keys](#common-configuration-keys)**<br><sub>List of settings you can get and set</sub><br>
- **[Automated updates](#automated-updates)**<br><sub>Gravity sync configuration</sub><br>

</details>

---

<a name="native-snap-configuration"></a>
## Native snap configuration

The Pi-hole [snap](https://snapcraft.io/store) acts as a transparent configuration proxy for the underlying `pihole-FTL` daemon. You can manage **any** configuration key available in upstream Pi-hole natively using `snap set` by prefixing the key with `ftl.`.

The snap's `configure` hook dynamically translates `snap set` keys into FTL's configuration syntax (`/var/snap/pihole-by-rajannpatel/current/etc/pihole/pihole.toml`) and delegates all validation to the daemon itself. If the daemon is running when a setting is updated, the hook automatically restarts it.

<a name="common-configuration-keys"></a>
### Common configuration keys

Below is a reference table of the most common configuration parameters you can get and set. Note that any setting supported by upstream Pi-hole's `pihole.toml` can be set using the `ftl.` prefix.

| Configuration Key | Type | Default Value | Description / Examples |
| :--- | :--- | :--- | :--- |
| `ftl.webserver.port` | Integer | `80` | Port for the web administration console.<br>Example: `sudo snap set pihole-by-rajannpatel ftl.webserver.port=8080` |
| `ftl.dns.upstreams` | String | `8.8.8.8, 8.8.4.4` | Comma-separated list of upstream DNS servers.<br>Example: `sudo snap set pihole-by-rajannpatel ftl.dns.upstreams="1.1.1.1,1.0.0.1"` |
| `ftl.dns.listeningMode` | String | `local` | Interface listening mode (`local`, `single`, `all`, `bind`).<br>Example: `sudo snap set pihole-by-rajannpatel ftl.dns.listeningMode=all` |
| `ftl.dns.port` | Integer | `53` | Port FTL binds to for DNS query resolution.<br>Example: `sudo snap set pihole-by-rajannpatel ftl.dns.port=5353` |
| `ftl.dns.blockingMode` | String | `NULL` | Ad-blocking resolution mode (`NULL`, `NXDOMAIN`, `IP-NODATA-AAAA`, `IP`).<br>Example: `sudo snap set pihole-by-rajannpatel ftl.dns.blockingMode=NXDOMAIN` |
| `ftl.dns.queryLogging` | Boolean | `true` | Toggle to enable/disable DNS query logging (`true`/`false`).<br>Example: `sudo snap set pihole-by-rajannpatel ftl.dns.queryLogging=false` |
| `timer.gravity-sync.schedule` | String | `sun,03:00~05:00` | Schedule for automated gravity database updates.<br>Example: `sudo snap set pihole-by-rajannpatel timer.gravity-sync.schedule="mon,02:00"` |

<a name="examples"></a>
### Examples (snap set)

To set the web server port to 8123 (maps to `webserver.port` in FTL):
```bash
sudo snap set pihole-by-rajannpatel ftl.webserver.port=8123
```

To configure multiple upstream DNS servers, including IPv4 and IPv6 (maps to `dns.upstreams` in FTL):
```bash
sudo snap set pihole-by-rajannpatel ftl.dns.upstreams="8.8.8.8,1.1.1.1,2001:4860:4860::8888,2001:4860:4860::8844"
```

To configure DNS interface binding behavior (maps to `dns.listeningMode` in FTL):
```bash
sudo snap set pihole-by-rajannpatel ftl.dns.listeningMode=all
```

For a comprehensive list of all available configuration keys, consult the [upstream Pi-hole configuration documentation](https://docs.pi-hole.net/ftldns/configfile/).

---

<a name="retrieving-configuration"></a>
### Retrieving configuration (snap get)

You can inspect the active snap configuration parameters at any time using `snap get`.

* **View all custom configurations**
  
   Inspect the entire configuration database for the snap:
   ```bash
   sudo snap get pihole-by-rajannpatel
   ```

* **Inspect the FTL settings namespace**
  
   Inspect only the configurations applied to `pihole-FTL`:
   ```bash
   sudo snap get pihole-by-rajannpatel ftl
   ```

* **View a specific configuration key**
  
   Inspect the value of a single configuration property:
   ```bash
   sudo snap get pihole-by-rajannpatel ftl.webserver.port
   ```

* **Inspect the gravity update schedule**
  
   Inspect the cron-equivalent automated gravity update schedule:
   ```bash
   sudo snap get pihole-by-rajannpatel timer.gravity-sync.schedule
   ```

<a name="validation"></a>
### Validation

Because the snap leverages `pihole-FTL --config` internally to apply these settings, FTL will strictly validate your inputs. By delegating directly to upstream FTL, the snap enforces a rigid validation contract:

- **Type Enforcement**

   If you attempt to set an invalid data type (e.g., passing a string to an integer field like `ftl.dns.port="abc"`), FTL will reject it with a non-zero exit code. The snap hook will see this failure and gracefully abort the `snap set` transaction before any changes are committed.
- **Bounds and Logic Checking**

   Invalid transitions are actively blocked. For example, setting `ftl.dns.port=-1` will be rejected by FTL because its internal schema strictly bounds the port between `1` and `65535`.

<a name="state-synchronization"></a>
### State synchronization (bidirectional)

The absolute source-of-truth for the running daemon is the configuration file itself (`/var/snap/pihole-by-rajannpatel/current/etc/pihole/pihole.toml`).

The configuration mechanism supports **bidirectional synchronization**. Settings set via `snap set` are automatically written to `pihole.toml`. Conversely, if you modify settings directly in `pihole.toml` or via the Pi-hole Web Admin interface, those updates are automatically synchronized back to the snap's `snapctl` property store (which can be read using `snap get`) during service startup and snap upgrades.

This eliminates conflict reconciliation issues and makes it safe to manage your configuration through either the command line (`snap set`), the Web Admin UI, or direct file editing.

<a name="defaults-and-schema"></a>
### Defaults and schema (versioning and migration)

To ensure enterprise-grade configuration governance and long-term operational stability, the Pi-hole snap does not attempt to replicate or hardcode the configuration schema. Instead, it relies on the machine-readable schema embedded directly inside the `pihole-FTL` C binary, supplemented by snap-level hooks.

When the snap is first installed, it seeds an empty `pihole.toml` file. Upon starting, the daemon detects the empty file and populates it with its own internal, version-controlled safe defaults. 

This architecture guarantees safe backward compatibility and automated schema migration during snap refreshes:
- **Snap-Level Key Migration**
   
   The snap's `configure` hook automatically detects and translates deprecated or renamed snap-specific keys (e.g. `dns.dnssec` -> `dns.dnssec_enabled`) inside `snapctl` before applying them to the daemon.
- **FTL-Level Schema Management**
   
   If a background snap update pulls in a new upstream release of FTL containing new configuration keys, FTL will automatically read the older TOML file, safely inject the new keys with their default values, and rewrite the file.
- **Deprecated Keys**
   
   If older keys are deprecated, FTL handles translating or removing them natively without breaking the daemon.

---

<a name="automated-updates"></a>
## Automated updates

In a traditional Pi-hole installation, the gravity database is updated weekly via a cron job. The snap mimics this behavior natively using a snapd timer service (`gravity-sync`).

By default, the snap automatically updates gravity every Sunday between 3:00 AM and 5:00 AM. 

You can completely customize this schedule natively through snapd using `snap set`. For example, to change the update schedule to Mondays at 2:00 AM:
```bash
sudo snap set pihole-by-rajannpatel timer.gravity-sync.schedule="mon,02:00"
```
