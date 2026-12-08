"""Real-container tests; all containers/volumes are uniquely named and disposable.

Run: python3 -m unittest discover -s radicale/tests -v
No deployment .env, containers or volumes are read or changed.
"""
import base64
import json
import os
from pathlib import Path
import secrets
import subprocess
import tempfile
import time
import unittest
from urllib.error import HTTPError, URLError
from urllib.request import ProxyHandler, Request, build_opener

ROOT = Path(__file__).resolve().parents[2]


def docker(*args, input=None, check=True):
    result = subprocess.run(
        ["docker", *args], input=input, text=True, capture_output=True, timeout=120
    )
    if check and result.returncode:
        raise RuntimeError("Docker command failed: " + result.stderr)
    return result


class RadicaleIntegrationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.image = "khulasync-radicale-test:" + secrets.token_hex(8)
        result = subprocess.run(
            ["docker", "build", "-t", cls.image, str(ROOT / "radicale")],
            capture_output=True, text=True, timeout=300,
        )
        if result.returncode:
            raise RuntimeError("Isolated Radicale test image build failed:\n" + result.stderr)

    @classmethod
    def tearDownClass(cls):
        docker("image", "rm", cls.image, check=False)

    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory(prefix="khulasync-radicale-test-")
        self.directory = Path(self.temporary.name)
        self.prefix = "khulasync-radicale-test-" + secrets.token_hex(8)
        self.containers = []
        self.volumes = [self.prefix + "-auth", self.prefix + "-calendars"]
        for volume in self.volumes:
            docker("volume", "create", volume)
        # Exercise literal dollar signs and colon separators through Compose.
        self.password = "caldav:" + secrets.token_urlsafe(24) + "$test"

    def tearDown(self):
        for container in self.containers:
            docker("rm", "-f", container, check=False)
        for volume in self.volumes:
            docker("volume", "rm", volume, check=False)
        self.temporary.cleanup()

    def compose(self, password):
        env_file = self.directory / ".env"
        values = "PHX_HOST=review.example.com\nSECRET_KEY_BASE=test-only\nPOSTGRES_PASSWORD=test-only\n"
        if password is not None:
            values += "RADICALE_PASSWORD='" + password + "'\n"
        env_file.write_text(values)
        env_file.chmod(0o600)
        # Both interpolation and env_file resolution use the temporary project.
        environment = dict(os.environ)
        environment.pop("RADICALE_PASSWORD", None)
        return subprocess.run(
            ["docker", "compose", "--env-file", str(env_file),
             "--project-directory", str(self.directory), "-p", self.prefix,
             "-f", str(ROOT / "docker-compose.build.yml"), "config", "--format", "json"],
            capture_output=True, text=True, env=environment, timeout=30,
        )

    def configured_credentials(self, password):
        result = self.compose(password)
        self.assertEqual(result.returncode, 0, result.stderr)
        services = json.loads(result.stdout)["services"]
        # `compose config` escapes literal dollars for a round-trippable config.
        # The real Compose startup test below also verifies container env values.
        app = services["don-khulasync"]["environment"]["RADICALE_PASSWORD"].replace("$$", "$")
        server = services["don-radicale"]["environment"]["RADICALE_PASSWORD"].replace("$$", "$")
        self.assertTrue(app == server, "Compose app/server credentials differ")
        self.assertTrue(server == password, "Compose changed the configured credential")
        health = services["don-radicale"]["healthcheck"]["test"]
        self.assertEqual(health, ["CMD", "/app/bin/python", "/app/khulasync-healthcheck.py"])
        self.assertEqual(services["don-khulasync"]["depends_on"]["don-radicale"]["condition"], "service_healthy")
        return app, server

    def start(self, password, wait=True):
        name = self.prefix + "-" + str(len(self.containers))
        self.containers.append(name)
        env_file = self.directory / (name + ".env")
        env_file.write_text("" if password is None else "RADICALE_PASSWORD=" + password + "\n")
        env_file.chmod(0o600)
        docker("run", "-d", "--name", name, "--env-file", str(env_file),
               "-v", self.volumes[0] + ":/var/lib/radicale/auth",
               "-v", self.volumes[1] + ":/var/lib/radicale/collections",
               "-p", "127.0.0.1::5232", self.image)
        if wait:
            deadline = time.monotonic() + 25
            while time.monotonic() < deadline:
                result = docker("exec", name, "/app/bin/python", "/app/khulasync-healthcheck.py", check=False)
                if result.returncode == 0:
                    break
                if not json.loads(docker("inspect", name).stdout)[0]["State"]["Running"]:
                    self.fail("Test server exited: " + docker("logs", name).stdout)
                time.sleep(0.1)
            else:
                self.fail("Test server never passed authenticated readiness")
        return name

    def request(self, container, password, method="PROPFIND", path="/khulasync/", data=None):
        port = json.loads(docker("inspect", container).stdout)[0]["NetworkSettings"]["Ports"]["5232/tcp"][0]["HostPort"]
        headers = {"Depth": "1", "Content-Type": "application/xml"}
        if password is not None:
            headers["Authorization"] = "Basic " + base64.b64encode(("khulasync:" + password).encode()).decode()
        request = Request("http://127.0.0.1:" + port + path, data=data, headers=headers, method=method)
        try:
            with build_opener(ProxyHandler({})).open(request, timeout=10) as response:
                return response.status, response.read()
        except HTTPError as error:
            return error.code, error.read()

    def create_calendar(self, container, password):
        body = b'<C:mkcalendar xmlns:C="urn:ietf:params:xml:ns:caldav" xmlns:D="DAV:"><D:set><D:prop><D:displayname>Isolated test</D:displayname><C:supported-calendar-component-set><C:comp name="VEVENT"/></C:supported-calendar-component-set></D:prop></D:set></C:mkcalendar>'
        self.assertEqual(self.request(container, password, "MKCALENDAR", "/khulasync/test-calendar/", body)[0], 201)
        event = b'BEGIN:VCALENDAR\r\nVERSION:2.0\r\nPRODID:-//KhulaSync Test//EN\r\nBEGIN:VEVENT\r\nUID:isolated-test-event\r\nDTSTAMP:20261208T000000Z\r\nDTSTART:20261210T100000Z\r\nDTEND:20261210T103000Z\r\nSUMMARY:Preserve this event\r\nEND:VEVENT\r\nEND:VCALENDAR\r\n'
        self.assertEqual(self.request(container, password, "PUT", "/khulasync/test-calendar/event.ics", event)[0], 201)
        return self.request(container, password, "GET", "/khulasync/test-calendar/event.ics")[1]

    def users(self, container):
        return docker("exec", container, "cat", "/var/lib/radicale/auth/users").stdout

    def assert_no_plaintext_secret(self, container, *passwords):
        logs = docker("logs", container)
        for password in passwords:
            self.assertNotIn(password, logs.stdout + logs.stderr)
            self.assertNotIn(password, self.users(container))
        probe = docker("exec", container, "test", "!", "-e", "/var/lib/radicale/auth/password", check=False)
        self.assertEqual(probe.returncode, 0)
        mode = docker("exec", container, "/app/bin/python", "-c", "import os,stat; print(oct(stat.S_IMODE(os.stat('/var/lib/radicale/auth/users').st_mode)))").stdout.strip()
        self.assertEqual(mode, "0o600")

    def test_actual_compose_containers_share_the_deployment_credential(self):
        self.configured_credentials(self.password)
        override = self.directory / "probe.yml"
        override.write_text(json.dumps({"services": {
            "don-khulasync": {
                "image": self.image,
                "entrypoint": ["/app/bin/python", "-c", "import time; time.sleep(120)"],
                "healthcheck": {"disable": True},
            },
            "don-radicale": {"image": self.image},
        }}))
        command = ["docker", "compose", "--env-file", str(self.directory / ".env"),
                   "--project-directory", str(self.directory), "-p", self.prefix,
                   "-f", str(ROOT / "docker-compose.build.yml"), "-f", str(override)]
        environment = dict(os.environ)
        environment.pop("RADICALE_PASSWORD", None)
        try:
            result = subprocess.run(command + ["up", "-d", "--no-build"],
                                    capture_output=True, text=True, env=environment, timeout=90)
            self.assertEqual(result.returncode, 0, result.stderr)
            credentials = []
            server = None
            for service in ["don-khulasync", "don-radicale"]:
                result = subprocess.run(command + ["ps", "-q", service],
                                        capture_output=True, text=True, env=environment, timeout=15)
                self.assertEqual(result.returncode, 0)
                container = result.stdout.strip()
                record = json.loads(docker("inspect", container).stdout)[0]
                credential = next(value.split("=", 1)[1] for value in record["Config"]["Env"]
                                  if value.startswith("RADICALE_PASSWORD="))
                self.assertTrue(credential == self.password, "Container received the wrong credential")
                credentials.append(credential)
                if service == "don-radicale":
                    server = container
            # Use the credential taken from the app container, over the actual
            # Compose network, to perform CalDAV against the real server.
            script = """import base64,sys
from urllib.request import Request,urlopen
password=sys.stdin.read()
request=Request('http://don-radicale:5232/khulasync/',method='PROPFIND',headers={'Depth':'0','Authorization':'Basic '+base64.b64encode(('khulasync:'+password).encode()).decode()})
with urlopen(request,timeout=5) as response: assert response.status==207
"""
            docker("exec", "-i", server, "/app/bin/python", "-c", script, input=credentials[0])
            self.assert_no_plaintext_secret(server, self.password)
        finally:
            # This exact randomly named project is owned solely by this test.
            subprocess.run(command + ["down", "--volumes", "--remove-orphans"],
                           capture_output=True, text=True, env=environment, timeout=45, check=True)

    def test_image_contains_no_credential(self):
        record = json.loads(docker("image", "inspect", self.image).stdout)[0]
        self.assertFalse(any(value.startswith("RADICALE_PASSWORD=") for value in record["Config"]["Env"]))
        result = docker("run", "--rm", "--entrypoint", "/app/bin/python", self.image, "-c",
                        "from pathlib import Path; p=Path('/var/lib/radicale/auth'); assert not list(p.iterdir())")
        self.assertEqual(result.returncode, 0)

    def test_missing_password_leaves_existing_hash_and_calendar_unchanged(self):
        container = self.start(self.password)
        event = self.create_calendar(container, self.password)
        users = self.users(container)
        docker("stop", container)
        invalid = self.start(None, wait=False)
        self.assertNotEqual(docker("wait", invalid).stdout.strip(), "0")
        restarted = self.start(self.password)
        self.assertEqual(self.users(restarted), users)
        self.assertEqual(self.request(restarted, self.password, "GET", "/khulasync/test-calendar/event.ics"), (200, event))

    def test_fresh_startup_app_credential_propfind_and_mkcalendar(self):
        app, server = self.configured_credentials(self.password)
        container = self.start(server)
        self.assertEqual(self.request(container, app)[0], 207)
        self.assertIn(b"VCALENDAR", self.create_calendar(container, app))
        self.assertEqual(self.request(container, None)[0], 401)
        self.assertEqual(self.request(container, "incorrect")[0], 401)
        self.assert_no_plaintext_secret(container, self.password)

    def test_persistent_volume_restart_preserves_hash_and_calendar(self):
        app, server = self.configured_credentials(self.password)
        container = self.start(server)
        event = self.create_calendar(container, app)
        before = self.users(container)
        docker("restart", container)
        # Wait using the actual authenticated readiness command.
        deadline = time.monotonic() + 20
        while time.monotonic() < deadline:
            if docker("exec", container, "/app/bin/python", "/app/khulasync-healthcheck.py", check=False).returncode == 0:
                break
            time.sleep(0.1)
        self.assertEqual(self.users(container), before)
        self.assertEqual(self.request(container, app, "GET", "/khulasync/test-calendar/event.ics"), (200, event))
        self.assert_no_plaintext_secret(container, app)

    def test_changed_password_updates_existing_volume_without_losing_calendar(self):
        app, server = self.configured_credentials(self.password)
        old = self.start(server)
        event = self.create_calendar(old, app)
        before = self.users(old)
        # Simulate the old startup's plaintext password file and another auth user.
        docker("exec", "-i", old, "/app/bin/python", "-c", "from pathlib import Path; import sys; Path('/var/lib/radicale/auth/password').write_text(sys.stdin.read()); p=Path('/var/lib/radicale/auth/users'); p.write_text(p.read_text()+'other:preserve-this-record\\n')", input=app)
        docker("stop", old)
        new_password = "rotated:" + secrets.token_urlsafe(24)
        new_app, new_server = self.configured_credentials(new_password)
        current = self.start(new_server)
        self.assertNotEqual(self.users(current).splitlines()[0], before.strip())
        self.assertIn("other:preserve-this-record", self.users(current))
        self.assertEqual(self.request(current, app)[0], 401)
        self.assertEqual(self.request(current, new_app, "GET", "/khulasync/test-calendar/event.ics"), (200, event))
        self.assertEqual(self.request(current, new_app, "MKCALENDAR", "/khulasync/rotated-calendar/", b'<C:mkcalendar xmlns:C="urn:ietf:params:xml:ns:caldav"/>')[0], 201)
        self.assert_no_plaintext_secret(current, app, new_app)

    def test_missing_empty_and_blank_password_fail_before_creating_auth(self):
        for password in [None, "", "   "]:
            with self.subTest(password_state="missing" if password is None else "empty/blank"):
                compose = self.compose(password)
                if password is None or password == "":
                    self.assertNotEqual(compose.returncode, 0)
                    self.assertIn("RADICALE_PASSWORD", compose.stderr)
                container = self.start(password, wait=False)
                code = docker("wait", container).stdout.strip()
                self.assertNotEqual(code, "0")
                logs = docker("logs", container)
                self.assertIn("RADICALE_PASSWORD is required", logs.stdout + logs.stderr)
        inspector = docker("run", "--rm", "--entrypoint", "/app/bin/python", "-v", self.volumes[0] + ":/auth", self.image, "-c", "from pathlib import Path; assert list(Path('/auth').iterdir()) == []")
        self.assertEqual(inspector.returncode, 0)

    def test_healthcheck_fails_for_wrong_credential_with_server_listening(self):
        app, server = self.configured_credentials(self.password)
        container = self.start(server)
        self.assertEqual(self.request(container, app)[0], 207)
        result = docker("exec", "-i", container, "/app/bin/python", "-c", "import os,sys,runpy; os.environ['RADICALE_PASSWORD']=sys.stdin.read(); runpy.run_path('/app/khulasync-healthcheck.py',run_name='__main__')", input="deliberately-wrong", check=False)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("HTTP 401", result.stderr)
        self.assertNotIn("deliberately-wrong", result.stderr)
        self.assertEqual(self.request(container, app)[0], 207)


if __name__ == "__main__":
    unittest.main()
