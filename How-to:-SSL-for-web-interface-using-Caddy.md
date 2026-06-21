Secure the Pi-hole web interface with Caddy when the dashboard should be served over HTTPS. Caddy terminates TLS on ports `80` and `443`, then proxies requests to Pi-hole on localhost.

Run the commands in this guide on the host where the Pi-hole and Caddy snaps are installed.

<details>
<summary>&ensp;TABLE OF CONTENTS<br><sup>&emsp;&ensp;&thinsp;&thinsp;CLICK TO EXPAND</sup><br></summary>

- **[Install the required snaps](#install-the-required-snaps)**<br><sub>Install Pi-hole and Caddy</sub><br>
- **[Move Pi-hole to localhost](#move-pi-hole-to-localhost)**<br><sub>Free ports 80 and 443 for Caddy</sub><br>
- **[Create a Caddyfile](#create-a-caddyfile)**<br><sub>Select public or local TLS configuration</sub><br>
- **[Apply the Caddy configuration](#apply-the-caddy-configuration)**<br><sub>Adapt the Caddyfile into snap configuration</sub><br>
- **[Verify HTTPS access](#verify-https-access)**<br><sub>Check the service and open the dashboard</sub><br>

</details>

---

<a name="install-the-required-snaps"></a>

## Install the required snaps

Install Pi-hole and Caddy:

```bash
sudo snap install pihole-by-rajannpatel
sudo snap install caddy
```

---

<a name="move-pi-hole-to-localhost"></a>

## Move Pi-hole to localhost

Configure Pi-hole to listen on localhost port `8080` so Caddy can bind to ports `80` and `443`.

> [!IMPORTANT]
> Rebind Pi-hole before starting Caddy. If both snaps try to listen on port
> `80`, one service will fail and certificate issuance can fail with misleading
> validation errors.

Set the web server port:

```bash
sudo snap set pihole-by-rajannpatel ftl.webserver.port=8080
```

---

<a name="create-a-caddyfile"></a>

## Create a Caddyfile

Create `~/Caddyfile` with one of the following configurations.

For a public domain that can receive HTTP and TLS-ALPN validation on ports `80` and `443`:

```bash
cat << 'EOF' > ~/Caddyfile
pihole.example.com {
    tls email@example.com
    reverse_proxy 127.0.0.1:8080
}
EOF
```

For a private or local domain using Caddy internal certificates:

```bash
cat << 'EOF' > ~/Caddyfile
pihole.local {
    tls internal
    reverse_proxy 127.0.0.1:8080
}
EOF
```

For a public domain that requires DNS validation, use a Caddy build that includes the relevant DNS provider module:

```bash
cat << 'EOF' > ~/Caddyfile
pihole.example.com {
    tls {
        dns cloudflare {env.CLOUDFLARE_API_TOKEN}
    }

    reverse_proxy 127.0.0.1:8080
}
EOF
```

> [!NOTE]
> With `tls internal`, browsers do not trust the local certificate authority by
> default. Export `/var/snap/caddy/common/caddy/pki/authorities/local/root.crt`
> and install it as a trusted root certificate authority on client devices.

---

<a name="apply-the-caddy-configuration"></a>

## Apply the Caddy configuration

Copy the Caddyfile into the Caddy snap data directory:

```bash
sudo cp ~/Caddyfile /var/snap/caddy/current/Caddyfile
```

Format it:

```bash
sudo /snap/bin/caddy fmt --overwrite /var/snap/caddy/current/Caddyfile
```

Adapt the Caddyfile and store the generated JSON in snap configuration:

```bash
sudo snap set caddy config="$(sudo /snap/bin/caddy adapt --config /var/snap/caddy/current/Caddyfile)"
```

Enable and start the Caddy service:

```bash
sudo snap start --enable caddy.server
```

---

<a name="verify-https-access"></a>

## Verify HTTPS access

Check that Caddy is running:

```bash
snap services caddy
```

Open the secured web interface:

```text
https://pihole.example.com/admin
```

Use `https://pihole.local/admin` when using the internal certificate example.
