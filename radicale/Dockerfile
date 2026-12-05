FROM ghcr.io/kozea/radicale:stable
USER root
COPY config /etc/radicale/config
COPY start.py /app/khulasync-start.py
RUN chmod 0644 /etc/radicale/config /app/khulasync-start.py \
    && mkdir -p /var/lib/radicale/collections /var/lib/radicale/auth \
    && chown 1000:1000 /var/lib/radicale/collections /var/lib/radicale/auth \
    && chmod 0700 /var/lib/radicale/collections /var/lib/radicale/auth \
    && /app/bin/python -c "import bcrypt"
USER 1000:1000
ENTRYPOINT ["/app/bin/python", "/app/khulasync-start.py"]
CMD []
