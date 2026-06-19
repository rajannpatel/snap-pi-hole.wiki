This page explains why Unbound is not bundled inside the Pi-hole snap and why it remains a separate companion resolver.

<details>
<summary>&ensp;TABLE OF CONTENTS<br><sup>&emsp;&ensp;&thinsp;&thinsp;CLICK TO EXPAND</sup><br></summary>

- **[Keep update lifecycles separate](#keep-update-lifecycles-separate)**<br><sub>Patch resolver vulnerabilities independently</sub><br>
- **[Preserve confinement boundaries](#preserve-confinement-boundaries)**<br><sub>Avoid combining resolver and filtering roles</sub><br>
- **[Avoid configuration coupling](#avoid-configuration-coupling)**<br><sub>Keep resolver policy outside the Pi-hole snap</sub><br>
- **[Align with upstream architecture](#align-with-upstream-architecture)**<br><sub>Treat Unbound as an optional companion service</sub><br>

</details>

---

<a name="keep-update-lifecycles-separate"></a>

## Keep update lifecycles separate

Unbound is an internet-facing recursive DNS resolver maintained independently from Pi-hole. Bundling it inside the Pi-hole snap would tie Unbound security updates to the Pi-hole snap build, test, publish, and refresh cycle.

Keeping Unbound separate allows the resolver to follow its own update source. On classic Linux systems, that is commonly the host operating system package stream. On Ubuntu Core, it can be another snap or an external resolver host. In either case, the recursive resolver can be patched without requiring a new Pi-hole snap revision.

---

<a name="preserve-confinement-boundaries"></a>

## Preserve confinement boundaries

Pi-hole and Unbound perform different network roles. Pi-hole filters client DNS requests and forwards allowed queries. Unbound performs recursive resolution and communicates with the wider DNS hierarchy.

Running both daemons inside one snap would combine their security boundaries. A vulnerability in the recursive resolver would then share the same package confinement context as Pi-hole's web interface, gravity database, and runtime configuration.

Keeping the resolver separate preserves a clearer boundary. Each service can have its own process identity, configuration, update source, and confinement profile.

---

<a name="avoid-configuration-coupling"></a>

## Avoid configuration coupling

Unbound deployments vary by policy. Operators may configure root hints, forwarding behavior, DNSSEC options, local zones, access controls, logging, and cache behavior differently depending on the network.

Bundling Unbound would require the Pi-hole snap to expose and maintain another daemon's configuration surface. It would also require additional layouts, wrapper logic, port ownership decisions, and service lifecycle handling.

Keeping Unbound outside the snap avoids coupling Pi-hole filtering configuration to recursive resolver policy.

---

<a name="align-with-upstream-architecture"></a>

## Align with upstream architecture

The upstream Pi-hole project treats Unbound as an optional companion service, not as part of the Pi-hole application itself. The snap follows that architecture.

Pi-hole can still use Unbound as an upstream resolver when an operator provides it separately. The Pi-hole snap is responsible for packaging and confining Pi-hole, while the recursive resolver remains an independently managed service.
