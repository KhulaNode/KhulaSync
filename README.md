<p align="center">
  <img src="./priv/static/images/brand/logo-with-text.svg" alt="KhulaSync" height="100" />
</p>

<h3 align="center">Scheduling that works for you.</h3>

<p align="center">
  A self-hosted scheduling platform for teams and independent businesses.
  Deploy it on your infrastructure and use a domain and brand that fit your organisation.
</p>

KhulaSync is a rebranded fork of [Tymeslot](https://github.com/Tymeslot/tymeslot),
an open-source scheduling application. This repository keeps the upstream
application's core scheduling capabilities while adding KhulaSync branding and
deployment configuration for independent, client-specific instances.

## Features

- Public booking pages, multiple themes, embeddable booking widgets and booking management.
- Calendar availability and synchronization with Google, Outlook, iCloud and CalDAV servers, including Radicale.
- Automated confirmations, reminders, rescheduling and cancellation emails.
- Optional video meeting integrations, payments, webhooks and OAuth/OIDC sign-in.
- Per-instance product name, logo, colours, tagline, support and legal links.
- Separate domains and branding can be configured for separate client deployments.

## Deploy with Dokploy

1. Create an application in Dokploy from this repository and select the branch to deploy.
2. Use `docker-compose.build.yml` as the Compose file. Configure the `tymeslot` service's public domain to route to container port `4000` with HTTPS enabled.
3. Set the required environment variables in the deployment's environment configuration:

   ```dotenv
   PHX_HOST=bookings.example.com
   URL_SCHEME=https
   SECRET_KEY_BASE=<generated-secret>
   POSTGRES_PASSWORD=<generated-password>
   EMAIL_ADAPTER=smtp
   EMAIL_FROM_NAME=KhulaSync
   EMAIL_FROM_ADDRESS=noreply@example.com
   SMTP_HOST=smtp.example.com
   SMTP_PORT=587
   SMTP_USERNAME=<smtp-user>
   SMTP_PASSWORD=<smtp-password>
   ```

   Generate independent secrets with `openssl rand -base64 64` for
   `SECRET_KEY_BASE` and `openssl rand -base64 32` for `POSTGRES_PASSWORD`.
4. Configure instance branding as needed. The defaults are KhulaSync; each deployment can override them independently:

   ```dotenv
   BRAND_NAME=KhulaSync
   BRAND_TAGLINE=Scheduling that works for you
   BRAND_LOGO_PATH=/images/brand/logo-with-text.png
   BRAND_ICON_PATH=/images/brand/icon.png
   BRAND_OG_IMAGE_PATH=/images/brand/og-image.png
   BRAND_ACCENT=#14ABBC
   BRAND_SUPPORT_URL=https://example.com/support
   BRAND_TERMS_URL=https://example.com/terms
   BRAND_PRIVACY_URL=https://example.com/privacy
   ```

5. Deploy and check `/healthcheck`. The first registered account on a fresh database is the administrator.

The included Radicale service is for private CalDAV use. Connect from the app
using `http://radicale:5232/`; do not add a public Dokploy domain or proxy route
for it. Set `PHX_HOST` to the public hostname for this instance. A separate
client deployment uses its own hostname and branding environment values.

See [self-hosting and Dokploy notes](docs/SELF_HOSTING.md) for deployment
details, backup guidance and configuration. The upstream-derived Docker guide
is available in [README-Docker.md](README-Docker.md).

## Local development

Install Elixir and Erlang/OTP versions specified by the project, then:

```bash
cp .env.example .env
# Set the required values in .env, then:
mix setup
mix phx.server
```

The development server is available at <http://localhost:4000>. See
[`.env.example`](.env.example) for the full configuration reference.

## Upstream attribution and licence

KhulaSync is derived from [Tymeslot](https://github.com/Tymeslot/tymeslot).
The upstream source authors and contributors retain their applicable
copyrights. This fork preserves the upstream [GNU Affero General Public
License v3](LICENSE) and notices. If you modify and provide this software for
network use, review the AGPLv3 terms, including the source-offer requirements
in section 13.

The Tymeslot name and logo are trademarks of their owner and are not part of
the AGPL grant. KhulaSync uses its own name and branding; see
[`TRADEMARK.md`](TRADEMARK.md) for the upstream policy.
