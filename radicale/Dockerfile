# Radicale runs as UID/GID 1000 in the upstream image.
# Install only non-secret configuration at build time; credentials stay outside.
FROM ghcr.io/kozea/radicale:stable

USER root
COPY --chown=1000:1000 config /etc/radicale/config
RUN chmod 0644 /etc/radicale/config
USER 1000:1000
