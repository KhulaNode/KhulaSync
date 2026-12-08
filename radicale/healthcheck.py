"""Readiness requires the configured credential to authenticate via CalDAV."""
import base64
import sys
from urllib.error import HTTPError, URLError
from urllib.request import ProxyHandler, Request, build_opener
from xml.etree import ElementTree

from khulasync_credentials import configured_password


def main():
    try:
        password = configured_password()
        authorization = base64.b64encode(("khulasync:" + password).encode("utf-8")).decode("ascii")
        request = Request(
            "http://127.0.0.1:5232/",
            data=b'<D:propfind xmlns:D="DAV:"><D:prop><D:current-user-principal/></D:prop></D:propfind>',
            headers={"Authorization": "Basic " + authorization, "Depth": "0", "Content-Type": "application/xml"},
            method="PROPFIND",
        )
        # Always probe the local server directly, regardless of proxy env vars.
        with build_opener(ProxyHandler({})).open(request, timeout=3) as response:
            if response.status != 207:
                raise ValueError("Radicale readiness requires an authenticated CalDAV response")
            root = ElementTree.fromstring(response.read())
            principal = root.find(".//{DAV:}current-user-principal/{DAV:}href")
            if principal is None or (principal.text or "").rstrip("/") != "/khulasync":
                raise ValueError("Radicale readiness did not confirm the khulasync principal")
    except HTTPError as error:
        print("Radicale authentication readiness failed (HTTP %d)" % error.code, file=sys.stderr)
        return 1
    except ValueError as error:
        print(str(error), file=sys.stderr)
        return 1
    except (OSError, URLError, ElementTree.ParseError):
        print("Radicale authenticated readiness request failed", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
