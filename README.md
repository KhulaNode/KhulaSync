# The Don Transportation Services booking instance

This branch (`feat/don-transportation-branding`) derives from KhulaSync commit
`36c4025ab`. It applies the supplied Don identity to the existing scheduling app.

- Name: The Don Transportation Services
- Tagline: Your delivery · Our priority · Your satisfaction
- Palette: signature black `#101010`, prestige gold `#D5A329`, metallic gold
  `#896009`, light gold `#F5D77C`, white and off-white `#F8F7F4`.
- Metallic gold is used for buttons and links on white for readable contrast.
- Contact: 061 795 3186 / info@thedontransportationservices.co.za
- Original supplied artwork is in `don-transportation-services-branding/`;
  runtime copies are in `priv/static/images/don/`.

## Isolated local review

```bash
docker compose --env-file .env.don.local -f docker-compose.don-local.yml up -d --build
```

Requires the local, ignored `.env.don.local` file, including a nonempty
`RADICALE_PASSWORD` shared by the app and Radicale. App: http://localhost:4010.
The preview uses separate database,
upload and Radicale volumes, with no connection to the existing KhulaSync data.
SMTP uses the FounderMail settings in `.env.don.local`. No Mailpit service is used.
The first signup becomes the administrator. Use test addresses when reviewing.


The local review fixture is available at http://localhost:4010/don-transportation.
It offers a sample **Transport consultation**, not a transport order workflow.
The review account credentials are stored locally in
`/tmp/don-review-credentials.json` (excluded from this repository).

Runtime brand variables listed below still override the branch defaults.
Admin email-brand settings override email defaults; this matters if reusing an
existing database. No legal policy URLs are assumed. Public booking-page
palettes remain customisable; fresh pages default to the Don presets.

## Local validation completed

The Don Docker image built successfully. Browser checks covered signup, email
verification, login, onboarding, calendar connection, booking, rescheduling and
cancellation. Initial customer and organiser messages were captured in a temporary
Mailpit inbox before switching to FounderMail. External delivery remains untested. The cancelled event was removed from the
private Radicale calendar. Desktop and 390px mobile login/booking views were
checked for overflow and logo cropping. Runtime checks verified the email logo,
button contrast, static booking defaults and instance URLs. The manifest response
and its cache header were checked. The full upstream test suite was not run.

## KhulaSync foundation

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
2. Use `docker-compose.build.yml` as the Compose file. Configure the `don-khulasync` service's public domain to route to container port `4000` with HTTPS enabled.
3. Set the required environment variables in the deployment's environment configuration:

   ```dotenv
   PHX_HOST=bookings.example.com
   URL_SCHEME=https
   SECRET_KEY_BASE=<generated-secret>
   POSTGRES_PASSWORD=<generated-password>
   RADICALE_PASSWORD=<separate-generated-password>
   EMAIL_ADAPTER=smtp
   EMAIL_FROM_NAME="The Don Transportation Services"
   EMAIL_FROM_ADDRESS=noreply@example.com
   SMTP_HOST=smtp.example.com
   SMTP_PORT=587
   SMTP_USERNAME=<smtp-user>
   SMTP_PASSWORD=<smtp-password>
   ```

   Generate independent secrets with `openssl rand -base64 64` for
   `SECRET_KEY_BASE` and `openssl rand -base64 32` for `POSTGRES_PASSWORD`.
4. Configure instance branding as needed. This branch defaults to The Don Transportation Services; each deployment can override them independently:

   ```dotenv
   BRAND_NAME="The Don Transportation Services"
   BRAND_TAGLINE="Your delivery · Our priority · Your satisfaction"
   BRAND_LOGO_PATH=/images/don/logo.png
   BRAND_ICON_PATH=/images/don/logo.png
   BRAND_OG_IMAGE_PATH=/images/don/hero.png
   BRAND_ACCENT="#896009"
   BRAND_SUPPORT_URL=https://wa.me/27617953186
   # Set BRAND_TERMS_URL and BRAND_PRIVACY_URL when policies are available.
   ```

5. Deploy and check `/healthcheck`. The first registered account on a fresh database is the administrator.

The included Radicale service is for private CalDAV use. Connect from the app
using `http://don-radicale:5232/` with username `khulasync` and the deployment’s
`RADICALE_PASSWORD`; do not add a public Dokploy domain or proxy route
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
