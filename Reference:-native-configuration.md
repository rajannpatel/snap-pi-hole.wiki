This page contains reference materials for configuring the [Pi-hole snap](https://snapcraft.io/pihole-by-rajannpatel) ecosystem.

<details>
<summary>&ensp;TABLE OF CONTENTS<br><sup>&emsp;&ensp;&thinsp;&thinsp;CLICK TO EXPAND</sup><br></summary>

- **[Native snap configuration](#native-snap-configuration)**<br><sub>Manage Pi-hole settings through snapctl</sub><br>
  - **[Configuration reference](#configuration-reference)**<br><sub>Reference lists of all FTL settings</sub><br>
    - **[DNS settings](#dns-settings)**<br><sub>Settings for DNS servers, resolution, and caching</sub><br>
    - **[DHCP settings](#dhcp-settings)**<br><sub>Settings for built-in DHCP server</sub><br>
    - **[NTP settings](#ntp-settings)**<br><sub>Settings for NTP time server</sub><br>
    - **[Resolver settings](#resolver-settings)**<br><sub>Settings for resolver client behavior</sub><br>
    - **[Database settings](#database-settings)**<br><sub>Settings for database paths and log retention</sub><br>
    - **[Web server settings](#web-server-settings)**<br><sub>Settings for CivetWeb and API configuration</sub><br>
    - **[File path settings](#file-path-settings)**<br><sub>Settings for log and database file locations</sub><br>
    - **[Miscellaneous settings](#miscellaneous-settings)**<br><sub>Miscellaneous parameters</sub><br>
    - **[Debugging settings](#debugging-settings)**<br><sub>Granular debugging selectors</sub><br>
  - **[Examples (snap set)](#examples-snap-set)**<br><sub>Common configuration patterns</sub><br>
  - **[Retrieving configuration (snap get)](#retrieving-configuration-snap-get)**<br><sub>Command syntax for inspecting settings</sub><br>
  - **[Validation](#validation)**<br><sub>Constraints and safety validations</sub><br>
  - **[State synchronization (bidirectional)](#state-synchronization-bidirectional)**<br><sub>Config file and snap database parity</sub><br>
  - **[Defaults and schema (versioning and migration)](#defaults-and-schema-versioning-and-migration)**<br><sub>How updates and migrations are handled</sub><br>
- **[Automated updates](#automated-updates)**<br><sub>Gravity database synchronizations</sub><br>

</details>

---

<a name="native-snap-configuration"></a>
## Native snap configuration

The Pi-hole [snap](https://snapcraft.io/store) acts as a transparent configuration proxy for the underlying `pihole-FTL` daemon. You can manage **any** configuration key available in upstream Pi-hole natively using `snap set` by prefixing the key with `ftl.`.

The snap's `configure` hook dynamically translates `snap set` keys into FTL's configuration syntax (`/var/snap/pihole-by-rajannpatel/current/etc/pihole/pihole.toml`) and delegates all validation to the daemon itself. If the daemon is running when a setting is updated, the hook automatically restarts it.

<a name="configuration-reference"></a>
### Configuration reference

> [!NOTE]
> You can get and set **any** configuration key listed below using standard snap commands.
>
> **Command Template**:
> - **Set**: `sudo snap set pihole-by-rajannpatel <key>=<value>`
> - **Get**: `sudo snap get pihole-by-rajannpatel <key>`
>
> For example, to configure the DHCP start IP address (`ftl.dhcp.start`):
> - **Set**: `sudo snap set pihole-by-rajannpatel ftl.dhcp.start="192.168.1.100"`
> - **Get**: `sudo snap get pihole-by-rajannpatel ftl.dhcp.start` (Output: `"192.168.1.100"`)

Below is the complete reference of all configuration parameters available under the `ftl.` namespace, categorized by their sub-system.

<!-- vale off -->

<a name="dns-settings"></a>
#### DNS settings

Settings governing the DNS resolution, upstream forwarders, cache policies, and blocking rules.

##### `ftl.dns.CNAMEdeepInspect`

**Type**: Boolean

**Default**: `true`

**Description**: Use this option to control deep CNAME inspection. Disabling it might be beneficial for very low-end devices

**Set Command**:
```bash
sudo snap set pihole-by-rajannpatel ftl.dns.CNAMEdeepInspect=false
```

**Get Command**:
```bash
sudo snap get pihole-by-rajannpatel ftl.dns.CNAMEdeepInspect
```

**Expected Output**:
```text
false
```

---

##### `ftl.dns.EDNS0ECS`

**Type**: Boolean

**Default**: `true`

**Description**: Should we overwrite the query source when client information is provided through EDNS0 client subnet (ECS) information? This allows Pi-hole to obtain client IPs even if they are hidden behind the NAT of a router. This feature has been requested and discussed on Discourse where further information how to use it can be found: https://discourse.pi-hole.net/t/support-for-add-subnet-option-from-dnsmasq-ecs-edns0-client-subnet/35940

**Set Command**:
```bash
sudo snap set pihole-by-rajannpatel ftl.dns.EDNS0ECS=false
```

**Get Command**:
```bash
sudo snap get pihole-by-rajannpatel ftl.dns.EDNS0ECS
```

**Expected Output**:
```text
false
```

---

##### `ftl.dns.analyzeOnlyAandAAAA`

**Type**: Boolean

**Default**: `false`

**Description**: Should FTL analyze *only* A and AAAA queries?

**Set Command**:
```bash
sudo snap set pihole-by-rajannpatel ftl.dns.analyzeOnlyAandAAAA=true
```

**Get Command**:
```bash
sudo snap get pihole-by-rajannpatel ftl.dns.analyzeOnlyAandAAAA
```

**Expected Output**:
```text
true
```

---

##### `ftl.dns.blockESNI`

**Type**: Boolean

**Default**: `true`

**Description**: Should _esni. subdomains of blocked domains also be blocked by default? Encrypted Server Name Indication (ESNI) is certainly a good step into the right direction to enhance privacy on the web. It prevents on-path observers, including ISPs, coffee shop owners and firewalls, from intercepting the TLS Server Name Indication (SNI) extension by encrypting it. This prevents the SNI from being used to determine which websites users are visiting. ESNI will obviously cause issues for pixelserv-tls which will be unable to generate matching certificates on-the-fly when it cannot read the SNI. According to the IETF draft (link above), we can easily restore pixelserv-tls's operation by replying NXDOMAIN to _esni. subdomains of blocked domains as this mimics a "not configured for this domain" behavior. ESNI is mostly obsolete. It was previously rolled out by Cloudflare and Firefox, but they, as well as almost every client and server, are now using Encrypted Client Hello (ECH) instead of ESNI. ECH is served via the HTTPS record on the same RRname, so it will automatically be blocked.

**Set Command**:
```bash
sudo snap set pihole-by-rajannpatel ftl.dns.blockESNI=false
```

**Get Command**:
```bash
sudo snap get pihole-by-rajannpatel ftl.dns.blockESNI
```

**Expected Output**:
```text
false
```

---

##### `ftl.dns.blockTTL`

**Type**: Unsigned integer

**Default**: `2`

**Description**: FTL's internal TTL to be handed out for blocked queries in seconds. This settings allows users to select a value different from the dnsmasq config option local-ttl. This is useful in context of locally used hostnames that are known to stay constant over long times (printers, etc.). Note that large values may render whitelisting ineffective due to client-side caching of blocked queries.

**Set Command**:
```bash
sudo snap set pihole-by-rajannpatel ftl.dns.blockTTL=5
```

**Get Command**:
```bash
sudo snap get pihole-by-rajannpatel ftl.dns.blockTTL
```

**Expected Output**:
```text
5
```

---

##### `ftl.dns.blocking.active`

**Type**: Boolean

**Default**: `true`

**Description**: Should FTL block queries?

**Set Command**:
```bash
sudo snap set pihole-by-rajannpatel ftl.dns.blocking.active=false
```

**Get Command**:
```bash
sudo snap get pihole-by-rajannpatel ftl.dns.blocking.active
```

**Expected Output**:
```text
false
```

---

##### `ftl.dns.blocking.edns`

**Type**: enum (string)

**Default**: `EDNS_MODE_TEXT`

**Description**: Should FTL enrich blocked replies with EDNS0 information?

**Set Command**:
```bash
sudo snap set pihole-by-rajannpatel ftl.dns.blocking.edns=NONE
```

**Get Command**:
```bash
sudo snap get pihole-by-rajannpatel ftl.dns.blocking.edns
```

**Expected Output**:
```text
NONE
```

---

##### `ftl.dns.blocking.mode`

**Type**: enum (string)

**Default**: `NULL`

**Description**: How should FTL reply to blocked queries?

**Set Command**:
```bash
sudo snap set pihole-by-rajannpatel ftl.dns.blocking.mode=NXDOMAIN
```

**Get Command**:
```bash
sudo snap get pihole-by-rajannpatel ftl.dns.blocking.mode
```

**Expected Output**:
```text
NXDOMAIN
```

---

##### `ftl.dns.bogusPriv`

**Type**: Boolean

**Default**: `true`

**Description**: Should all reverse lookups for private IP ranges (i.e., 192.168.x.y, etc) which are not found in /etc/hosts or the DHCP leases file be answered with "no such domain" rather than being forwarded upstream?

**Set Command**:
```bash
sudo snap set pihole-by-rajannpatel ftl.dns.bogusPriv=false
```

**Get Command**:
```bash
sudo snap get pihole-by-rajannpatel ftl.dns.bogusPriv
```

**Expected Output**:
```text
false
```

---

##### `ftl.dns.cache.optimizer`

**Type**: Integer

**Default**: `3600`

**Description**: Query cache optimizer: If a DNS name exists in the cache, but its time-to-live has expired only recently, the data will be used anyway (a refreshing from upstream is triggered). This can improve DNS query delays especially over unreliable Internet connections. This feature comes at the expense of possibly sometimes returning out-of-date data and less efficient cache utilization, since old data cannot be flushed when its TTL expires, so the cache becomes mostly least-recently-used. To mitigate issues caused by massively outdated DNS replies, the maximum overaging of cached records is limited. We strongly recommend staying below 86400 (1 day) with this option. Setting the TTL excess time to zero will serve stale cache data regardless how long it has expired. This is not recommended as it may lead to stale data being served for a long time. Setting this option to any negative value will disable this feature altogether.

**Set Command**:
```bash
sudo snap set pihole-by-rajannpatel ftl.dns.cache.optimizer=7200
```

**Get Command**:
```bash
sudo snap get pihole-by-rajannpatel ftl.dns.cache.optimizer
```

**Expected Output**:
```text
7200
```

---

##### `ftl.dns.cache.rrtype`

**Type**: String

**Default**: "ANY"

**Description**: This is dnsmasq's --cache-rr option, which allows you to define which DNS record types should be cached by PiHole. This option can take a comma-separated list of RR-types as input. The default value ANY caches all record types.

**Set Command**:
```bash
sudo snap set pihole-by-rajannpatel ftl.dns.cache.rrtype="custom_value"
```

**Get Command**:
```bash
sudo snap get pihole-by-rajannpatel ftl.dns.cache.rrtype
```

**Expected Output**:
```text
"custom_value"
```

---

##### `ftl.dns.cache.size`

**Type**: Unsigned integer

**Default**: `10000`

**Description**: Cache size of the DNS server. Note that expiring cache entries naturally make room for new insertions over time. Setting this number too high will have an adverse effect as not only more space is needed, but also lookup speed gets degraded in the 10,000+ range. dnsmasq may issue a warning when you go beyond 10,000+ cache entries.

**Set Command**:
```bash
sudo snap set pihole-by-rajannpatel ftl.dns.cache.size=15000
```

**Get Command**:
```bash
sudo snap get pihole-by-rajannpatel ftl.dns.cache.size
```

**Expected Output**:
```text
15000
```

---

##### `ftl.dns.cache.upstreamBlockedTTL`

**Type**: Unsigned integer

**Default**: `86400`

**Description**: This setting allows you to specify the TTL used for queries blocked upstream. Once the TTL expires, the query will be forwarded to the upstream server again to check if the block is still valid. Defaults to caching for one day (86400 seconds). Setting this value to zero disables caching of queries blocked upstream.

**Set Command**:
```bash
sudo snap set pihole-by-rajannpatel ftl.dns.cache.upstreamBlockedTTL=43200
```

**Get Command**:
```bash
sudo snap get pihole-by-rajannpatel ftl.dns.cache.upstreamBlockedTTL
```

**Expected Output**:
```text
43200
```

---

##### `ftl.dns.cnameRecords`

**Type**: String array

**Default**: `[]`

**Description**: List of CNAME records which indicate that <cname> is really <target>. If the <TTL> is given, it overwrites the value of local-ttl

**Set Command**:
```bash
sudo snap set pihole-by-rajannpatel ftl.dns.cnameRecords="alias.lan,host.lan"
```

**Get Command**:
```bash
sudo snap get pihole-by-rajannpatel ftl.dns.cnameRecords
```

**Expected Output**:
```text
[ "alias.lan,host.lan" ]
```

---

##### `ftl.dns.dnssec`

**Type**: Boolean

**Default**: `false`

**Description**: Validate DNS replies using DNSSEC?

**Set Command**:
```bash
sudo snap set pihole-by-rajannpatel ftl.dns.dnssec=true
```

**Get Command**:
```bash
sudo snap get pihole-by-rajannpatel ftl.dns.dnssec
```

**Expected Output**:
```text
true
```

---

##### `ftl.dns.domain.local`

**Type**: Boolean

**Default**: `true`

**Description**: If set, the domain configured by dns.domain.name is considered local and queries for this domain are never forwarded upstream unless a dns.revServer is configured for this domain. If unset, queries for this domain are forwarded upstream to (possibly public) server which is probably not what you want *unless* you have added extra configuration for this domain *or* your upstream servers are able to handle local domains (e.g., router).

**Set Command**:
```bash
sudo snap set pihole-by-rajannpatel ftl.dns.domain.local=false
```

**Get Command**:
```bash
sudo snap get pihole-by-rajannpatel ftl.dns.domain.local
```

**Expected Output**:
```text
false
```

---

##### `ftl.dns.domain.name`

**Type**: String

**Default**: "lan"

**Description**: The DNS domain used by your Pi-hole. This DNS domain is purely local. FTL may answer queries from its local cache and configuration but *never* forwards any requests upstream *unless* you have configured a dns.revServer exactly for this domain. In the latter case, all queries for this domain are sent exclusively to this server (including reverse lookups). For DHCP, this has two effects; firstly it causes the DHCP server to return the domain to any hosts which request it, and secondly it sets the domain which it is legal for DHCP-configured hosts to claim. The intention is to constrain hostnames so that an untrusted host on the LAN cannot advertise its name via DHCP as e.g. "google.com" and capture traffic not meant for it. If no domain suffix is specified, then any DHCP hostname with a domain part (ie with a period) will be disallowed and logged. If a domain is specified, then hostnames with a domain part are allowed, provided the domain part matches the suffix. In addition, when a suffix is set then hostnames without a domain part have the suffix added as an optional domain part. For instance, we can set domain=mylab.com and have a machine whose DHCP hostname is "laptop". The IP address for that machine is available both as "laptop" and "laptop.mylab.com". You can disable setting a domain by setting this option to an empty string.

**Set Command**:
```bash
sudo snap set pihole-by-rajannpatel ftl.dns.domain.name="home.arpa"
```

**Get Command**:
```bash
sudo snap get pihole-by-rajannpatel ftl.dns.domain.name
```

**Expected Output**:
```text
"home.arpa"
```

---

##### `ftl.dns.domainNeeded`

**Type**: Boolean

**Default**: `false`

**Description**: If set, queries for plain names, without dots or domain parts, are never forwarded to upstream nameservers

**Set Command**:
```bash
sudo snap set pihole-by-rajannpatel ftl.dns.domainNeeded=true
```

**Get Command**:
```bash
sudo snap get pihole-by-rajannpatel ftl.dns.domainNeeded
```

**Expected Output**:
```text
true
```

---

##### `ftl.dns.expandHosts`

**Type**: Boolean

**Default**: `false`

**Description**: If set, the domain is added to simple names (without a period) in /etc/hosts in the same way as for DHCP-derived names

**Set Command**:
```bash
sudo snap set pihole-by-rajannpatel ftl.dns.expandHosts=true
```

**Get Command**:
```bash
sudo snap get pihole-by-rajannpatel ftl.dns.expandHosts
```

**Expected Output**:
```text
true
```

---

##### `ftl.dns.hostRecord`

**Type**: String

**Default**: ""

**Description**: Add an A, AAAA and PTR record to the DNS. This adds a singular name to the DNS with associated IPv4 (A) and IPv6 (AAAA) records Example: "laptop,laptop.lan,192.168.0.1,1234::100"

**Set Command**:
```bash
sudo snap set pihole-by-rajannpatel ftl.dns.hostRecord="custom.local=192.168.1.50"
```

**Get Command**:
```bash
sudo snap get pihole-by-rajannpatel ftl.dns.hostRecord
```

**Expected Output**:
```text
"custom.local=192.168.1.50"
```

---

##### `ftl.dns.hosts`

**Type**: String array

**Default**: `[]`

**Description**: Array of custom DNS records Example: [ "127.0.0.1 mylocal", "192.168.0.1 therouter" ]

**Set Command**:
```bash
sudo snap set pihole-by-rajannpatel ftl.dns.hosts="AA:BB:CC:DD:EE:FF,192.168.1.50,client"
```

**Get Command**:
```bash
sudo snap get pihole-by-rajannpatel ftl.dns.hosts
```

**Expected Output**:
```text
[ "AA:BB:CC:DD:EE:FF,192.168.1.50,client" ]
```

---

##### `ftl.dns.ignoreLocalhost`

**Type**: Boolean

**Default**: `false`

**Description**: Should FTL hide queries made by localhost?

**Set Command**:
```bash
sudo snap set pihole-by-rajannpatel ftl.dns.ignoreLocalhost=true
```

**Get Command**:
```bash
sudo snap get pihole-by-rajannpatel ftl.dns.ignoreLocalhost
```

**Expected Output**:
```text
true
```

---

##### `ftl.dns.interface`

**Type**: String

**Default**: ""

**Description**: Interface to use for DNS (see also dns.listeningMode) and DHCP (if enabled). Leave empty for auto-detection.

**Set Command**:
```bash
sudo snap set pihole-by-rajannpatel ftl.dns.interface="eth0"
```

**Get Command**:
```bash
sudo snap get pihole-by-rajannpatel ftl.dns.interface
```

**Expected Output**:
```text
"eth0"
```

---

##### `ftl.dns.listeningMode`

**Type**: enum (string)

**Default**: `LISTEN_LOCAL`

**Description**: Pi-hole interface listening modes

**Set Command**:
```bash
sudo snap set pihole-by-rajannpatel ftl.dns.listeningMode=ALL
```

**Get Command**:
```bash
sudo snap get pihole-by-rajannpatel ftl.dns.listeningMode
```

**Expected Output**:
```text
ALL
```

---

##### `ftl.dns.localise`

**Type**: Boolean

**Default**: `true`

**Description**: Enable/Disable the localise-queries option of dnsmasq. When this setting is disabled dnsmasq will return all possible values for local DNS Records. Enabled by default

**Set Command**:
```bash
sudo snap set pihole-by-rajannpatel ftl.dns.localise=false
```

**Get Command**:
```bash
sudo snap get pihole-by-rajannpatel ftl.dns.localise
```

**Expected Output**:
```text
false
```

---

##### `ftl.dns.piholePTR`

**Type**: enum (string)

**Default**: `PIHOLE`

**Description**: Controls whether and how FTL will reply with for address for which a local interface exists. Changing this setting causes FTL to restart.

**Set Command**:
```bash
sudo snap set pihole-by-rajannpatel ftl.dns.piholePTR=HOSTNAME
```

**Get Command**:
```bash
sudo snap get pihole-by-rajannpatel ftl.dns.piholePTR
```

**Expected Output**:
```text
HOSTNAME
```

---

##### `ftl.dns.port`

**Type**: Unsigned integer (16 bit)

**Default**: `53u`

**Description**: Port used by the DNS server

**Set Command**:
```bash
sudo snap set pihole-by-rajannpatel ftl.dns.port=5353
```

**Get Command**:
```bash
sudo snap get pihole-by-rajannpatel ftl.dns.port
```

**Expected Output**:
```text
5353
```

---

##### `ftl.dns.queryLogging`

**Type**: Boolean

**Default**: `true`

**Description**: Log DNS queries and replies to pihole.log

**Set Command**:
```bash
sudo snap set pihole-by-rajannpatel ftl.dns.queryLogging=false
```

**Get Command**:
```bash
sudo snap get pihole-by-rajannpatel ftl.dns.queryLogging
```

**Expected Output**:
```text
false
```

---

##### `ftl.dns.rateLimit.count`

**Type**: Unsigned integer

**Default**: `1000`

**Description**: Rate-limited queries are answered with a REFUSED reply and not further processed by FTL. The default settings for FTL's rate-limiting are to permit no more than 1000 queries in 60 seconds. Both numbers can be customized independently. It is important to note that rate-limiting is happening on a per-client basis. Other clients can continue to use FTL while rate-limited clients are short-circuited at the same time. For this setting, both numbers, the maximum number of queries within a given time, and the length of the time interval (seconds) have to be specified. For instance, if you want to set a rate limit of 1 query per hour, the option should look like dns.rateLimit.count=1 and dns.rateLimit.interval=3600. The time interval is relative to when FTL has finished starting (start of the daemon + possible delay by DELAY_STARTUP) then it will advance in steps of the rate-limiting interval. If a client reaches the maximum number of queries it will be blocked until the end of the current interval. This will be logged to /var/log/pihole/FTL.log, e.g. Rate-limiting 10.0.1.39 for at least 44 seconds. If the client continues to send queries while being blocked already and this number of queries during the blocking exceeds the limit the client will continue to be blocked until the end of the next interval (FTL.log will contain lines like Still rate-limiting 10.0.1.39 as it made additional 5007 queries). As soon as the client requests less than the set limit, it will be unblocked (Ending rate-limitation of 10.0.1.39). Rate-limiting may be disabled altogether by setting both values to zero (this results in the same behavior as before FTL v5.7). How many queries are permitted...

**Set Command**:
```bash
sudo snap set pihole-by-rajannpatel ftl.dns.rateLimit.count=1001
```

**Get Command**:
```bash
sudo snap get pihole-by-rajannpatel ftl.dns.rateLimit.count
```

**Expected Output**:
```text
1001
```

---

##### `ftl.dns.rateLimit.interval`

**Type**: Unsigned integer

**Default**: `60`

**Description**: ... in the set interval before rate-limiting?

**Set Command**:
```bash
sudo snap set pihole-by-rajannpatel ftl.dns.rateLimit.interval=30
```

**Get Command**:
```bash
sudo snap get pihole-by-rajannpatel ftl.dns.rateLimit.interval
```

**Expected Output**:
```text
30
```

---

##### `ftl.dns.reply.blocking.IPv4`

**Type**: IPv4 address

**Default**: ""

**Description**: Custom IPv4 address for IP blocking mode

**Set Command**:
```bash
sudo snap set pihole-by-rajannpatel ftl.dns.reply.blocking.IPv4="192.168.1.2"
```

**Get Command**:
```bash
sudo snap get pihole-by-rajannpatel ftl.dns.reply.blocking.IPv4
```

**Expected Output**:
```text
"192.168.1.2"
```

---

##### `ftl.dns.reply.blocking.IPv6`

**Type**: IPv6 address

**Default**: ""

**Description**: Custom IPv6 address for IP blocking mode

**Set Command**:
```bash
sudo snap set pihole-by-rajannpatel ftl.dns.reply.blocking.IPv6="fe80::1"
```

**Get Command**:
```bash
sudo snap get pihole-by-rajannpatel ftl.dns.reply.blocking.IPv6
```

**Expected Output**:
```text
"fe80::1"
```

---

##### `ftl.dns.reply.blocking.force4`

**Type**: Boolean

**Default**: `false`

**Description**: Use a specific IPv4 address in IP blocking mode? By default, FTL determines the address of the interface a query arrived on and uses this address for replying to A queries with the most suitable address for the requesting client. This setting can be used to use a fixed, rather than the dynamically obtained, address when Pi-hole responds in the following cases: - IP blocking mode is used and this query is to be blocked - regular expressions with the ;reply=IP regex extension.

**Set Command**:
```bash
sudo snap set pihole-by-rajannpatel ftl.dns.reply.blocking.force4=true
```

**Get Command**:
```bash
sudo snap get pihole-by-rajannpatel ftl.dns.reply.blocking.force4
```

**Expected Output**:
```text
true
```

---

##### `ftl.dns.reply.blocking.force6`

**Type**: Boolean

**Default**: `false`

**Description**: Use a specific IPv6 address in IP blocking mode? See description for the IPv4 variant above for further details.

**Set Command**:
```bash
sudo snap set pihole-by-rajannpatel ftl.dns.reply.blocking.force6=true
```

**Get Command**:
```bash
sudo snap get pihole-by-rajannpatel ftl.dns.reply.blocking.force6
```

**Expected Output**:
```text
true
```

---

##### `ftl.dns.reply.host.IPv4`

**Type**: IPv4 address

**Default**: ""

**Description**: Custom IPv4 address for the Pi-hole host

**Set Command**:
```bash
sudo snap set pihole-by-rajannpatel ftl.dns.reply.host.IPv4="192.168.1.2"
```

**Get Command**:
```bash
sudo snap get pihole-by-rajannpatel ftl.dns.reply.host.IPv4
```

**Expected Output**:
```text
"192.168.1.2"
```

---

##### `ftl.dns.reply.host.IPv6`

**Type**: IPv6 address

**Default**: ""

**Description**: Custom IPv6 address for the Pi-hole host

**Set Command**:
```bash
sudo snap set pihole-by-rajannpatel ftl.dns.reply.host.IPv6="fe80::1"
```

**Get Command**:
```bash
sudo snap get pihole-by-rajannpatel ftl.dns.reply.host.IPv6
```

**Expected Output**:
```text
"fe80::1"
```

---

##### `ftl.dns.reply.host.force4`

**Type**: Boolean

**Default**: `false`

**Description**: Use a specific IPv4 address for the Pi-hole host? By default, FTL determines the address of the interface a query arrived on and uses this address for replying to A queries with the most suitable address for the requesting client. This setting can be used to use a fixed, rather than the dynamically obtained, address when Pi-hole responds to the following names: - "pi.hole" - "<the device's hostname>" - "pi.hole.<local domain>" - "<the device's hostname>.<local domain>"

**Set Command**:
```bash
sudo snap set pihole-by-rajannpatel ftl.dns.reply.host.force4=true
```

**Get Command**:
```bash
sudo snap get pihole-by-rajannpatel ftl.dns.reply.host.force4
```

**Expected Output**:
```text
true
```

---

##### `ftl.dns.reply.host.force6`

**Type**: Boolean

**Default**: `false`

**Description**: Use a specific IPv6 address for the Pi-hole host? See description for the IPv4 variant above for further details.

**Set Command**:
```bash
sudo snap set pihole-by-rajannpatel ftl.dns.reply.host.force6=true
```

**Get Command**:
```bash
sudo snap get pihole-by-rajannpatel ftl.dns.reply.host.force6
```

**Expected Output**:
```text
true
```

---

##### `ftl.dns.replyWhenBusy`

**Type**: enum (string)

**Default**: `ALLOW`

**Description**: How should FTL handle queries when the gravity database is not available?

**Set Command**:
```bash
sudo snap set pihole-by-rajannpatel ftl.dns.replyWhenBusy=BLOCK
```

**Get Command**:
```bash
sudo snap get pihole-by-rajannpatel ftl.dns.replyWhenBusy
```

**Expected Output**:
```text
BLOCK
```

---

##### `ftl.dns.revServers`

**Type**: String array

**Default**: `[]`

**Description**: Reverse server (formerly called "conditional forwarding") If not configured as your DHCP server, Pi-hole typically won't be able to determine the names of devices on your local network. As a result, tables such as Top Clients will only show IP addresses. One solution for this is to configure Pi-hole to forward these requests to your DHCP server (most likely your router), but only for devices on your home network. To configure this we will need to know the IP address of your DHCP server and which addresses belong to your local network. Example: [ "true,192.168.0.0/24,192.168.0.1,fritz.box" ]

**Set Command**:
```bash
sudo snap set pihole-by-rajannpatel ftl.dns.revServers="192.168.1.0/24,192.168.1.1"
```

**Get Command**:
```bash
sudo snap get pihole-by-rajannpatel ftl.dns.revServers
```

**Expected Output**:
```text
[ "192.168.1.0/24,192.168.1.1" ]
```

---

##### `ftl.dns.showDNSSEC`

**Type**: Boolean

**Default**: `true`

**Description**: Should FTL analyze and show internally generated DNSSEC queries?

**Set Command**:
```bash
sudo snap set pihole-by-rajannpatel ftl.dns.showDNSSEC=false
```

**Get Command**:
```bash
sudo snap get pihole-by-rajannpatel ftl.dns.showDNSSEC
```

**Expected Output**:
```text
false
```

---

##### `ftl.dns.specialDomains.designatedResolver`

**Type**: Boolean

**Default**: `true`

**Description**: Should Pi-hole always reply with NODATA to all queries to zone resolver.arpa to prevent devices from bypassing Pi-hole using Discovery of Designated Resolvers? This is based on recommendations at the end of RFC 9462, section 4.

**Set Command**:
```bash
sudo snap set pihole-by-rajannpatel ftl.dns.specialDomains.designatedResolver=false
```

**Get Command**:
```bash
sudo snap get pihole-by-rajannpatel ftl.dns.specialDomains.designatedResolver
```

**Expected Output**:
```text
false
```

---

##### `ftl.dns.specialDomains.iCloudPrivateRelay`

**Type**: Boolean

**Default**: `true`

**Description**: Should Pi-hole always reply with NXDOMAIN to A and AAAA queries of mask.icloud.com and mask-h2.icloud.com to disable Apple's iCloud Private Relay to prevent Apple devices from bypassing Pi-hole? This follows the recommendation on https://developer.apple.com/support/prepare-your-network-for-icloud-private-relay

**Set Command**:
```bash
sudo snap set pihole-by-rajannpatel ftl.dns.specialDomains.iCloudPrivateRelay=false
```

**Get Command**:
```bash
sudo snap get pihole-by-rajannpatel ftl.dns.specialDomains.iCloudPrivateRelay
```

**Expected Output**:
```text
false
```

---

##### `ftl.dns.specialDomains.mozillaCanary`

**Type**: Boolean

**Default**: `true`

**Description**: Should Pi-hole always reply with NXDOMAIN to A and AAAA queries of use-application-dns.net to disable Firefox automatic DNS-over-HTTP? This follows the recommendation on https://support.mozilla.org/en-US/kb/configuring-networks-disable-dns-over-https

**Set Command**:
```bash
sudo snap set pihole-by-rajannpatel ftl.dns.specialDomains.mozillaCanary=false
```

**Get Command**:
```bash
sudo snap get pihole-by-rajannpatel ftl.dns.specialDomains.mozillaCanary
```

**Expected Output**:
```text
false
```

---

##### `ftl.dns.upstreams`

**Type**: String array

**Default**: `[]`

**Description**: Upstream DNS Servers to be used by Pi-hole. If this is not set, Pi-hole will not resolve any non-local queries. Example: [ "8.8.8.8", "127.0.0.1#5335", "docker-resolver" ]

**Set Command**:
```bash
sudo snap set pihole-by-rajannpatel ftl.dns.upstreams="8.8.8.8,1.1.1.1"
```

**Get Command**:
```bash
sudo snap get pihole-by-rajannpatel ftl.dns.upstreams
```

**Expected Output**:
```text
[ "8.8.8.8", "1.1.1.1" ]
```

---

---

<a name="dhcp-settings"></a>
#### DHCP settings

Configuration parameters for FTL's built-in DHCP server.

##### `ftl.dhcp.active`

**Type**: Boolean

**Default**: `false`

**Description**: Is the embedded DHCP server enabled?

**Set Command**:
```bash
sudo snap set pihole-by-rajannpatel ftl.dhcp.active=true
```

**Get Command**:
```bash
sudo snap get pihole-by-rajannpatel ftl.dhcp.active
```

**Expected Output**:
```text
true
```

---

##### `ftl.dhcp.end`

**Type**: IPv4 address

**Default**: ""

**Description**: End address of the DHCP address pool Example: "192.168.0.250"

**Set Command**:
```bash
sudo snap set pihole-by-rajannpatel ftl.dhcp.end="192.168.1.200"
```

**Get Command**:
```bash
sudo snap get pihole-by-rajannpatel ftl.dhcp.end
```

**Expected Output**:
```text
"192.168.1.200"
```

---

##### `ftl.dhcp.hosts`

**Type**: String array

**Default**: `[]`

**Description**: Per host parameters for the DHCP server. This allows a machine with a particular hardware address to be always allocated the same hostname, IP address and lease time or to specify static DHCP leases Example: [ "00:20:e0:3b:13:af,192.168.0.123,laptop,24h", "00:20:e0:ab:cd:ef,192.168.0.124,desktop,24h"]

**Set Command**:
```bash
sudo snap set pihole-by-rajannpatel ftl.dhcp.hosts="AA:BB:CC:DD:EE:FF,192.168.1.50,client"
```

**Get Command**:
```bash
sudo snap get pihole-by-rajannpatel ftl.dhcp.hosts
```

**Expected Output**:
```text
[ "AA:BB:CC:DD:EE:FF,192.168.1.50,client" ]
```

---

##### `ftl.dhcp.ignoreUnknownClients`

**Type**: Boolean

**Default**: `false`

**Description**: Ignore unknown DHCP clients. If this option is set, Pi-hole ignores all clients which are not explicitly configured through dhcp.hosts. This can be useful to prevent unauthorized clients from getting an IP address from the DHCP server. It should be noted that this option is not a security feature, as clients can still assign themselves an IP address and use the network. It is merely a convenience feature to prevent unknown clients from getting a valid IP configuration assigned automatically. Note that you will need to configure new clients manually in dhcp.hosts before they can use the network when this feature is enabled.

**Set Command**:
```bash
sudo snap set pihole-by-rajannpatel ftl.dhcp.ignoreUnknownClients=true
```

**Get Command**:
```bash
sudo snap get pihole-by-rajannpatel ftl.dhcp.ignoreUnknownClients
```

**Expected Output**:
```text
true
```

---

##### `ftl.dhcp.ipv6`

**Type**: Boolean

**Default**: `false`

**Description**: Should Pi-hole make an attempt to also satisfy IPv6 address requests (be aware that IPv6 works a whole lot different than IPv4)

**Set Command**:
```bash
sudo snap set pihole-by-rajannpatel ftl.dhcp.ipv6=true
```

**Get Command**:
```bash
sudo snap get pihole-by-rajannpatel ftl.dhcp.ipv6
```

**Expected Output**:
```text
true
```

---

##### `ftl.dhcp.leaseTime`

**Type**: String

**Default**: ""

**Description**: If the lease time is given, then leases will be given for that length of time. If not given, the default lease time is one hour for IPv4 and one day for IPv6.

**Set Command**:
```bash
sudo snap set pihole-by-rajannpatel ftl.dhcp.leaseTime="12h"
```

**Get Command**:
```bash
sudo snap get pihole-by-rajannpatel ftl.dhcp.leaseTime
```

**Expected Output**:
```text
"12h"
```

---

##### `ftl.dhcp.logging`

**Type**: Boolean

**Default**: `false`

**Description**: Enable logging for DHCP. This will log all relevant DHCP-related activity, including, e.g., all the options sent to DHCP clients and the tags used to determine them (if any). This can be useful for debugging DHCP issues. The generated output is saved to the file specified by files.log.dnsmasq below.

**Set Command**:
```bash
sudo snap set pihole-by-rajannpatel ftl.dhcp.logging=true
```

**Get Command**:
```bash
sudo snap get pihole-by-rajannpatel ftl.dhcp.logging
```

**Expected Output**:
```text
true
```

---

##### `ftl.dhcp.multiDNS`

**Type**: Boolean

**Default**: `false`

**Description**: Advertise DNS server multiple times to clients. Some devices will add their own proprietary DNS servers to the list of DNS servers, which can cause issues with Pi-hole. This option will advertise the Pi-hole DNS server multiple times to clients, which should prevent this from happening.

**Set Command**:
```bash
sudo snap set pihole-by-rajannpatel ftl.dhcp.multiDNS=true
```

**Get Command**:
```bash
sudo snap get pihole-by-rajannpatel ftl.dhcp.multiDNS
```

**Expected Output**:
```text
true
```

---

##### `ftl.dhcp.netmask`

**Type**: IPv4 address

**Default**: ""

**Description**: The netmask used by your Pi-hole. For directly connected networks (i.e., networks on which the machine running Pi-hole has an interface) the netmask is optional and may be set to an empty string (""): it will then be determined from the interface configuration itself. For networks which receive DHCP service via a relay agent, we cannot determine the netmask itself, so it should explicitly be specified, otherwise Pi-hole guesses based on the class (A, B or C) of the network address. Example: "255.255.255.0"

**Set Command**:
```bash
sudo snap set pihole-by-rajannpatel ftl.dhcp.netmask="255.255.255.0"
```

**Get Command**:
```bash
sudo snap get pihole-by-rajannpatel ftl.dhcp.netmask
```

**Expected Output**:
```text
"255.255.255.0"
```

---

##### `ftl.dhcp.rapidCommit`

**Type**: Boolean

**Default**: `false`

**Description**: Enable DHCPv4 Rapid Commit Option specified in RFC 4039. Should only be enabled if either the server is the only server for the subnet to avoid conflicts

**Set Command**:
```bash
sudo snap set pihole-by-rajannpatel ftl.dhcp.rapidCommit=true
```

**Get Command**:
```bash
sudo snap get pihole-by-rajannpatel ftl.dhcp.rapidCommit
```

**Expected Output**:
```text
true
```

---

##### `ftl.dhcp.router`

**Type**: IPv4 address

**Default**: ""

**Description**: Address of the gateway to be used (typically the address of your router in a home installation) Example: "192.168.0.1"

**Set Command**:
```bash
sudo snap set pihole-by-rajannpatel ftl.dhcp.router="192.168.1.1"
```

**Get Command**:
```bash
sudo snap get pihole-by-rajannpatel ftl.dhcp.router
```

**Expected Output**:
```text
"192.168.1.1"
```

---

##### `ftl.dhcp.start`

**Type**: IPv4 address

**Default**: ""

**Description**: Start address of the DHCP address pool Example: "192.168.0.10"

**Set Command**:
```bash
sudo snap set pihole-by-rajannpatel ftl.dhcp.start="192.168.1.100"
```

**Get Command**:
```bash
sudo snap get pihole-by-rajannpatel ftl.dhcp.start
```

**Expected Output**:
```text
"192.168.1.100"
```

---

---

<a name="ntp-settings"></a>
#### NTP settings

Configuration parameters for FTL's built-in network time protocol server.

##### `ftl.ntp.ipv4.active`

**Type**: Boolean

**Default**: `true`

**Description**: Should FTL act as network time protocol (NTP) server (IPv4)?

**Set Command**:
```bash
sudo snap set pihole-by-rajannpatel ftl.ntp.ipv4.active=false
```

**Get Command**:
```bash
sudo snap get pihole-by-rajannpatel ftl.ntp.ipv4.active
```

**Expected Output**:
```text
false
```

---

##### `ftl.ntp.ipv4.address`

**Type**: IPv4 address

**Default**: ""

**Description**: IPv4 address to listen on for NTP requests

**Set Command**:
```bash
sudo snap set pihole-by-rajannpatel ftl.ntp.ipv4.address="192.168.1.2"
```

**Get Command**:
```bash
sudo snap get pihole-by-rajannpatel ftl.ntp.ipv4.address
```

**Expected Output**:
```text
"192.168.1.2"
```

---

##### `ftl.ntp.ipv6.active`

**Type**: Boolean

**Default**: `true`

**Description**: Should FTL act as network time protocol (NTP) server (IPv6)?

**Set Command**:
```bash
sudo snap set pihole-by-rajannpatel ftl.ntp.ipv6.active=false
```

**Get Command**:
```bash
sudo snap get pihole-by-rajannpatel ftl.ntp.ipv6.active
```

**Expected Output**:
```text
false
```

---

##### `ftl.ntp.ipv6.address`

**Type**: IPv6 address

**Default**: ""

**Description**: IPv6 address to listen on for NTP requests

**Set Command**:
```bash
sudo snap set pihole-by-rajannpatel ftl.ntp.ipv6.address="fe80::1"
```

**Get Command**:
```bash
sudo snap get pihole-by-rajannpatel ftl.ntp.ipv6.address
```

**Expected Output**:
```text
"fe80::1"
```

---

##### `ftl.ntp.sync.active`

**Type**: Boolean

**Default**: `true`

**Description**: Should FTL try to synchronize the system time with an upstream NTP server?

**Set Command**:
```bash
sudo snap set pihole-by-rajannpatel ftl.ntp.sync.active=false
```

**Get Command**:
```bash
sudo snap get pihole-by-rajannpatel ftl.ntp.sync.active
```

**Expected Output**:
```text
false
```

---

##### `ftl.ntp.sync.count`

**Type**: Unsigned integer

**Default**: `8`

**Description**: Number of NTP syncs to perform and average before updating the system time

**Set Command**:
```bash
sudo snap set pihole-by-rajannpatel ftl.ntp.sync.count=9
```

**Get Command**:
```bash
sudo snap get pihole-by-rajannpatel ftl.ntp.sync.count
```

**Expected Output**:
```text
9
```

---

##### `ftl.ntp.sync.interval`

**Type**: Unsigned integer

**Default**: `3600`

**Description**: Interval in seconds between successive synchronization attempts with the NTP server

**Set Command**:
```bash
sudo snap set pihole-by-rajannpatel ftl.ntp.sync.interval=7200
```

**Get Command**:
```bash
sudo snap get pihole-by-rajannpatel ftl.ntp.sync.interval
```

**Expected Output**:
```text
7200
```

---

##### `ftl.ntp.sync.rtc.device`

**Type**: String

**Default**: ""

**Description**: Path to the RTC device to update. Example: "/dev/rtc0"

**Set Command**:
```bash
sudo snap set pihole-by-rajannpatel ftl.ntp.sync.rtc.device="/dev/rtc0"
```

**Get Command**:
```bash
sudo snap get pihole-by-rajannpatel ftl.ntp.sync.rtc.device
```

**Expected Output**:
```text
"/dev/rtc0"
```

---

##### `ftl.ntp.sync.rtc.set`

**Type**: Boolean

**Default**: `false`

**Description**: Should FTL update a real-time clock (RTC) if available?

**Set Command**:
```bash
sudo snap set pihole-by-rajannpatel ftl.ntp.sync.rtc.set=true
```

**Get Command**:
```bash
sudo snap get pihole-by-rajannpatel ftl.ntp.sync.rtc.set
```

**Expected Output**:
```text
true
```

---

##### `ftl.ntp.sync.rtc.utc`

**Type**: Boolean

**Default**: `true`

**Description**: Should the RTC be set to UTC?

**Set Command**:
```bash
sudo snap set pihole-by-rajannpatel ftl.ntp.sync.rtc.utc=false
```

**Get Command**:
```bash
sudo snap get pihole-by-rajannpatel ftl.ntp.sync.rtc.utc
```

**Expected Output**:
```text
false
```

---

##### `ftl.ntp.sync.server`

**Type**: String

**Default**: "pool.ntp.org"

**Description**: NTP upstream server to sync with, e.g., "pool.ntp.org". Note that the NTP server should be located as close as possible to you in order to minimize the time offset possibly introduced by different routing paths.

**Set Command**:
```bash
sudo snap set pihole-by-rajannpatel ftl.ntp.sync.server="time.google.com"
```

**Get Command**:
```bash
sudo snap get pihole-by-rajannpatel ftl.ntp.sync.server
```

**Expected Output**:
```text
"time.google.com"
```

---

---

<a name="resolver-settings"></a>
#### Resolver settings

Configuration parameters for internal resolver engine behavior.

##### `ftl.resolver.macNames`

**Type**: Boolean

**Default**: `true`

**Description**: Control whether FTL should attempt to obtain client names from the network table by MAC address. This can provide hostnames for devices that do not have a hostname or have multiple IP addresses (e.g. IPv4 and IPv6). However, MAC-derived names can be ambiguous (e.g., when a MAC appears for multiple IPs due to a router/NAT or MAC reuse), which may lead to incorrect hostnames being shown. Disabling this option can prevent such issues but may lead to more clients without hostnames.

**Set Command**:
```bash
sudo snap set pihole-by-rajannpatel ftl.resolver.macNames=false
```

**Get Command**:
```bash
sudo snap get pihole-by-rajannpatel ftl.resolver.macNames
```

**Expected Output**:
```text
false
```

---

##### `ftl.resolver.networkNames`

**Type**: Boolean

**Default**: `true`

**Description**: Control whether FTL should use the fallback option to try to obtain client names from checking the network table. This behavior can be disabled with this option. Assume an IPv6 client without a host names. However, the network table knows - though the client's MAC address - that this is the same device where we have a host name for another IP address (e.g., a DHCP server managed IPv4 address). In this case, we use the host name associated to the other address as this is the same device.

**Set Command**:
```bash
sudo snap set pihole-by-rajannpatel ftl.resolver.networkNames=false
```

**Get Command**:
```bash
sudo snap get pihole-by-rajannpatel ftl.resolver.networkNames
```

**Expected Output**:
```text
false
```

---

##### `ftl.resolver.refreshNames`

**Type**: enum (string)

**Default**: `IPV4_ONLY`

**Description**: With this option, you can change how (and if) hourly PTR requests are made to check for changes in client and upstream server hostnames.

**Set Command**:
```bash
sudo snap set pihole-by-rajannpatel ftl.resolver.refreshNames=ALL
```

**Get Command**:
```bash
sudo snap get pihole-by-rajannpatel ftl.resolver.refreshNames
```

**Expected Output**:
```text
ALL
```

---

##### `ftl.resolver.resolveIPv4`

**Type**: Boolean

**Default**: `true`

**Description**: Should FTL try to resolve IPv4 addresses to hostnames?

**Set Command**:
```bash
sudo snap set pihole-by-rajannpatel ftl.resolver.resolveIPv4=false
```

**Get Command**:
```bash
sudo snap get pihole-by-rajannpatel ftl.resolver.resolveIPv4
```

**Expected Output**:
```text
false
```

---

##### `ftl.resolver.resolveIPv6`

**Type**: Boolean

**Default**: `true`

**Description**: Should FTL try to resolve IPv6 addresses to hostnames?

**Set Command**:
```bash
sudo snap set pihole-by-rajannpatel ftl.resolver.resolveIPv6=false
```

**Get Command**:
```bash
sudo snap get pihole-by-rajannpatel ftl.resolver.resolveIPv6
```

**Expected Output**:
```text
false
```

---

---

<a name="database-settings"></a>
#### Database settings

Configuration parameters for long-term and short-term query logging databases.

##### `ftl.database.DBimport`

**Type**: Boolean

**Default**: `true`

**Description**: Should FTL load information from the database on startup to be aware of the most recent history?

**Set Command**:
```bash
sudo snap set pihole-by-rajannpatel ftl.database.DBimport=false
```

**Get Command**:
```bash
sudo snap get pihole-by-rajannpatel ftl.database.DBimport
```

**Expected Output**:
```text
false
```

---

##### `ftl.database.DBinterval`

**Type**: Unsigned integer

**Default**: `60`

**Description**: How often do we store queries in FTL's database [seconds]?

**Set Command**:
```bash
sudo snap set pihole-by-rajannpatel ftl.database.DBinterval=30
```

**Get Command**:
```bash
sudo snap get pihole-by-rajannpatel ftl.database.DBinterval
```

**Expected Output**:
```text
30
```

---

##### `ftl.database.forceDisk`

**Type**: Boolean

**Default**: `false`

**Description**: Should FTL force the use of disk storage for the history database? By default, FTL uses an in-memory database for much improved performance when browsing the history from the dashboard. However, on systems with very limited RAM and only occasional usage of the web interface, it may be useful to force the use of disk storage instead of holding everything in memory. Note that using disk storage *will* reduce performance, especially on systems with slow storage media (e.g., SD cards).

**Set Command**:
```bash
sudo snap set pihole-by-rajannpatel ftl.database.forceDisk=true
```

**Get Command**:
```bash
sudo snap get pihole-by-rajannpatel ftl.database.forceDisk
```

**Expected Output**:
```text
true
```

---

##### `ftl.database.maxDBdays`

**Type**: Integer

**Default**: `(365/4)`

**Description**: How long should queries be stored in the database [days]?

**Set Command**:
```bash
sudo snap set pihole-by-rajannpatel ftl.database.maxDBdays=366
```

**Get Command**:
```bash
sudo snap get pihole-by-rajannpatel ftl.database.maxDBdays
```

**Expected Output**:
```text
366
```

---

##### `ftl.database.network.expire`

**Type**: Unsigned integer

**Default**: `conf->database.maxDBdays.d.ui`

**Description**: How long should IP addresses be kept in the network_addresses table [days]? IP addresses (and associated host names) older than the specified number of days are removed to avoid dead entries in the network overview table.

**Set Command**:
```bash
sudo snap set pihole-by-rajannpatel ftl.database.network.expire=1
```

**Get Command**:
```bash
sudo snap get pihole-by-rajannpatel ftl.database.network.expire
```

**Expected Output**:
```text
1
```

---

##### `ftl.database.network.parseARPcache`

**Type**: Boolean

**Default**: `true`

**Description**: Should FTL analyze the local ARP cache? When disabled, client identification and the network table will stop working reliably.

**Set Command**:
```bash
sudo snap set pihole-by-rajannpatel ftl.database.network.parseARPcache=false
```

**Get Command**:
```bash
sudo snap get pihole-by-rajannpatel ftl.database.network.parseARPcache
```

**Expected Output**:
```text
false
```

---

##### `ftl.database.useWAL`

**Type**: Boolean

**Default**: `true`

**Description**: Should FTL enable Write-Ahead Log (WAL) mode for the on-disk query database (configured via files.database)? It is recommended to leave this setting enabled for performance reasons. About the only reason to disable WAL mode is if you are experiencing specific issues with it, e.g., when using a database that is accessed from multiple hosts via a network share. When this setting is disabled, FTL will use SQLite3's default journal mode (rollback journal in DELETE mode).

**Set Command**:
```bash
sudo snap set pihole-by-rajannpatel ftl.database.useWAL=false
```

**Get Command**:
```bash
sudo snap get pihole-by-rajannpatel ftl.database.useWAL
```

**Expected Output**:
```text
false
```

---

---

<a name="web-server-settings"></a>
#### Web server settings

Settings for CivetWeb and REST API server configurations.

##### `ftl.webserver.acl`

**Type**: String

**Default**: ""

**Description**: Webserver access control list (ACL) allowing for restrictions to be put on the list of IP addresses which have access to the web server. The ACL is a comma separated list of IP subnets, where each subnet is prepended by either a - or a + sign. A plus sign means allow, where a minus sign means deny. If a subnet mask is omitted, such as -1.2.3.4, this means to deny only that single IP address. If this value is not set (empty string), all accesses are allowed. Otherwise, the default setting is to deny all accesses. On each request the full list is traversed, and the last (!) match wins. IPv6 addresses may be specified in CIDR-form [a:b::c]/64. Example 1: "+127.0.0.1,+[::1]" ---> deny all access, except from 127.0.0.1 and ::1 Example 2: "+192.168.0.0/16" ---> deny all accesses, except from the 192.168.0.0/16 subnet Example 3: "+[::]/0" ---> allow only IPv6 access.

**Set Command**:
```bash
sudo snap set pihole-by-rajannpatel ftl.webserver.acl="+192.168.1.0/24"
```

**Get Command**:
```bash
sudo snap get pihole-by-rajannpatel ftl.webserver.acl
```

**Expected Output**:
```text
"+192.168.1.0/24"
```

---

##### `ftl.webserver.advancedOpts`

**Type**: String array

**Default**: `[]`

**Description**: Additional options passed directly to the web server. This can be used to set any option supported by the underlying web server (CivetWeb). See the CivetWeb documentation for a list of supported options. The options are passed as an array of strings, where each string is an option in the form "<option>=<value>". Be aware that this is an advanced option and that setting options here may break the web server if invalid or conflicting with other settings applied based on other settings in this file. The config options specified here are added to the end of the passed options. This makes it possible to overwrite settings set by Pi-hole (only the last values is used when a config option is specified multiple times). Use with caution. Example: [ "ssl_protocol_version=4", "ssl_cipher_list=AES128:!MD5" ]

**Set Command**:
```bash
sudo snap set pihole-by-rajannpatel ftl.webserver.advancedOpts="enable_directory_listing=yes"
```

**Get Command**:
```bash
sudo snap get pihole-by-rajannpatel ftl.webserver.advancedOpts
```

**Expected Output**:
```text
[ "enable_directory_listing=yes" ]
```

---

##### `ftl.webserver.api.allow_destructive`

**Type**: Boolean

**Default**: `true`

**Description**: Allow destructive API calls (e.g. restart DNS server, flush logs, ...)

**Set Command**:
```bash
sudo snap set pihole-by-rajannpatel ftl.webserver.api.allow_destructive=false
```

**Get Command**:
```bash
sudo snap get pihole-by-rajannpatel ftl.webserver.api.allow_destructive
```

**Expected Output**:
```text
false
```

---

##### `ftl.webserver.api.app_pwhash`

**Type**: String

**Default**: ""

**Description**: Pi-hole application password. After you turn on two-factor (2FA) verification and set up an Authenticator app, you may run into issues if you use apps or other services that don't support two-step verification. In this case, you can create and use an app password to sign in. An app password is a long, randomly generated password that can be used instead of your regular password + TOTP token when signing in to the API. The app password can be generated through the API and will be shown only once. You can revoke the app password at any time. If you revoke the app password, be sure to generate a new one and update your app with the new password.

**Set Command**:
```bash
sudo snap set pihole-by-rajannpatel ftl.webserver.api.app_pwhash="abc123hash"
```

**Get Command**:
```bash
sudo snap get pihole-by-rajannpatel ftl.webserver.api.app_pwhash
```

**Expected Output**:
```text
"abc123hash"
```

---

##### `ftl.webserver.api.app_sudo`

**Type**: Boolean

**Default**: `false`

**Description**: Should application password API sessions be allowed to modify config settings? Setting this to true allows third-party applications using the application password to modify settings, e.g., the upstream DNS servers, DHCP server settings, or changing passwords. This setting should only be enabled if really needed and only if you trust the applications using the application password.

**Set Command**:
```bash
sudo snap set pihole-by-rajannpatel ftl.webserver.api.app_sudo=true
```

**Get Command**:
```bash
sudo snap get pihole-by-rajannpatel ftl.webserver.api.app_sudo
```

**Expected Output**:
```text
true
```

---

##### `ftl.webserver.api.cli_pw`

**Type**: Boolean

**Default**: `true`

**Description**: Should FTL create a temporary CLI password? This password is stored in clear in /etc/pihole and can be used by the CLI (pihole ... commands) to authenticate against the API. Note that the password is only valid for the current session and regenerated on each FTL restart. Sessions initiated with this password cannot modify the Pi-hole configuration (change passwords, etc.) for security reasons but can still use the API to query data and manage lists.

**Set Command**:
```bash
sudo snap set pihole-by-rajannpatel ftl.webserver.api.cli_pw=false
```

**Get Command**:
```bash
sudo snap get pihole-by-rajannpatel ftl.webserver.api.cli_pw
```

**Expected Output**:
```text
false
```

---

##### `ftl.webserver.api.client_history_global_max`

**Type**: Boolean

**Default**: `true`

**Description**: How should the API compute the most active clients? If set to true, the API will return the clients with the most queries globally (within 24 hours). If set to false, the API will return the clients with the most queries per time slot individually.

**Set Command**:
```bash
sudo snap set pihole-by-rajannpatel ftl.webserver.api.client_history_global_max=false
```

**Get Command**:
```bash
sudo snap get pihole-by-rajannpatel ftl.webserver.api.client_history_global_max
```

**Expected Output**:
```text
false
```

---

##### `ftl.webserver.api.excludeClients`

**Type**: String array

**Default**: `[]`

**Description**: Array of clients to be excluded from certain API responses (regex): - Query Log (/api/queries) - Top Clients (/api/stats/top_clients) This setting accepts both IP addresses (IPv4 and IPv6) as well as hostnames. Note that backslashes "\\" need to be escaped, i.e. "\\\\" in this setting Example: [ "^192\\\\.168\\\\.2\\\\.56$", "^fe80::341:[0-9a-f]*$", "^localhost$" ]

**Set Command**:
```bash
sudo snap set pihole-by-rajannpatel ftl.webserver.api.excludeClients="val1,val2"
```

**Get Command**:
```bash
sudo snap get pihole-by-rajannpatel ftl.webserver.api.excludeClients
```

**Expected Output**:
```text
[ "val1", "val2" ]
```

---

##### `ftl.webserver.api.excludeDomains`

**Type**: String array

**Default**: `[]`

**Description**: Array of domains to be excluded from certain API responses (regex): - Query Log (/api/queries) - Top Clients (/api/stats/top_domains) Note that backslashes "\\" need to be escaped, i.e. "\\\\" in this setting Example: [ "(^|\\\\.)\\\\.google\\\\.de$", "\\\\.pi-hole\\\\.net$" ]

**Set Command**:
```bash
sudo snap set pihole-by-rajannpatel ftl.webserver.api.excludeDomains="val1,val2"
```

**Get Command**:
```bash
sudo snap get pihole-by-rajannpatel ftl.webserver.api.excludeDomains
```

**Expected Output**:
```text
[ "val1", "val2" ]
```

---

##### `ftl.webserver.api.maxClients`

**Type**: Unsigned integer (16 bit)

**Default**: `10`

**Description**: Up to how many clients should be returned in the activity graph endpoint (/api/history/clients)? This setting can be overwritten at run-time using the parameter N. Setting this to 0 will always send all clients. Be aware that this may be challenging for the GUI if you have many (think > 1.000 clients) in your network

**Set Command**:
```bash
sudo snap set pihole-by-rajannpatel ftl.webserver.api.maxClients=20
```

**Get Command**:
```bash
sudo snap get pihole-by-rajannpatel ftl.webserver.api.maxClients
```

**Expected Output**:
```text
20
```

---

##### `ftl.webserver.api.maxHistory`

**Type**: Unsigned integer

**Default**: `MAXLOGAGE*3600`

**Description**: How much history should be imported from the database and returned by the API [seconds]? (max 24hrs = 86400)

**Set Command**:
```bash
sudo snap set pihole-by-rajannpatel ftl.webserver.api.maxHistory=7200
```

**Get Command**:
```bash
sudo snap get pihole-by-rajannpatel ftl.webserver.api.maxHistory
```

**Expected Output**:
```text
7200
```

---

##### `ftl.webserver.api.max_sessions`

**Type**: Unsigned integer (16 bit)

**Default**: `16`

**Description**: Number of concurrent sessions allowed for the API. If the number of sessions exceeds this value, no new sessions will be allowed until the number of sessions drops due to session expiration or logout. Note that the number of concurrent sessions is irrelevant if authentication is disabled as no sessions are used in this case.

**Set Command**:
```bash
sudo snap set pihole-by-rajannpatel ftl.webserver.api.max_sessions=32
```

**Get Command**:
```bash
sudo snap get pihole-by-rajannpatel ftl.webserver.api.max_sessions
```

**Expected Output**:
```text
32
```

---

##### `ftl.webserver.api.password`

**Type**: Password

**Default**: ""

**Description**: Pi-hole web interface and API password. When set to something different than "

**Set Command**:
```bash
sudo snap set pihole-by-rajannpatel ftl.webserver.api.password="mypassword"
```

**Get Command**:
```bash
sudo snap get pihole-by-rajannpatel ftl.webserver.api.password
```

**Expected Output**:
```text
""
```

---

##### `ftl.webserver.api.prettyJSON`

**Type**: Boolean

**Default**: `false`

**Description**: Should FTL prettify the API output (add extra spaces, newlines and indentation)?

**Set Command**:
```bash
sudo snap set pihole-by-rajannpatel ftl.webserver.api.prettyJSON=true
```

**Get Command**:
```bash
sudo snap get pihole-by-rajannpatel ftl.webserver.api.prettyJSON
```

**Expected Output**:
```text
true
```

---

##### `ftl.webserver.api.pwhash`

**Type**: String

**Default**: ""

**Description**: API password hash

**Set Command**:
```bash
sudo snap set pihole-by-rajannpatel ftl.webserver.api.pwhash="abc123hash"
```

**Get Command**:
```bash
sudo snap get pihole-by-rajannpatel ftl.webserver.api.pwhash
```

**Expected Output**:
```text
"abc123hash"
```

---

##### `ftl.webserver.api.temp.limit`

**Type**: Double

**Default**: `60.0`

**Description**: Which upper temperature limit should be used by Pi-hole? Temperatures above this limit will be shown as "hot". The number specified here is in the unit defined below

**Set Command**:
```bash
sudo snap set pihole-by-rajannpatel ftl.webserver.api.temp.limit=30
```

**Get Command**:
```bash
sudo snap get pihole-by-rajannpatel ftl.webserver.api.temp.limit
```

**Expected Output**:
```text
30
```

---

##### `ftl.webserver.api.temp.unit`

**Type**: enum (string)

**Default**: `TEMP_C`

**Description**: Which temperature unit should be used for temperatures processed by FTL?

**Set Command**:
```bash
sudo snap set pihole-by-rajannpatel ftl.webserver.api.temp.unit=custom_val
```

**Get Command**:
```bash
sudo snap get pihole-by-rajannpatel ftl.webserver.api.temp.unit
```

**Expected Output**:
```text
custom_val
```

---

##### `ftl.webserver.api.totp_secret`

**Type**: String

**Default**: ""

**Description**: Pi-hole 2FA TOTP secret. When set to something different than an empty string, 2FA authentication will be enforced for the API and the web interface. This setting is write-only, the secret itself cannot be read back, but the CLI will show "

**Set Command**:
```bash
sudo snap set pihole-by-rajannpatel ftl.webserver.api.totp_secret="JBSWY3DPEHPK3PXP"
```

**Get Command**:
```bash
sudo snap get pihole-by-rajannpatel ftl.webserver.api.totp_secret
```

**Expected Output**:
```text
"JBSWY3DPEHPK3PXP"
```

---

##### `ftl.webserver.domain`

**Type**: String

**Default**: "pi.hole"

**Description**: On which domain is the web interface served?

**Set Command**:
```bash
sudo snap set pihole-by-rajannpatel ftl.webserver.domain="pihole.local"
```

**Get Command**:
```bash
sudo snap get pihole-by-rajannpatel ftl.webserver.domain
```

**Expected Output**:
```text
"pihole.local"
```

---

##### `ftl.webserver.headers`

**Type**: String array

**Default**: `[]`

**Description**: Additional HTTP headers added to the web server responses. The headers are added to all responses, including those for the API. Note about the default additional headers: - X-DNS-Prefetch-Control: off: Usually browsers proactively perform domain name resolution on links that the user may choose to follow. We disable DNS prefetching here. - Content-Security-Policy: [...] 'unsafe-inline' is both required by Chart.js styling some elements directly, and index.html containing some inlined Javascript code. - X-Frame-Options: DENY: The page can not be displayed in a frame, regardless of the site attempting to do so. - X-Xss-Protection: 0: Disables XSS filtering in browsers that support it. This header is usually enabled by default in browsers, and is not recommended as it can hurt the security of the site. (https://developer.mozilla.org/en-US/docs/Web/HTTP/Headers/X-XSS-Protection). - X-Content-Type-Options: nosniff: Marker used by the server to indicate that the MIME types advertised in the Content-Type headers should not be changed and be followed. This allows to opt-out of MIME type sniffing, or, in other words, it is a way to say that the webmasters knew what they were doing. Site security testers usually expect this header to be set. - Referrer-Policy: strict-origin-when-cross-origin: A referrer will be sent for same-site origins, but cross-origin requests will send no referrer information. The latter four headers are set as expected by https://securityheaders.io

**Set Command**:
```bash
sudo snap set pihole-by-rajannpatel ftl.webserver.headers="X-Frame-Options: DENY"
```

**Get Command**:
```bash
sudo snap get pihole-by-rajannpatel ftl.webserver.headers
```

**Expected Output**:
```text
[ "X-Frame-Options: DENY" ]
```

---

##### `ftl.webserver.interface.boxed`

**Type**: Boolean

**Default**: `true`

**Description**: Should the web interface use the boxed layout?

**Set Command**:
```bash
sudo snap set pihole-by-rajannpatel ftl.webserver.interface.boxed=false
```

**Get Command**:
```bash
sudo snap get pihole-by-rajannpatel ftl.webserver.interface.boxed
```

**Expected Output**:
```text
false
```

---

##### `ftl.webserver.interface.theme`

**Type**: enum (string)

**Default**: `DEFAULT_AUTO`

**Description**: Theme used by the Pi-hole web interface

**Set Command**:
```bash
sudo snap set pihole-by-rajannpatel ftl.webserver.interface.theme=custom_val
```

**Get Command**:
```bash
sudo snap get pihole-by-rajannpatel ftl.webserver.interface.theme
```

**Expected Output**:
```text
custom_val
```

---

##### `ftl.webserver.paths.prefix`

**Type**: String

**Default**: ""

**Description**: Prefix where the web interface is served This is useful when you are using a reverse proxy serving the web interface, e.g., at http://<ip>/pihole/admin/ instead of http://<ip>/admin/. In this example, the prefix would be "/pihole". Note that the prefix has to be stripped away by the reverse proxy, e.g., for traefik: - traefik.http.routers.pihole.rule=PathPrefix(`/pihole`) - traefik.http.middlewares.piholehttp.stripprefix.prefixes=/pihole The prefix should start with a slash. If you don't use a prefix, leave this field empty. Setting this field to an incorrect value may result in the web interface not being accessible. Don't use this setting if you are not using a reverse proxy!

**Set Command**:
```bash
sudo snap set pihole-by-rajannpatel ftl.webserver.paths.prefix="/pihole"
```

**Get Command**:
```bash
sudo snap get pihole-by-rajannpatel ftl.webserver.paths.prefix
```

**Expected Output**:
```text
"/pihole"
```

---

##### `ftl.webserver.paths.webhome`

**Type**: String

**Default**: "/admin/"

**Description**: Sub-directory of the root containing the web interface

**Set Command**:
```bash
sudo snap set pihole-by-rajannpatel ftl.webserver.paths.webhome="/admin/"
```

**Get Command**:
```bash
sudo snap get pihole-by-rajannpatel ftl.webserver.paths.webhome
```

**Expected Output**:
```text
"/admin/"
```

---

##### `ftl.webserver.paths.webroot`

**Type**: String

**Default**: "/var/www/html"

**Description**: Server root on the host

**Set Command**:
```bash
sudo snap set pihole-by-rajannpatel ftl.webserver.paths.webroot="/var/snap/pihole-by-rajannpatel/common/www"
```

**Get Command**:
```bash
sudo snap get pihole-by-rajannpatel ftl.webserver.paths.webroot
```

**Expected Output**:
```text
"/var/snap/pihole-by-rajannpatel/common/www"
```

---

##### `ftl.webserver.port`

**Type**: String

**Default**: "80o,443os,[::]:80o,[::]:443os"

**Description**: Ports to be used by the webserver. Comma-separated list of ports to listen on. It is possible to specify an IP address to bind to. In this case, an IP address and a colon must be prepended to the port number. For example, to bind to the loopback interface on port 80 (IPv4) and to all interfaces port 8080 (IPv4), use "127.0.0.1:80,8080". "[::]:80" can be used to listen to IPv6 connections to port 80. IPv6 addresses of network interfaces can be specified as well, e.g. "[::1]:80" for the IPv6 loopback interface. "[::]:80" will bind to port 80 IPv6 only. In order to use port 80 for all interfaces, both IPv4 and IPv6, use either the configuration "80,[::]:80" (create one socket for IPv4 and one for IPv6 only), or "+80" (create one socket for both, IPv4 and IPv6). The '+' notation to use IPv4 and IPv6 will only work if no network interface is specified. Depending on your operating system version and IPv6 network environment, some configurations might not work as expected, so you have to test to find the configuration most suitable for your needs. In case "+80" does not work for your environment, you need to use "80,[::]:80". If the port is TLS/SSL, a letter 's' (secure) must be appended, for example, "80,443s" will open port 80 and port 443, and connections on port 443 will be encrypted. For non-encrypted ports, it is allowed to append letter 'r' (as in redirect). Redirected ports will redirect all their traffic to the first configured SSL port. For example, if webserver.port is "80r,443s", then all HTTP traffic coming at port 80 will be redirected to HTTPS port 443. When specifying 'o' (optional) behind a port, inability to use this port is not considered an error. For instance, specifying "80o,8080o" will allow the webserver to listen on either 80, 8080, both or even none of the two ports. This flag may be combined with 'r' and 's' like "80or,443os,8080,4443s" (80 redirecting to SSL if available, 443 encrypted if available, 8080 mandatory and unencrypted, 4443 mandatory and encrypted). If this value is not set (empty string), the web server will not be started and, hence, the API will not be available.

**Set Command**:
```bash
sudo snap set pihole-by-rajannpatel ftl.webserver.port="8080"
```

**Get Command**:
```bash
sudo snap get pihole-by-rajannpatel ftl.webserver.port
```

**Expected Output**:
```text
"8080"
```

---

##### `ftl.webserver.serve_all`

**Type**: Boolean

**Default**: `false`

**Description**: Should the web server serve all files in webserver.paths.webroot directory? If disabled, only files within the path defined through webserver.paths.webhome and /api will be served.

**Set Command**:
```bash
sudo snap set pihole-by-rajannpatel ftl.webserver.serve_all=true
```

**Get Command**:
```bash
sudo snap get pihole-by-rajannpatel ftl.webserver.serve_all
```

**Expected Output**:
```text
true
```

---

##### `ftl.webserver.session.restore`

**Type**: Boolean

**Default**: `true`

**Description**: Should Pi-hole backup and restore sessions from the database? This is useful if you want to keep your sessions after a restart of the web interface.

**Set Command**:
```bash
sudo snap set pihole-by-rajannpatel ftl.webserver.session.restore=false
```

**Get Command**:
```bash
sudo snap get pihole-by-rajannpatel ftl.webserver.session.restore
```

**Expected Output**:
```text
false
```

---

##### `ftl.webserver.session.timeout`

**Type**: Unsigned integer

**Default**: `1800`

**Description**: Session timeout in seconds. If a session is inactive for more than this time, it will be terminated. Sessions are continuously refreshed by the web interface, preventing sessions from timing out while the web interface is open. This option may also be used to make logins persistent for long times, e.g. 86400 seconds (24 hours), 604800 seconds (7 days) or 2592000 seconds (30 days). Note that the total number of concurrent sessions is limited so setting this value too high may result in users being rejected and unable to log in if there are already too many sessions active.

**Set Command**:
```bash
sudo snap set pihole-by-rajannpatel ftl.webserver.session.timeout=3600
```

**Get Command**:
```bash
sudo snap get pihole-by-rajannpatel ftl.webserver.session.timeout
```

**Expected Output**:
```text
3600
```

---

##### `ftl.webserver.threads`

**Type**: Unsigned integer

**Default**: `50`

**Description**: Maximum number of worker threads allowed. The Pi-hole web server handles each incoming connection in a separate thread. Therefore, the value of this option is effectively the number of concurrent HTTP connections that can be handled. Any other connections are queued until they can be processed by a unoccupied thread. The total number of threads you see may be lower than the configured value as threads are only created when needed due to incoming connections. The value 0 means the number of threads is 50 (as per default settings of CivetWeb) for backwards-compatible behavior.

**Set Command**:
```bash
sudo snap set pihole-by-rajannpatel ftl.webserver.threads=100
```

**Get Command**:
```bash
sudo snap get pihole-by-rajannpatel ftl.webserver.threads
```

**Expected Output**:
```text
100
```

---

##### `ftl.webserver.tls.cert`

**Type**: String

**Default**: "/etc/pihole/tls.pem"

**Description**: Path to the TLS (SSL) certificate file. All directories along the path must be readable and accessible by the user running FTL (typically 'pihole'). This option is only required when at least one of webserver.port is TLS. The file must be in PEM format, and it must have both, private key and certificate (the *.pem file created must contain a 'CERTIFICATE' section as well as a 'RSA PRIVATE KEY' section). The *.pem file can be created using `cp server.crt server.pem && cat server.key >> server.pem` if you have these files instead

**Set Command**:
```bash
sudo snap set pihole-by-rajannpatel ftl.webserver.tls.cert="/var/snap/pihole-by-rajannpatel/common/tls.pem"
```

**Get Command**:
```bash
sudo snap get pihole-by-rajannpatel ftl.webserver.tls.cert
```

**Expected Output**:
```text
"/var/snap/pihole-by-rajannpatel/common/tls.pem"
```

---

##### `ftl.webserver.tls.validity`

**Type**: Unsigned integer

**Default**: `47`

**Description**: Number of days the automatically generated self-signed TLS/SSL certificate will be valid for. Defaults to 47 days. A minimum of 7 days is enforced. Some devices may enforce shorter validity ranges. Note that defining a lower validity range may require you to accept the self-signed certificate more often in your browser. Pi-hole will regenerate certificates it created itself two days prior to expiration. If you are using your own certificate, you need to regenerate it yourself. In this case, it is advised to set the validity range to 0 days, so that Pi-hole does not try to regenerate your certificate. If you set the validity range to 0 days and still try to generate a certificate, Pi-hole will set a fixed validity range of roughly 30 years for the certificate.

**Set Command**:
```bash
sudo snap set pihole-by-rajannpatel ftl.webserver.tls.validity=90
```

**Get Command**:
```bash
sudo snap get pihole-by-rajannpatel ftl.webserver.tls.validity
```

**Expected Output**:
```text
90
```

---

---

<a name="file-path-settings"></a>
#### File path settings

Path assignments for databases, capture files, and daemon logs.

##### `ftl.files.database`

**Type**: String

**Default**: "/etc/pihole/pihole-FTL.db"

**Description**: The location of FTL's long-term database

**Set Command**:
```bash
sudo snap set pihole-by-rajannpatel ftl.files.database="/var/snap/pihole-by-rajannpatel/common/database.log"
```

**Get Command**:
```bash
sudo snap get pihole-by-rajannpatel ftl.files.database
```

**Expected Output**:
```text
"/var/snap/pihole-by-rajannpatel/common/database.log"
```

---

##### `ftl.files.gravity`

**Type**: String

**Default**: "/etc/pihole/gravity.db"

**Description**: The location of Pi-hole's gravity database

**Set Command**:
```bash
sudo snap set pihole-by-rajannpatel ftl.files.gravity="/var/snap/pihole-by-rajannpatel/common/gravity.db"
```

**Get Command**:
```bash
sudo snap get pihole-by-rajannpatel ftl.files.gravity
```

**Expected Output**:
```text
"/var/snap/pihole-by-rajannpatel/common/gravity.db"
```

---

##### `ftl.files.gravity_tmp`

**Type**: String

**Default**: "/tmp"

**Description**: A temporary directory where Pi-hole can store files during gravity updates. This directory must be writable by the user running gravity (typically pihole).

**Set Command**:
```bash
sudo snap set pihole-by-rajannpatel ftl.files.gravity_tmp="/var/snap/pihole-by-rajannpatel/common/gravity_tmp.db"
```

**Get Command**:
```bash
sudo snap get pihole-by-rajannpatel ftl.files.gravity_tmp
```

**Expected Output**:
```text
"/var/snap/pihole-by-rajannpatel/common/gravity_tmp.db"
```

---

##### `ftl.files.log.dnsmasq`

**Type**: String

**Default**: "/var/log/pihole/pihole.log"

**Description**: The log file used by the embedded dnsmasq DNS server

**Set Command**:
```bash
sudo snap set pihole-by-rajannpatel ftl.files.log.dnsmasq="/var/snap/pihole-by-rajannpatel/common/dnsmasq.log"
```

**Get Command**:
```bash
sudo snap get pihole-by-rajannpatel ftl.files.log.dnsmasq
```

**Expected Output**:
```text
"/var/snap/pihole-by-rajannpatel/common/dnsmasq.log"
```

---

##### `ftl.files.log.webserver`

**Type**: String

**Default**: "/var/log/pihole/webserver.log"

**Description**: The log file used by the webserver

**Set Command**:
```bash
sudo snap set pihole-by-rajannpatel ftl.files.log.webserver="/var/snap/pihole-by-rajannpatel/common/webserver.log"
```

**Get Command**:
```bash
sudo snap get pihole-by-rajannpatel ftl.files.log.webserver
```

**Expected Output**:
```text
"/var/snap/pihole-by-rajannpatel/common/webserver.log"
```

---

##### `ftl.files.macvendor`

**Type**: String

**Default**: "/etc/pihole/macvendor.db"

**Description**: The database containing MAC -> Vendor information for the network table

**Set Command**:
```bash
sudo snap set pihole-by-rajannpatel ftl.files.macvendor="/var/snap/pihole-by-rajannpatel/common/macvendor.log"
```

**Get Command**:
```bash
sudo snap get pihole-by-rajannpatel ftl.files.macvendor
```

**Expected Output**:
```text
"/var/snap/pihole-by-rajannpatel/common/macvendor.log"
```

---

##### `ftl.files.pcap`

**Type**: String

**Default**: ""

**Description**: An optional file containing a pcap capture of the network traffic. This file is used for debugging purposes only. If you don't know what this is, you don't need it. Setting this to an empty string disables pcap recording. The file must be writable by the user running FTL (typically pihole). Failure to write to this file will prevent the DNS resolver from starting. The file is appended to if it already exists.

**Set Command**:
```bash
sudo snap set pihole-by-rajannpatel ftl.files.pcap="/var/snap/pihole-by-rajannpatel/common/pcap.log"
```

**Get Command**:
```bash
sudo snap get pihole-by-rajannpatel ftl.files.pcap
```

**Expected Output**:
```text
"/var/snap/pihole-by-rajannpatel/common/pcap.log"
```

---

##### `ftl.files.tmp_db`

**Type**: String

**Default**: "/etc/pihole/pihole-tmp.db"

**Description**: The location of FTL's short-term temporary database (only used when database.forceDisk is true)

**Set Command**:
```bash
sudo snap set pihole-by-rajannpatel ftl.files.tmp_db="/var/snap/pihole-by-rajannpatel/common/tmp_db.db"
```

**Get Command**:
```bash
sudo snap get pihole-by-rajannpatel ftl.files.tmp_db
```

**Expected Output**:
```text
"/var/snap/pihole-by-rajannpatel/common/tmp_db.db"
```

---

---

<a name="miscellaneous-settings"></a>
#### Miscellaneous settings

Privacy thresholds, startup delays, system load checking, and nice priorities.

##### `ftl.misc.addr2line`

**Type**: Boolean

**Default**: `true`

**Description**: Should FTL translate its own stack addresses into code lines during the bug backtrace? This improves the analysis of crashed significantly. It is recommended to leave the option enabled. This option should only be disabled when addr2line is known to not be working correctly on the machine because, in this case, the malfunctioning addr2line can prevent from generating any backtrace at all.

**Set Command**:
```bash
sudo snap set pihole-by-rajannpatel ftl.misc.addr2line=false
```

**Get Command**:
```bash
sudo snap get pihole-by-rajannpatel ftl.misc.addr2line
```

**Expected Output**:
```text
false
```

---

##### `ftl.misc.check.disk`

**Type**: Unsigned integer

**Default**: `90`

**Description**: FTL stores its long-term history in a database file on disk. Furthermore, FTL stores log files. By default, FTL warns if usage of the disk holding any crucial file exceeds 90%. You can set any integer limit between 0 to 100 (interpreted as percentages) where 0 means that checking of disk usage is disabled.

**Set Command**:
```bash
sudo snap set pihole-by-rajannpatel ftl.misc.check.disk=95
```

**Get Command**:
```bash
sudo snap get pihole-by-rajannpatel ftl.misc.check.disk
```

**Expected Output**:
```text
95
```

---

##### `ftl.misc.check.load`

**Type**: Boolean

**Default**: `true`

**Description**: Pi-hole is very lightweight on resources. Nevertheless, this does not mean that you should run Pi-hole on a server that is otherwise extremely busy as queuing on the system can lead to unnecessary delays in DNS operation as the system becomes less and less usable as the system load increases because all resources are permanently in use. To account for this, FTL regularly checks the system load. To bring this to your attention, FTL warns about excessive load when the 15 minute system load average exceeds the number of cores. This check can be disabled with this setting.

**Set Command**:
```bash
sudo snap set pihole-by-rajannpatel ftl.misc.check.load=false
```

**Get Command**:
```bash
sudo snap get pihole-by-rajannpatel ftl.misc.check.load
```

**Expected Output**:
```text
false
```

---

##### `ftl.misc.check.shmem`

**Type**: Unsigned integer

**Default**: `90`

**Description**: FTL stores history in shared memory to allow inter-process communication with forked dedicated TCP workers. If FTL runs out of memory, it cannot continue to work as queries cannot be analyzed any further. Hence, FTL checks if enough shared memory is available on your system and warns you if this is not the case. By default, FTL warns if the shared-memory usage exceeds 90%. You can set any integer limit between 0 to 100 (interpreted as percentages) where 0 means that checking of shared-memory usage is disabled.

**Set Command**:
```bash
sudo snap set pihole-by-rajannpatel ftl.misc.check.shmem=95
```

**Get Command**:
```bash
sudo snap get pihole-by-rajannpatel ftl.misc.check.shmem
```

**Expected Output**:
```text
95
```

---

##### `ftl.misc.delay_startup`

**Type**: Unsigned integer

**Default**: `0`

**Description**: During startup, in some configurations, network interfaces appear only late during system startup and are not ready when FTL tries to bind to them. Therefore, you may want FTL to wait a given amount of time before trying to start the DNS resolver. This setting takes any integer value between 0 and 300 seconds. To prevent delayed startup while the system is already running and FTL is restarted, the delay only takes place within the first 180 seconds (hard-coded) after booting.

**Set Command**:
```bash
sudo snap set pihole-by-rajannpatel ftl.misc.delay_startup=1
```

**Get Command**:
```bash
sudo snap get pihole-by-rajannpatel ftl.misc.delay_startup
```

**Expected Output**:
```text
1
```

---

##### `ftl.misc.dnsmasq_lines`

**Type**: String array

**Default**: `[]`

**Description**: Additional lines to inject into the generated dnsmasq configuration. Warning: This is an advanced setting and should only be used with care. Incorrectly formatted or duplicated lines as well as lines conflicting with the automatic configuration of Pi-hole can break the embedded dnsmasq and will stop DNS resolution from working. Use this option with extra care. Example: [ "address=/example.com/192.168.0.1", "address=/example.org/192.168.0.2", "address=/example.net/192.168.0.3" ]

**Set Command**:
```bash
sudo snap set pihole-by-rajannpatel ftl.misc.dnsmasq_lines="val1,val2"
```

**Get Command**:
```bash
sudo snap get pihole-by-rajannpatel ftl.misc.dnsmasq_lines
```

**Expected Output**:
```text
[ "val1", "val2" ]
```

---

##### `ftl.misc.etc_dnsmasq_d`

**Type**: Boolean

**Default**: `false`

**Description**: Should FTL load additional dnsmasq configuration files from /etc/dnsmasq.d/? Warning: This is an advanced setting and should only be used with care. Incorrectly formatted or config files specifying options which can only be defined once can result in conflicts with the automatic configuration of Pi-hole (see

**Set Command**:
```bash
sudo snap set pihole-by-rajannpatel ftl.misc.etc_dnsmasq_d=true
```

**Get Command**:
```bash
sudo snap get pihole-by-rajannpatel ftl.misc.etc_dnsmasq_d
```

**Expected Output**:
```text
true
```

---

##### `ftl.misc.extraLogging`

**Type**: Boolean

**Default**: `false`

**Description**: Log additional information about queries and replies to pihole.log When this setting is enabled, the log has extra information at the start of each line. This consists of a serial number which ties together the log lines associated with an individual query, and the IP address of the requestor. This setting is only effective if dns.queryLogging is enabled, too. This option is only useful for debugging and is not recommended for normal use.

**Set Command**:
```bash
sudo snap set pihole-by-rajannpatel ftl.misc.extraLogging=true
```

**Get Command**:
```bash
sudo snap get pihole-by-rajannpatel ftl.misc.extraLogging
```

**Expected Output**:
```text
true
```

---

##### `ftl.misc.hide_connection_error`

**Type**: Boolean

**Default**: `false`

**Description**: Should FTL hide network connection errors? By default, FTL reports network connection errors (e.g., Connection prematurely closed by remote server) to the FTL log file. These warnings can be useful to identify intermittent network problems or general problem with upstream servers. However, in some setups, these warnings may be expected (e.g. due to low-quality Internet connectivity) and cannot be fixed. Enabling this setting will hide all connection warnings.

**Set Command**:
```bash
sudo snap set pihole-by-rajannpatel ftl.misc.hide_connection_error=true
```

**Get Command**:
```bash
sudo snap get pihole-by-rajannpatel ftl.misc.hide_connection_error
```

**Expected Output**:
```text
true
```

---

##### `ftl.misc.hide_dnsmasq_warn`

**Type**: Boolean

**Default**: `false`

**Description**: Should FTL hide warnings coming from dnsmasq? By default, FTL reports warnings coming from the embedded dnsmasq DNS server to the FTL log file. These warnings can be useful to identify misconfigurations or problems with the DNS server. However, some warnings may be harmless and can be ignored in certain setups. Enabling this setting will hide all dnsmasq warnings.

**Set Command**:
```bash
sudo snap set pihole-by-rajannpatel ftl.misc.hide_dnsmasq_warn=true
```

**Get Command**:
```bash
sudo snap get pihole-by-rajannpatel ftl.misc.hide_dnsmasq_warn
```

**Expected Output**:
```text
true
```

---

##### `ftl.misc.nice`

**Type**: Integer

**Default**: `-10`

**Description**: Set niceness of pihole-FTL. Defaults to -10 and can be disabled altogether by setting a value of -999. The nice value is an attribute that can be used to influence the CPU scheduler to favor or disfavor a process in scheduling decisions. The range of the nice value varies across UNIX systems. On modern Linux, the range is -20 (high priority = not very nice to other processes) to +19 (low priority).

**Set Command**:
```bash
sudo snap set pihole-by-rajannpatel ftl.misc.nice=-5
```

**Get Command**:
```bash
sudo snap get pihole-by-rajannpatel ftl.misc.nice
```

**Expected Output**:
```text
-5
```

---

##### `ftl.misc.normalizeCPU`

**Type**: Boolean

**Default**: `true`

**Description**: Should FTL normalize reported CPU usage? On multi-core systems, a high workload can lead to CPU usage numbers exceeding 100% (e.g., 200% on a quad-core system if two out of four cores are fully utilized). This may look alarming at first glance even though the system is not actually overloaded. Enabling this setting will divide the CPU usage by the number of cores, leading to more intuitive numbers (e.g., 50% for the same load on a quad-core system). Note that this setting only affects how CPU usage is *reported*, it does not change the actual CPU usage.

**Set Command**:
```bash
sudo snap set pihole-by-rajannpatel ftl.misc.normalizeCPU=false
```

**Get Command**:
```bash
sudo snap get pihole-by-rajannpatel ftl.misc.normalizeCPU
```

**Expected Output**:
```text
false
```

---

##### `ftl.misc.privacylevel`

**Type**: enum (unsigned integer)

**Default**: `SHOW_ALL`

**Description**: Using privacy levels you can specify which level of detail you want to see in your Pi-hole statistics. Changing this setting will trigger a restart of FTL

**Set Command**:
```bash
sudo snap set pihole-by-rajannpatel ftl.misc.privacylevel=custom_val
```

**Get Command**:
```bash
sudo snap get pihole-by-rajannpatel ftl.misc.privacylevel
```

**Expected Output**:
```text
custom_val
```

---

##### `ftl.misc.readOnly`

**Type**: Boolean

**Default**: `false`

**Description**: Put configuration into read-only mode. This will prevent any changes to the configuration file via the API or CLI. This setting useful when a configuration is to be forced/modified by some third-party application (like infrastructure-as-code providers) and should not be changed by any means.

**Set Command**:
```bash
sudo snap set pihole-by-rajannpatel ftl.misc.readOnly=true
```

**Get Command**:
```bash
sudo snap get pihole-by-rajannpatel ftl.misc.readOnly
```

**Expected Output**:
```text
true
```

---

---

<a name="debugging-settings"></a>
#### Debugging settings

Granular debugging selectors to output specific logs.

##### `ftl.debug.aliasclients`

**Type**: Boolean

**Default**: `false`

**Description**: Log information related to alias-client processing.

**Set Command**:
```bash
sudo snap set pihole-by-rajannpatel ftl.debug.aliasclients=true
```

**Get Command**:
```bash
sudo snap get pihole-by-rajannpatel ftl.debug.aliasclients
```

**Expected Output**:
```text
true
```

---

##### `ftl.debug.all`

**Type**: Boolean

**Default**: `false`

**Description**: Set all debug flags at once. This is a convenience option to enable all debug flags at once. Note that this option is not persistent, setting it to true will enable all *remaining* debug flags but unsetting it will disable *all* debug flags.

**Set Command**:
```bash
sudo snap set pihole-by-rajannpatel ftl.debug.all=true
```

**Get Command**:
```bash
sudo snap get pihole-by-rajannpatel ftl.debug.all
```

**Expected Output**:
```text
true
```

---

##### `ftl.debug.api`

**Type**: Boolean

**Default**: `false`

**Description**: Print extra debugging information concerning API calls. This includes the request, the request parameters, and the internal details about how the algorithms decide which data to present and in what form. This very verbose output should only be used when debugging specific API issues and can be helpful, e.g., when a client cannot connect due to an obscure API error. Furthermore, this setting enables logging of all API requests (auth log) and details about user authentication attempts.

**Set Command**:
```bash
sudo snap set pihole-by-rajannpatel ftl.debug.api=true
```

**Get Command**:
```bash
sudo snap get pihole-by-rajannpatel ftl.debug.api
```

**Expected Output**:
```text
true
```

---

##### `ftl.debug.arp`

**Type**: Boolean

**Default**: `false`

**Description**: Print information about ARP table processing: How long did parsing take, whether read MAC addresses are valid, and if the macvendor.db file exists.

**Set Command**:
```bash
sudo snap set pihole-by-rajannpatel ftl.debug.arp=true
```

**Get Command**:
```bash
sudo snap get pihole-by-rajannpatel ftl.debug.arp
```

**Expected Output**:
```text
true
```

---

##### `ftl.debug.caps`

**Type**: Boolean

**Default**: `false`

**Description**: Print information about capabilities granted to the pihole-FTL process. The current capabilities are printed on receipt of SIGHUP, i.e., the current set of capabilities can be queried without restarting pihole-FTL (by setting DEBUG_CAPS=true and thereafter sending killall -HUP pihole-FTL).

**Set Command**:
```bash
sudo snap set pihole-by-rajannpatel ftl.debug.caps=true
```

**Get Command**:
```bash
sudo snap get pihole-by-rajannpatel ftl.debug.caps
```

**Expected Output**:
```text
true
```

---

##### `ftl.debug.clients`

**Type**: Boolean

**Default**: `false`

**Description**: Log various important client events such as change of interface (e.g., client switching from WiFi to wired or VPN connection), as well as extensive reporting about how clients were assigned to its groups.

**Set Command**:
```bash
sudo snap set pihole-by-rajannpatel ftl.debug.clients=true
```

**Get Command**:
```bash
sudo snap get pihole-by-rajannpatel ftl.debug.clients
```

**Expected Output**:
```text
true
```

---

##### `ftl.debug.config`

**Type**: Boolean

**Default**: `false`

**Description**: Print config parsing details

**Set Command**:
```bash
sudo snap set pihole-by-rajannpatel ftl.debug.config=true
```

**Get Command**:
```bash
sudo snap get pihole-by-rajannpatel ftl.debug.config
```

**Expected Output**:
```text
true
```

---

##### `ftl.debug.database`

**Type**: Boolean

**Default**: `false`

**Description**: Print debugging information about database actions. This prints performed SQL statements as well as some general information such as the time it took to store the queries and how many have been saved to the database.

**Set Command**:
```bash
sudo snap set pihole-by-rajannpatel ftl.debug.database=true
```

**Get Command**:
```bash
sudo snap get pihole-by-rajannpatel ftl.debug.database
```

**Expected Output**:
```text
true
```

---

##### `ftl.debug.dnssec`

**Type**: Boolean

**Default**: `false`

**Description**: Print information about DNSSEC activity

**Set Command**:
```bash
sudo snap set pihole-by-rajannpatel ftl.debug.dnssec=true
```

**Get Command**:
```bash
sudo snap get pihole-by-rajannpatel ftl.debug.dnssec
```

**Expected Output**:
```text
true
```

---

##### `ftl.debug.edns0`

**Type**: Boolean

**Default**: `false`

**Description**: Print debugging information about received EDNS(0) data.

**Set Command**:
```bash
sudo snap set pihole-by-rajannpatel ftl.debug.edns0=true
```

**Get Command**:
```bash
sudo snap get pihole-by-rajannpatel ftl.debug.edns0
```

**Expected Output**:
```text
true
```

---

##### `ftl.debug.events`

**Type**: Boolean

**Default**: `false`

**Description**: Log information regarding FTL's embedded event handling queue.

**Set Command**:
```bash
sudo snap set pihole-by-rajannpatel ftl.debug.events=true
```

**Get Command**:
```bash
sudo snap get pihole-by-rajannpatel ftl.debug.events
```

**Expected Output**:
```text
true
```

---

##### `ftl.debug.extra`

**Type**: Boolean

**Default**: `false`

**Description**: Temporary flag that may print additional information. This debug flag is meant to be used whenever needed for temporary investigations. The logged content may change without further notice at any time.

**Set Command**:
```bash
sudo snap set pihole-by-rajannpatel ftl.debug.extra=true
```

**Get Command**:
```bash
sudo snap get pihole-by-rajannpatel ftl.debug.extra
```

**Expected Output**:
```text
true
```

---

##### `ftl.debug.flags`

**Type**: Boolean

**Default**: `false`

**Description**: Print flags of queries received by the DNS hooks. Only effective when DEBUG_QUERIES is enabled as well.

**Set Command**:
```bash
sudo snap set pihole-by-rajannpatel ftl.debug.flags=true
```

**Get Command**:
```bash
sudo snap get pihole-by-rajannpatel ftl.debug.flags
```

**Expected Output**:
```text
true
```

---

##### `ftl.debug.gc`

**Type**: Boolean

**Default**: `false`

**Description**: Print information about garbage collection (GC): What is to be removed, how many have been removed and how long did GC take.

**Set Command**:
```bash
sudo snap set pihole-by-rajannpatel ftl.debug.gc=true
```

**Get Command**:
```bash
sudo snap get pihole-by-rajannpatel ftl.debug.gc
```

**Expected Output**:
```text
true
```

---

##### `ftl.debug.helper`

**Type**: Boolean

**Default**: `false`

**Description**: Log information about script helpers, e.g., due to dhcp-script.

**Set Command**:
```bash
sudo snap set pihole-by-rajannpatel ftl.debug.helper=true
```

**Get Command**:
```bash
sudo snap get pihole-by-rajannpatel ftl.debug.helper
```

**Expected Output**:
```text
true
```

---

##### `ftl.debug.inotify`

**Type**: Boolean

**Default**: `false`

**Description**: Debug monitoring of /etc/pihole filesystem events

**Set Command**:
```bash
sudo snap set pihole-by-rajannpatel ftl.debug.inotify=true
```

**Get Command**:
```bash
sudo snap get pihole-by-rajannpatel ftl.debug.inotify
```

**Expected Output**:
```text
true
```

---

##### `ftl.debug.locks`

**Type**: Boolean

**Default**: `false`

**Description**: Print information about shared memory locks. Messages will be generated when waiting, obtaining, and releasing a lock.

**Set Command**:
```bash
sudo snap set pihole-by-rajannpatel ftl.debug.locks=true
```

**Get Command**:
```bash
sudo snap get pihole-by-rajannpatel ftl.debug.locks
```

**Expected Output**:
```text
true
```

---

##### `ftl.debug.netlink`

**Type**: Boolean

**Default**: `false`

**Description**: Print information about netlink communication and parsing

**Set Command**:
```bash
sudo snap set pihole-by-rajannpatel ftl.debug.netlink=true
```

**Get Command**:
```bash
sudo snap get pihole-by-rajannpatel ftl.debug.netlink
```

**Expected Output**:
```text
true
```

---

##### `ftl.debug.networking`

**Type**: Boolean

**Default**: `false`

**Description**: Prints a list of the detected interfaces on the startup of pihole-FTL. Also, prints whether these interfaces are IPv4 or IPv6 interfaces.

**Set Command**:
```bash
sudo snap set pihole-by-rajannpatel ftl.debug.networking=true
```

**Get Command**:
```bash
sudo snap get pihole-by-rajannpatel ftl.debug.networking
```

**Expected Output**:
```text
true
```

---

##### `ftl.debug.ntp`

**Type**: Boolean

**Default**: `false`

**Description**: Print information about NTP synchronization

**Set Command**:
```bash
sudo snap set pihole-by-rajannpatel ftl.debug.ntp=true
```

**Get Command**:
```bash
sudo snap get pihole-by-rajannpatel ftl.debug.ntp
```

**Expected Output**:
```text
true
```

---

##### `ftl.debug.overtime`

**Type**: Boolean

**Default**: `false`

**Description**: Print information about overTime memory operations, such as initializing or moving overTime slots.

**Set Command**:
```bash
sudo snap set pihole-by-rajannpatel ftl.debug.overtime=true
```

**Get Command**:
```bash
sudo snap get pihole-by-rajannpatel ftl.debug.overtime
```

**Expected Output**:
```text
true
```

---

##### `ftl.debug.performance`

**Type**: Boolean

**Default**: `false`

**Description**: Log gravity lookup and FTL DNS cache performance statistics every 5 minutes. For each operation type (gravity, antigravity, denylist, allowlist), reports the call count, average and maximum latency, and percentage of slow queries (>1 ms). Also reports the FTL cache hit/miss ratio, indicating how often gravity.db is queried at all.

**Set Command**:
```bash
sudo snap set pihole-by-rajannpatel ftl.debug.performance=true
```

**Get Command**:
```bash
sudo snap get pihole-by-rajannpatel ftl.debug.performance
```

**Expected Output**:
```text
true
```

---

##### `ftl.debug.queries`

**Type**: Boolean

**Default**: `false`

**Description**: Print extensive query information (domains, types, replies, etc.). This has always been part of the legacy debug mode of pihole-FTL.

**Set Command**:
```bash
sudo snap set pihole-by-rajannpatel ftl.debug.queries=true
```

**Get Command**:
```bash
sudo snap get pihole-by-rajannpatel ftl.debug.queries
```

**Expected Output**:
```text
true
```

---

##### `ftl.debug.regex`

**Type**: Boolean

**Default**: `false`

**Description**: Controls if FTLDNS should print extended details about regex matching into FTL.log.

**Set Command**:
```bash
sudo snap set pihole-by-rajannpatel ftl.debug.regex=true
```

**Get Command**:
```bash
sudo snap get pihole-by-rajannpatel ftl.debug.regex
```

**Expected Output**:
```text
true
```

---

##### `ftl.debug.reserved`

**Type**: Boolean

**Default**: `false`

**Description**: Reserved debug flag

**Set Command**:
```bash
sudo snap set pihole-by-rajannpatel ftl.debug.reserved=true
```

**Get Command**:
```bash
sudo snap get pihole-by-rajannpatel ftl.debug.reserved
```

**Expected Output**:
```text
true
```

---

##### `ftl.debug.resolver`

**Type**: Boolean

**Default**: `false`

**Description**: Extensive information about hostname resolution like which DNS servers are used in the first and second hostname resolving tries (only affecting internally generated PTR queries).

**Set Command**:
```bash
sudo snap set pihole-by-rajannpatel ftl.debug.resolver=true
```

**Get Command**:
```bash
sudo snap get pihole-by-rajannpatel ftl.debug.resolver
```

**Expected Output**:
```text
true
```

---

##### `ftl.debug.shmem`

**Type**: Boolean

**Default**: `false`

**Description**: Print information about shared memory buffers. Messages are either about creating or enlarging shmem objects or string injections.

**Set Command**:
```bash
sudo snap set pihole-by-rajannpatel ftl.debug.shmem=true
```

**Get Command**:
```bash
sudo snap get pihole-by-rajannpatel ftl.debug.shmem
```

**Expected Output**:
```text
true
```

---

##### `ftl.debug.status`

**Type**: Boolean

**Default**: `false`

**Description**: Print information about status changes for individual queries. This can be useful to identify unexpected unknown queries.

**Set Command**:
```bash
sudo snap set pihole-by-rajannpatel ftl.debug.status=true
```

**Get Command**:
```bash
sudo snap get pihole-by-rajannpatel ftl.debug.status
```

**Expected Output**:
```text
true
```

---

##### `ftl.debug.timing`

**Type**: Boolean

**Default**: `false`

**Description**: Print timing information from various parts of FTL

**Set Command**:
```bash
sudo snap set pihole-by-rajannpatel ftl.debug.timing=true
```

**Get Command**:
```bash
sudo snap get pihole-by-rajannpatel ftl.debug.timing
```

**Expected Output**:
```text
true
```

---

##### `ftl.debug.tls`

**Type**: Boolean

**Default**: `false`

**Description**: Print extra debugging information about TLS connections. This includes the TLS version, the cipher suite, the certificate chain and much more. This very verbose output should only be used when debugging specific TLS issues and can be helpful, e.g., when a client cannot connect due to an obscure TLS error as modern browsers do not provide much information about the underlying TLS connection and most often give only very generic error messages without much/any underlying technical information.

**Set Command**:
```bash
sudo snap set pihole-by-rajannpatel ftl.debug.tls=true
```

**Get Command**:
```bash
sudo snap get pihole-by-rajannpatel ftl.debug.tls
```

**Expected Output**:
```text
true
```

---

##### `ftl.debug.vectors`

**Type**: Boolean

**Default**: `false`

**Description**: FTL uses dynamically allocated vectors for various tasks. This config option enables extensive debugging information such as information about allocation, referencing, deletion, and appending.

**Set Command**:
```bash
sudo snap set pihole-by-rajannpatel ftl.debug.vectors=true
```

**Get Command**:
```bash
sudo snap get pihole-by-rajannpatel ftl.debug.vectors
```

**Expected Output**:
```text
true
```

---

##### `ftl.debug.webserver`

**Type**: Boolean

**Default**: `false`

**Description**: Debug monitoring of the webserver (CivetWeb) events

**Set Command**:
```bash
sudo snap set pihole-by-rajannpatel ftl.debug.webserver=true
```

**Get Command**:
```bash
sudo snap get pihole-by-rajannpatel ftl.debug.webserver
```

**Expected Output**:
```text
true
```

---

<!-- vale on -->

---

<a name="examples-snap-set"></a>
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

<a name="retrieving-configuration-snap-get"></a>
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

---

<a name="validation"></a>
### Validation

Because the snap leverages `pihole-FTL --config` internally to apply these settings, FTL will strictly validate your inputs. By delegating directly to upstream FTL, the snap enforces a rigid validation contract:

* **Type Enforcement**
   
   If you attempt to set an invalid data type (e.g., passing a string to an integer field like `ftl.dns.port="abc"`), FTL will reject it with a non-zero exit code. The snap hook will see this failure and gracefully abort the `snap set` transaction before any changes are committed.

* **Bounds and Logic Checking**
   
   Invalid transitions are actively blocked. For example, setting `ftl.dns.port=-1` will be rejected by FTL because its internal schema strictly bounds the port between `1` and `65535`.

---

<a name="state-synchronization-bidirectional"></a>
### State synchronization (bidirectional)

The absolute source-of-truth for the running daemon is the configuration file itself (`/var/snap/pihole-by-rajannpatel/current/etc/pihole/pihole.toml`).

The configuration mechanism supports **bidirectional synchronization**. Settings set via `snap set` are automatically written to `pihole.toml`. Conversely, if you modify settings directly in `pihole.toml` or via the Pi-hole Web Admin interface, those updates are automatically synchronized back to the snap's `snapctl` property store (which can be read using `snap get`) during service startup and snap upgrades.

This eliminates conflict reconciliation issues and makes it safe to manage your configuration through either the command line (`snap set`), the Web Admin UI, or direct file editing.

---

<a name="defaults-and-schema-versioning-and-migration"></a>
### Defaults and schema (versioning and migration)

To ensure enterprise-grade configuration governance and long-term operational stability, the Pi-hole snap does not attempt to replicate or hardcode the configuration schema. Instead, it relies on the machine-readable schema embedded directly inside the `pihole-FTL` C binary, supplemented by snap-level hooks.

When the snap is first installed, it seeds an empty `pihole.toml` file. Upon starting, the daemon detects the empty file and populates it with its own internal, version-controlled safe defaults. 

This architecture guarantees safe backward compatibility and automated schema migration during snap refreshes:

* **Snap-Level Key Migration**
   
   The snap's `configure` hook automatically detects and translates deprecated or renamed snap-specific keys (e.g. `dns.dnssec` -> `dns.dnssec_enabled`) inside `snapctl` before applying them to the daemon.

* **FTL-Level Schema Management**
   
   If a background snap update pulls in a new upstream release of FTL containing new configuration keys, FTL will automatically read the older TOML file, safely inject the new keys with their default values, and rewrite the file.

* **Deprecated Keys**
   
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
