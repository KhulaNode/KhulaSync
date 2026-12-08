# Don Transportation Services self-hosting

KhulaSync is built from this repository and is intended to run as a separately
configured instance for each client. Each instance can have its own public
domain, product name, logo, colours, email sender and support/legal links.

## Dokploy

Create a Dokploy Compose application from the desired KhulaSync repository and
branch (`feat/don-transportation-branding` for Don). Select `docker-compose.build.yml` as the Compose file and build from
source. Route the `don-khulasync` service to container port `4000` and attach the hostname
for that instance with HTTPS enabled at the proxy.

Provide these values to the `don-khulasync` application container through the
deployment's environment configuration. The current Compose file forwards a
project-root `.env` through `env_file`. Enter the values in Dokploy’s Environment
editor and enable its `.env` file creation option if shown. Keep secrets out of Git:

```dotenv
PHX_HOST=bookings.example.com
URL_SCHEME=https
SECRET_KEY_BASE=<unique-random-secret>
POSTGRES_PASSWORD=<unique-random-password>
DATA_ENCRYPTION_KEY=<unique-base64-key>
EMAIL_ADAPTER=smtp
EMAIL_FROM_NAME="The Don Transportation Services"
EMAIL_FROM_ADDRESS=info@thedontransportationservices.co.za
SMTP_HOST=smtp.foundermail.mx
SMTP_PORT=587
SMTP_USERNAME=<smtp-user>
SMTP_PASSWORD=<smtp-password>
```

Generate strong secrets separately:

```bash
openssl rand -base64 64
openssl rand -base64 32
```

`PHX_HOST` is the hostname used to build verification, booking and other
absolute links. Set it to the public host without a scheme or path. Use
`URL_SCHEME=https` when the Dokploy proxy terminates TLS. The default websocket
allow-list is derived from `PHX_HOST`; set `WS_ALLOWED_ORIGINS` only when the
instance is intentionally served from additional origins.

The Compose file publishes no host ports. Dokploy attaches its proxy network to
the web service when you configure its domain. Containers, networks and volumes
use the Compose project namespace; no global container or volume names are pinned.
Keep the `don_app_data` and `don_pg_data` volumes attached to their services
between redeployments. They hold uploads/application data and PostgreSQL data.
Back them up before upgrades, and retain the same `SECRET_KEY_BASE` and
`DATA_ENCRYPTION_KEY` values across restarts. See [README-Docker.md](../README-Docker.md)
for additional database, encryption, SMTP and operations notes inherited from
the upstream deployment guide. Do not carry the local preview’s `URL_PORT=4010`,
`URL_SCHEME=http` or localhost-only `WS_ALLOWED_ORIGINS` into production. The
production URL uses HTTPS and port 443 by default.

## Per-instance branding

This branch defaults to The Don Transportation Services. The brand variables
are optional overrides; leaving them unset uses the supplied Don assets and copy.

```dotenv
BRAND_NAME="The Don Transportation Services"
BRAND_TAGLINE="Your delivery · Our priority · Your satisfaction"
BRAND_LOGO_PATH=/images/don/logo.png
BRAND_ICON_PATH=/images/don/logo.png
BRAND_OG_IMAGE_PATH=/images/don/hero.png
BRAND_ACCENT="#896009"
BRAND_SUPPORT_URL=https://client.example.com/support
BRAND_TERMS_URL=https://client.example.com/terms
BRAND_PRIVACY_URL=https://client.example.com/privacy
```

Logo, icon and Open Graph paths can point to assets served by the instance or
to absolute HTTPS image URLs. For uploaded email logo and email-specific
branding, use the instance's admin settings. The default email brand name
follows `BRAND_NAME` until changed in those settings.

## Radicale

The source-build Compose file builds Radicale with its configuration and
startup script included. No host configuration or users file is required.
On first startup UID/GID 1000 generates a random password and bcrypt
authentication file in the persistent `don_radicale_auth` volume. Subsequent
starts reuse them. The calendar volume is retained across redeployments. The app waits for the
Radicale listener’s health check before starting. This creates the server and
credentials, not a calendar or an account connection; those still need one-time
setup. A fresh Dokploy deployment gets a different password from the local preview.

Use the Dokploy Radicale container terminal to retrieve the password:

```sh
cat /var/lib/radicale/auth/password
```

Configure the CalDAV integration in KhulaSync manually:

- URL: http://don-radicale:5232/
- Username: khulasync
- Password: the generated password above

The `radicale` network alias is also retained so existing saved CalDAV URLs
continue to resolve after the service rename.

Do not publish Radicale's port or attach a public domain. Keep the password
private and back up both Radicale volumes securely. Existing collection
volumes must already be writable by UID 1000; an incorrectly owned existing
volume cannot be repaired by a non-root startup. Existing manually configured
credentials are not migrated automatically.

## Client deployments

For each client, deploy a separate instance with its own hostname, database
volume, secrets, email settings and `BRAND_*` values. This keeps each client's
domain and branding independent while the code remains shared. Maintain client
customizations in that client's deployment configuration or branch so updates
to the common KhulaSync branch can be applied deliberately.

## License and attribution

KhulaSync is derived from Tymeslot and retains its upstream attribution and
[GNU AGPLv3](../LICENSE). Review the license requirements before distributing
modified builds or operating them as a network service. See
[`TRADEMARK.md`](../TRADEMARK.md) for the upstream name and logo policy.

## SMTP attachment size

The Don Docker image generates a 300px email-only PNG from the supplied logo,
with a build-time size limit of 250 KB. Website images stay full resolution.
This prevents the stock inline logo from exceeding a 1 MB SMTP attachment limit.
Uploaded custom email logos use the existing admin image-resizing flow.

If SMTP reports `552 Attachments may total at most 1 MB`, rebuild and redeploy
this version, then resend verification after the circuit breaker’s five-minute
recovery window. SMTP login can succeed while message delivery is rejected for
attachment size; authentication alone does not validate message delivery.
