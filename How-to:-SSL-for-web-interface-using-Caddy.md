This guide explains how to secure the Pi-hole web admin console with SSL/TLS using Caddy as a reverse proxy. Because both Pi-hole and Caddy run inside strictly confined [snaps](https://snapcraft.io/store), this workflow operates identically on [Ubuntu LTS](https://ubuntu.com/) and [Ubuntu Core](https://ubuntu.com/core).

<details>
<summary>&ensp;TABLE OF CONTENTS<br><sup>&emsp;&ensp;&thinsp;&thinsp;CLICK TO EXPAND</sup><br></summary>

- **[Prerequisites](#prerequisites)**<br><sub>Required snap packages</sub><br>
- **[Reconfigure Pi-hole](#reconfigure-pi-hole)**<br><sub>Port binding and config database</sub><br>
- **[Prepare the Caddyfile](#prepare-the-caddyfile)**<br><sub>Challenges and domain blueprints</sub><br>
- **[Adapt and apply configuration](#adapt-and-apply-configuration)**<br><sub>JSON ingestion and hot reloads</sub><br>
- **[Verification](#verification)**<br><sub>Verify service status and HTTPS</sub><br>

</details>

---

<a name="prerequisites"></a>
## Prerequisites

Ensure you have both the Pi-hole and Caddy snaps installed on your target system:
```bash
sudo snap install pihole-by-rajannpatel
sudo snap install caddy
```

---

<a name="reconfigure-pi-hole"></a>
## Reconfigure Pi-hole

By default, Pi-hole binds to port 80 on all network interfaces. To avoid port conflicts with Caddy (which binds to ports 80 and 443 to handle SSL validation and redirection), you must configure Pi-hole to listen only on localhost on a non-standard port.

> [!IMPORTANT]
> Rebind Pi-hole before starting Caddy. If both snaps try to listen on port 80,
> one service will fail and certificate issuance can fail with misleading
> validation errors.

Rather than editing configuration files on the filesystem, use the snap configuration database to update the setting. The snap's `configure` hook will automatically rewrite `pihole.toml` and restart the daemon to apply the change:

```bash
# Set Pi-hole web interface to bind strictly to localhost on port 8080
sudo snap set pihole-by-rajannpatel ftl.webserver.port=8080
```

---

<a name="prepare-the-caddyfile"></a>
## Prepare the Caddyfile

Create a standard text configuration file named `Caddyfile` in your home directory (e.g., `~/Caddyfile`), which is fully writable on both Ubuntu LTS and Ubuntu Core. Since Ubuntu Core does not include a text editor by default, you can redirect multi-line input directly from the terminal (using `cat << 'EOF'`) to create the file.

Choose the configuration blueprint below that matches your network environment:

* **Public Domain (Let's Encrypt / ZeroSSL)**
  
   Use this option if you own a public domain name pointing to this server. Caddy manages SSL/TLS certificates automatically (including automatic retrieval, installation, and auto-renewal).
   
   Depending on your network topology, choose one of the following challenge types to obtain the certificate:
   
   #### Option A: HTTP/TLS-ALPN Challenges (Standard)
   If your server is publicly accessible from the internet on ports 80 and 443, Caddy will automatically complete HTTP-01 and TLS-ALPN-01 challenges. Run the following command to create the Caddyfile:

   > [!WARNING]
   > Use this option only when the host is intentionally reachable from the
   > public internet on ports 80 and 443. Firewalls, carrier-grade NAT, or
   > private-only addresses will prevent HTTP/TLS-ALPN validation.

   ```bash
   cat << 'EOF' > ~/Caddyfile
   pihole.example.com {
       # Specify your email to register with Let's Encrypt
       tls email@example.com
       
       reverse_proxy 127.0.0.1:8080
   }
   EOF
   ```
   
   #### Option B: DNS Challenge (Wildcard or Private/Firewalled Server)
   If your server is behind a firewall (not exposed to the public internet) or you want to request a wildcard certificate, you can use the DNS-01 challenge.
   
   > [!IMPORTANT]
   > DNS-01 requires a Caddy build that includes your DNS provider's plugin
   > module (for example Cloudflare, Route 53, or GoDaddy). Keep DNS API tokens
   > out of committed files and pass them as runtime environment secrets.
   
   ```bash
   cat << 'EOF' > ~/Caddyfile
   pihole.example.com {
       tls {
           # Specify your DNS provider and API credentials
           dns cloudflare {env.CLOUDFLARE_API_TOKEN}
       }
       
       reverse_proxy 127.0.0.1:8080
   }
   EOF
   ```

   #### Option C: Let's Encrypt Staging (For Testing & Avoiding Rate Limits)
   To test your configuration without hitting Let's Encrypt production rate limits, you can explicitly configure Caddy to use the Let's Encrypt staging ACME directory:
   
   ```bash
   cat << 'EOF' > ~/Caddyfile
   pihole.example.com {
       tls {
           issuer acme {
               dir https://acme-staging-v02.api.letsencrypt.org/directory
               email email@example.com
           }
       }
       
       reverse_proxy 127.0.0.1:8080
   }
   EOF
   ```

   > [!TIP]
   > **Auto-Renewal**: Caddy automatically enables auto-renewal for Let's Encrypt certificates. By default, Caddy attempts to renew certificates when they have 30 days of validity remaining. No cron jobs or systemd timers are needed.

* **Local Domain (Internal CA)**
  
   Use this option if you access Pi-hole using a local domain (e.g. `pihole.local`). Caddy will act as an internal Certificate Authority to issue self-signed certificates. Run the following command to create the file:
   ```bash
   cat << 'EOF' > ~/Caddyfile
   pihole.local {
       tls internal
       reverse_proxy 127.0.0.1:8080
   }
   EOF
   ```
   
> [!NOTE]
> When using `tls internal`, your browser will flag the connection as untrusted by default. To resolve this, you must export Caddy's root CA certificate from `/var/snap/caddy/common/caddy/pki/authorities/local/root.crt` and install it as a trusted root certificate authority on your client devices.

---

<a name="adapt-and-apply-configuration"></a>
## Adapt and apply configuration

Because the Caddy snap runs within a strict security sandbox on Ubuntu Core and LTS, it stores and consumes configuration via the snap configuration database in JSON format. Rather than manually writing complex JSON, you can use Caddy's built-in `adapt` utility to convert and apply your `Caddyfile` in a single command:

```bash
# Pass the adapted Caddyfile configuration directly into caddy's config property
sudo cp /home/ubuntu/Caddyfile /var/snap/caddy/current/Caddyfile
sudo /snap/bin/caddy fmt --overwrite /var/snap/caddy/current/Caddyfile
sudo snap set caddy config="$(sudo /snap/bin/caddy adapt --config /var/snap/caddy/current/Caddyfile)"
```

Upon setting this property, the Caddy snap wrapper will automatically ingest the JSON payload, apply it to the running daemon, and initiate a hot reload (without dropping active connections).

The Caddy service is not enabled, configure it to run automatically at system boot:

```bash
# Enable and start the Caddy background service
sudo snap start --enable caddy.server
```

---

<a name="verification"></a>
## Verification

1. Check the status of the Caddy snap to ensure it is running:
   ```bash
   snap services caddy
   ```
2. Open your web browser and navigate to your secure domain:
   `https://pihole.example.com/admin` (or `https://pihole.local/admin` if using the internal CA).
