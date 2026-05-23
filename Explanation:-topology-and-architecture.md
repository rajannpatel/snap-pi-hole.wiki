This page provides visual topology diagrams illustrating how the [Pi-hole snap](https://snapcraft.io/pihole-by-rajannpatel) integrates with the host operating system and network.

<details>
<summary>&ensp;TABLE OF CONTENTS<br><sup>&emsp;&ensp;&thinsp;&thinsp;CLICK TO EXPAND</sup><br></summary>

- **[HOST OS INTEGRATION](#host-os-integration)**<br><sub>CONFINEMENT PATHS AND RUNTIME STATE</sub><br>
- **[NETWORK TRAFFIC FLOW](#network-traffic-flow)**<br><sub>DNS RESOLUTION AND PORT 53 INTERCEPTIONS</sub><br>

</details>

---

<a name="host-os-integration"></a>
## Host OS integration

The following diagram illustrates the strict isolation boundary between the host OS and the [snap](https://snapcraft.io/store). The `layout` directive in `snapcraft.yaml` transparently maps Pi-hole's hardcoded paths to the snap's writable directories.

```mermaid
graph TD
    subgraph Host OS
        snapd[snapd daemon]
        AA[AppArmor Kernel Module]
        Net[Host Network Stack]
    end

    subgraph Snap Sandbox [Pi-hole Snap Context]
        FTL[pihole-FTL Daemon]
        
        subgraph Read-Only Squashfs Mount
            Bin[bin/pihole-FTL]
            Scripts[opt/pihole/ scripts]
            Web[var/www/html/ admin UI]
        end
        
        subgraph Writable Data Mounts
            Config[/var/snap/pihole/current/etc/pihole/]
            Logs[/var/snap/pihole/common/var/log/pihole/]
        end
    end

    snapd -->|Spawns & Confines| FTL
    AA -.->|Enforces boundaries| FTL
    Bin --> FTL
    Scripts --> FTL
    FTL -->|Reads/Writes| Config
    FTL -->|Writes| Logs
    FTL <==>|network-bind Plug| Net

    style Host OS fill:#f9f9f9,stroke:#333,stroke-width:2px
    style Snap Sandbox fill:#e6f3ff,stroke:#0066cc,stroke-width:2px
    style Read-Only Squashfs Mount fill:#ffe6e6,stroke:#cc0000
    style Writable Data Mounts fill:#e6ffe6,stroke:#00cc00
```

<a name="network-traffic-flow"></a>
## Network traffic flow

When a client queries the network, the traffic bypasses Docker abstractions and hits the snap directly on the host interface via the `network-bind` plug.

```mermaid
sequenceDiagram
    participant Client as Local Network Client
    participant Host as Host Physical Interface (eth0)
    participant AA as AppArmor Filter
    participant FTL as pihole-FTL (Snap)
    participant Upstream as Upstream DNS (e.g., Quad9)

    Client->>Host: DNS Query (Port 53 UDP)
    Host->>AA: Route packet to listening socket
    AA-->>FTL: Allow (network-bind plug active)
    FTL->>FTL: Check gravity.db (Adlist)
    alt Domain Blocked
        FTL-->>Client: Return 0.0.0.0 (Blocked)
    else Domain Allowed
        FTL->>Upstream: Forward Query (Port 853 TLS)
        Upstream-->>FTL: Return IP Address
        FTL-->>Client: Return IP Address
    end
```
