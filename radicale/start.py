"""Reconcile the deployment credential before starting the private CalDAV server."""
import os
import tempfile
from pathlib import Path

import bcrypt
from khulasync_credentials import configured_password

AUTH = Path("/var/lib/radicale/auth")
STORAGE = Path("/var/lib/radicale/collections")
USERNAME = "khulasync"


def atomic_write(path, value):
    temporary = None
    try:
        with tempfile.NamedTemporaryFile(
            mode="w", encoding="utf-8", dir=path.parent, prefix=".users-", delete=False
        ) as handle:
            temporary = Path(handle.name)
            temporary.chmod(0o600)
            handle.write(value)
            handle.flush()
            os.fsync(handle.fileno())
        temporary.replace(path)
    finally:
        if temporary is not None:
            temporary.unlink(missing_ok=True)


def reconcile_auth(password):
    AUTH.mkdir(mode=0o700, parents=True, exist_ok=True)
    STORAGE.mkdir(mode=0o700, parents=True, exist_ok=True)
    if not os.access(STORAGE, os.W_OK | os.X_OK):
        raise ValueError("Radicale collection volume is not writable by UID 1000")

    users = AUTH / "users"
    lines = users.read_text(encoding="utf-8").splitlines() if users.exists() else []
    positions = [i for i, line in enumerate(lines) if line.startswith(USERNAME + ":")]
    if len(positions) > 1:
        raise ValueError("Duplicate khulasync auth records; repair the auth file before startup")

    matches = False
    if positions:
        try:
            matches = bcrypt.checkpw(
                password.encode("utf-8"), lines[positions[0]].split(":", 1)[1].encode("utf-8")
            )
        except ValueError:
            # A malformed/legacy hash cannot authenticate; replace only our record.
            matches = False

    if not matches:
        hashed = bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt()).decode("ascii")
        record = USERNAME + ":" + hashed
        if positions:
            lines[positions[0]] = record
        else:
            lines.append(record)
        atomic_write(users, "\n".join(lines) + "\n")
    else:
        users.chmod(0o600)

    # Old releases saved a separate generated plaintext password here. It is
    # obsolete only after the authoritative bcrypt record is safely persisted.
    (AUTH / "password").unlink(missing_ok=True)


def main():
    os.umask(0o077)
    try:
        # Validate before touching either persistent directory.
        password = configured_password()
        reconcile_auth(password)
    except UnicodeError:
        raise SystemExit("Radicale auth file must contain valid UTF-8") from None
    except ValueError as error:
        # Only static validation/reconciliation messages reach this branch.
        raise SystemExit(str(error)) from None
    except OSError:
        raise SystemExit(
            "Cannot initialize Radicale authentication; check volume ownership and permissions"
        ) from None
    print("Radicale authentication ready for user khulasync", flush=True)
    os.execv("/app/bin/python", ["/app/bin/python", "/app/bin/radicale", "--config", "/etc/radicale/config"])


if __name__ == "__main__":
    main()
