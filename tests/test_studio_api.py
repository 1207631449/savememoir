import io
import json
import threading
import unittest
from urllib import request, error
from unittest.mock import patch
from zipfile import ZipFile

from savememoir.studio import create_server
from savememoir.demo_gen import make_save, landscape


class Studio(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server = create_server(0)
        cls.origin = "http://127.0.0.1:" + str(cls.server.server_port)
        cls.opener = request.build_opener(request.ProxyHandler({}))
        cls.thread = threading.Thread(
            target=cls.server.serve_forever, kwargs={"poll_interval": 0.02}
        )
        cls.thread.start()

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.thread.join()
        cls.server.server_close()

    def call(self, path, body=None, **headers):
        if body is not None:
            headers.setdefault("Origin", self.origin)
        req = request.Request(self.origin + path, data=body, headers=headers)
        with self.opener.open(req, timeout=8) as resp:
            return resp.read()

    def test_denials(self):
        for path, body, headers, status in [
            ("/", None, {"Host": "bad.invalid"}, 403),
            ("/api/generate", b"{}", {"Origin": "https://example.org"}, 403),
            ("/api/generate", b"{}", {"Referer": "http://localhost.invalid/"}, 403),
            ("/preview/%2e%2e/foo", None, {}, 403),
            ("/api/upload-save?filename=../bad", b"1", {}, 403),
            ("/api/upload-save?filename=save", b"invalid", {}, 400),
            ("/api/generate", b"{}", {"Content-Length": "2097153"}, 413),
            ("/api/upload-save?filename=a", b"", {"Content-Length": "83886081"}, 413),
            (
                "/api/upload-screenshot?filename=x.png",
                b"",
                {"Content-Length": "20971521"},
                413,
            ),
        ]:
            with self.assertRaises(error.HTTPError) as exc:
                self.call(path, body, **headers)
            self.assertEqual(exc.exception.code, status, path)
            exc.exception.close()

    def test_port(self):
        with create_server(self.server.server_port) as second:
            self.assertGreater(second.server_port, self.server.server_port)

    def test_pipeline(self):
        self.assertIn(b"SaveMemoir", self.call("/"))
        self.assertIn("stardew", json.loads(self.call("/api/state"))["parsers"])
        state = json.loads(self.call("/api/load-demo", b"{}"))
        self.assertEqual(state["save"]["snapshots"], 3)
        self.assertEqual(len(state["screenshots"]), 4)
        self.call("/api/clear-screenshots", b"{}")
        state = json.loads(
            self.call("/api/upload-save?filename=Farmer_1", make_save(1))
        )
        self.assertEqual(state["save"]["snapshots"], 1)
        self.call("/api/upload-screenshot?filename=test.png", landscape(0))
        secret = "private-test-243"
        with patch("urllib.request.urlopen", side_effect=TimeoutError(secret)):
            result = json.loads(
                self.call(
                    "/api/generate",
                    json.dumps(
                        dict(
                            ai_api_key=secret,
                            ai_provider="openai",
                            style="archival",
                            lang="en",
                        )
                    ).encode(),
                )
            )
        self.assertTrue(result["warnings"])
        self.assertIn(b"memoir.js", self.call(result["preview_url"]))
        self.assertIn(b"@media print", self.call("/preview/memoir.css"))
        html = self.call("/api/export-html")
        for marker in (
            b"data:image/png;base64,",
            b"<style>",
            b"<script>",
            b"application/json",
        ):
            self.assertIn(marker, html)
        with ZipFile(io.BytesIO(self.call("/api/export-zip"))) as z:
            self.assertIn(".nojekyll", z.namelist())
            self.assertIn("media/photo-0000.png", z.namelist())
            for member in z.namelist():
                self.assertNotIn(secret.encode(), z.read(member))
        for p in self.server.root.rglob("*"):
            if p.is_file():
                self.assertNotIn(secret.encode(), p.read_bytes())
