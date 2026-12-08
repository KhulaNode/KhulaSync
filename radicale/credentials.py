"""Shared validation for the deployment-managed Radicale credential."""
import os


def configured_password():
    password = os.environ.get("RADICALE_PASSWORD", "")
    if not password or not password.strip():
        raise ValueError("RADICALE_PASSWORD is required and must not be empty")
    if any(character in password for character in "\r\n\0"):
        raise ValueError("RADICALE_PASSWORD must not contain line breaks or null bytes")
    if len(password.encode("utf-8")) > 72:
        raise ValueError("RADICALE_PASSWORD must not exceed bcrypt's 72-byte limit")
    return password
