import os
import secrets
from pathlib import Path
import bcrypt

os.umask(0o077)
auth = Path("/var/lib/radicale/auth")
storage = Path("/var/lib/radicale/collections")
auth.mkdir(mode=0o700, parents=True, exist_ok=True)
storage.mkdir(mode=0o700, parents=True, exist_ok=True)
if not os.access(storage, os.W_OK | os.X_OK):
    raise SystemExit("Radicale collection volume is not writable by UID 1000")

def atomic_write(path, value):
    tmp = path.with_suffix(".tmp")
    with tmp.open("w") as handle:
        handle.write(value)
    tmp.chmod(0o600)
    tmp.replace(path)

credentials = auth / "password"
users = auth / "users"
if not credentials.exists():
    if users.exists():
        raise SystemExit("Existing authentication file but missing password; restore auth volume")
    atomic_write(credentials, secrets.token_urlsafe(32) + "\n")
password = credentials.read_text().strip()
if not password:
    raise SystemExit("Empty Radicale password")
if not users.exists():
    hashed = bcrypt.hashpw(password.encode(), bcrypt.gensalt()).decode()
    atomic_write(users, "khulasync:" + hashed + "\n")
print("Radicale initialized; username: khulasync. Password stored in /var/lib/radicale/auth/password", flush=True)
os.execv("/app/bin/python", ["/app/bin/python", "/app/bin/radicale", "--config", "/etc/radicale/config"])
