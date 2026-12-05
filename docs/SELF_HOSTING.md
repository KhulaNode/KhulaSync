# KhulaSync self-hosting

KhulaSync is built from this repository and is intended to run as a separately
configured instance for each client. Each instance can have its own public
domain, product name, logo, colours, email sender and support/legal links.

## Dokploy

Create a Dokploy Compose application from the desired KhulaSync repository and
branch. Select `docker-compose.build.yml` as the Compose file and build from
source. Route the web service to container port `4000` and attach the hostname
for that instance with HTTPS enabled at the proxy.

Provide these values to the `tymeslot` application container through the
deployment's environment configuration. The current Compose file forwards a
project-root `.env` through `env_file`; ensure Dokploy makes that file available
to Compose or adapt `env_file` to the environment-file mechanism used by the
Dokploy project. Keep secrets out of Git:

```dotenv
PHX_HOST=bookings.example.com
URL_SCHEME=https
SECRET_KEY_BASE=<unique-random-secret>
POSTGRES_PASSWORD=<unique-random-password>
EMAIL_ADAPTER=smtp
EMAIL_FROM_NAME=KhulaSync
EMAIL_FROM_ADDRESS=noreply@example.com
SMTP_HOST=smtp.example.com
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

Keep the `tymeslot_data` and `tymeslot_pg` volumes attached to their services
between redeployments. They hold uploads/application data and PostgreSQL data.
Back them up before upgrades, and retain the same `SECRET_KEY_BASE` and
`DATA_ENCRYPTION_KEY` values across restarts. See [README-Docker.md](../README-Docker.md)
for additional database, encryption, SMTP and operations notes inherited from
the upstream deployment guide.

## Per-instance branding

The application defaults to KhulaSync. Set any of these optional variables to
brand an instance for a client; unset variables use the supplied KhulaSync
assets and values.

```dotenv
BRAND_NAME=Client Product
BRAND_TAGLINE=Scheduling that works for you
BRAND_LOGO_PATH=/images/brand/logo-with-text.png
BRAND_ICON_PATH=/images/brand/icon.png
BRAND_OG_IMAGE_PATH=/images/brand/og-image.png
BRAND_ACCENT=#14ABBC
BRAND_SUPPORT_URL=https://client.example.com/support
BRAND_TERMS_URL=https://client.example.com/terms
BRAND_PRIVACY_URL=https://client.example.com/privacy
```

Logo, icon and Open Graph paths can point to assets served by the instance or
to absolute HTTPS image URLs. For uploaded email logo and email-specific
branding, use the instance's admin settings. The default email brand name
follows `BRAND_NAME` until changed in those settings.

## Radicale

The source-build Compose file builds a small Radicale image from
`radicale/Dockerfile`. Its non-secret `radicale/config` is copied into the
image with ownership for the upstream non-root Radicale user (UID/GID 1000).
Do not bind-mount the host configuration over it: doing so replaces the
image's ownership/permissions with those of the host file.

**Before first deployment**, create a hashed htpasswd file at
`radicale/users` on the deployment host (or in the Dokploy checkout).
The repository ignores this file and it must not be committed or baked into
the image. On a Linux host with `htpasswd` installed, run:

```bash
htpasswd -B -c radicale/users your-username
chmod 0644 radicale/users
```

Use a unique strong password. The file must be *readable by the non-root
Radicale process*; UID 1000 inside the container needs access through the bind
mount. For a stricter permission mode, chown the host file to UID 1000 and use
`chmod 0600 radicale/users` (verify UID mapping if running rootless Docker).
Never run Radicale as root to work around a file permissions error.

A fresh deployment intentionally fails when `radicale/users` is missing,
instead of silently creating an unusable directory. If an earlier deployment
created `radicale/users` as a directory, remove that directory only after
confirming it contains no user data, then create the htpasswd file.

The service has no published host port. From KhulaSync on the same internal
Compose network, use:

```text
http://radicale:5232/
```

Do not attach a public domain or reverse-proxy route to Radicale. Back up
both the persistent Radicale collection volume and the separately managed
htpasswd file. Changing authentication from `plain` to `autodetect` requires
recreating any existing plaintext-password entries as hashed entries.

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
