"""Loopback-only studio. A server owns one private, short-lived workspace."""

import json
import mimetypes
import os
import shutil
import tempfile
import threading
import webbrowser
import zipfile
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path, PureWindowsPath
from urllib.parse import urlsplit, parse_qs, unquote
from uuid import uuid4

from .cli import summary
from .demo_gen import generate_demo
from .parsers import parse_save, registry
from .renderer import build_book
from .screenshots import scan_screenshots, EXTENSIONS, image_type
from .narrator import STYLES

ASSETS = Path(__file__).with_name("studio")
MB = 1024**2


class Forbidden(Exception):
    pass


def checked(root, relative):
    if (
        any(c in relative for c in ("\\", ":", "\0"))
        or ".." in relative.split("/")
        or relative.startswith("/")
    ):
        raise Forbidden
    p = root / relative
    if p.is_symlink() or not p.resolve().is_relative_to(root.resolve()):
        raise Forbidden
    return p


class StudioServer(ThreadingHTTPServer):
    # Windows permits two listeners on the same port with SO_REUSEADDR.
    allow_reuse_address = False
    allow_reuse_port = False

    def __init__(self, port, workspace=None):
        super().__init__(("127.0.0.1", port), Handler)
        self.tmp = tempfile.TemporaryDirectory(
            prefix=".studio-", dir=workspace or Path.cwd()
        )
        self.root = Path(self.tmp.name)
        self.lock = threading.RLock()
        self.save = self.preview = self.info = None
        self.shots = self.root / "screenshots"
        self.shots.mkdir()
        self.source = "uploaded"

    def server_close(self):
        super().server_close()
        if hasattr(self, "tmp"):
            with self.lock:
                self.tmp.cleanup()

    def state(self):
        return dict(
            save=self.info,
            screenshots=[p.name for p in scan_screenshots(self.shots, 10000)],
            parsers=list(registry.parsers),
            preview=bool(self.preview),
        )


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def respond(self, obj, status=200):
        data = json.dumps(obj, ensure_ascii=False).encode()
        self.headers_for(status, "application/json; charset=utf-8", len(data))
        self.wfile.write(data)

    def headers_for(self, status, mime, length, download=None):
        self.send_response(status)
        self.send_header("Content-Type", mime)
        self.send_header("Content-Length", str(length))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("X-Frame-Options", "SAMEORIGIN")
        self.send_header(
            "Content-Security-Policy",
            "default-src 'self'; img-src 'self' data:; style-src 'self' 'unsafe-inline'; frame-ancestors 'self'; object-src 'none'; base-uri 'none'",
        )
        if download:
            self.send_header(
                "Content-Disposition", 'attachment; filename="' + download + '"'
            )
        self.end_headers()

    def send_file(self, root, name, download=False):
        path = checked(root, name)
        if not path.is_file():
            return self.respond({"error": "Not found"}, 404)
        mime = (
            {".js": "text/javascript", ".css": "text/css", ".html": "text/html"}.get(
                path.suffix
            )
            or mimetypes.guess_type(path.name)[0]
            or "application/octet-stream"
        )
        with path.open("rb") as stream:
            self.headers_for(
                200, mime, os.fstat(stream.fileno()).st_size, name if download else None
            )
            shutil.copyfileobj(stream, self.wfile, 65536)

    def dispatch(self):
        s = self.server
        try:
            host = self.headers.get("Host", "").lower()
            if host not in {f"{h}:{s.server_port}" for h in ("localhost", "127.0.0.1")}:
                raise Forbidden
            url = urlsplit(self.path)
            path = unquote(url.path)
            if (
                url.netloc
                or url.scheme
                or ".." in path.split("/")
                or "\\" in path
                or "\0" in path
                or ":" in path
            ):
                raise Forbidden
            if self.command == "POST":
                origin = self.headers.get("Origin")
                ref = self.headers.get("Referer")
                if (
                    not (origin or ref)
                    or (origin and origin != "http://" + host)
                    or (ref and not ref.startswith("http://" + host + "/"))
                ):
                    raise Forbidden
                size = int(self.headers.get("Content-Length", "0"))
                if size < 0 or "Transfer-Encoding" in self.headers:
                    raise ValueError
                limit = {"/api/upload-save": 80, "/api/upload-screenshot": 20}.get(
                    path, 2
                )
                if size > limit * MB:
                    return self.respond({"error": f"Limit {limit} MB"}, 413)
                self.connection.settimeout(30)
                with s.lock:
                    return self.post(path, parse_qs(url.query), size)
            with s.lock:
                if path in ("/", "/studio.css", "/studio.js"):
                    return self.send_file(ASSETS, path[1:] or "index.html")
                if path == "/api/state":
                    return self.respond(s.state())
                if s.preview and path.startswith("/preview/"):
                    name = path[len("/preview/") :] or "index.html"
                    checked(s.preview, name)
                    if name in (
                        "index.html",
                        "memoir.css",
                        "memoir.js",
                        "memoir.json",
                    ) or name.startswith("media/"):
                        return self.send_file(s.preview, name)
                if s.preview and path in ("/api/export-html", "/api/export-zip"):
                    return self.send_file(
                        s.preview, "savememoir." + path.split("-")[-1], True
                    )
                return self.respond({"error": "Not found"}, 404)
        except Forbidden:
            self.respond({"error": "Forbidden"}, 403)
        except (BrokenPipeError, ConnectionResetError):
            pass
        except (
            ValueError,
            zipfile.BadZipFile,
            OSError,
            RuntimeError,
            LookupError,
            TypeError,
            OverflowError,
        ):
            self.respond(
                {"error": "读取失败，请检查主存档 XML、ZIP、截图格式或参数。"}, 400
            )
        except Exception:
            self.respond({"error": "无法处理此文件或生成请求。"}, 400)

    do_GET = do_POST = dispatch

    def post(self, path, query, size):
        s = self.server
        if path in ("/api/upload-save", "/api/upload-screenshot"):
            name = query.get("filename", [""])[0]
            if (
                not name
                or name.startswith(".")
                or "/" in name
                or "\\" in name
                or name.endswith((" ", "."))
                or (
                    os.path.isreserved(name)
                    if hasattr(os.path, "isreserved")
                    else PureWindowsPath(name).is_reserved()
                )
            ):
                raise Forbidden
            folder = s.root / uuid4().hex
            folder.mkdir()
            target = checked(folder, name)
            try:
                with target.open("xb") as dest:
                    while size:
                        chunk = self.rfile.read(min(size, 65536))
                        if not chunk:
                            raise ValueError
                        dest.write(chunk)
                        size -= len(chunk)
                if path.endswith("save"):
                    info = summary(parse_save(target))
                    if s.source == "demo":
                        s.shots = s.root / uuid4().hex
                        s.shots.mkdir()
                        s.source = "uploaded"
                    s.info, s.save = info, target
                else:
                    with target.open("rb") as src:
                        ext = image_type(src.read(24))
                    if (
                        target.suffix.lower() not in EXTENSIONS
                        or ext != target.suffix.lower().replace(".jpeg", ".jpg")
                    ):
                        raise ValueError
                    target.replace(checked(s.shots, name))
                    s.source = "uploaded"
            finally:
                if target != s.save:
                    shutil.rmtree(folder)
        else:
            data = json.loads(self.rfile.read(size) or b"{}")
            if not isinstance(data, dict):
                raise ValueError
            if path == "/api/load-demo":
                folder = s.root / uuid4().hex
                generate_demo(folder, False)
                s.save, s.shots = folder / "saves", folder / "screenshots"
                s.source = "demo"
                s.info = summary(parse_save(s.save))
            elif path == "/api/clear-screenshots":
                s.shots = s.root / uuid4().hex
                s.shots.mkdir()
                s.source = "uploaded"
            elif path == "/api/generate":
                if not s.save:
                    raise ValueError
                options = {
                    k: data[k]
                    for k in (
                        "lang",
                        "style",
                        "theme",
                        "ai_provider",
                        "ai_model",
                        "ai_base_url",
                        "ai_api_key",
                    )
                    if k in data
                }
                if (
                    not all(isinstance(v, str) for v in options.values())
                    or options.get("style", "pastoral") not in STYLES
                    or options.get("lang", "zh") not in ("zh", "en")
                ):
                    raise ValueError
                out = s.root / uuid4().hex
                result = build_book(
                    s.save,
                    out,
                    s.shots,
                    source=s.source,
                    single_file=True,
                    export_zip=True,
                    **options,
                )
                old = s.preview
                s.preview = out
                if old:
                    shutil.rmtree(old, ignore_errors=True)
                return self.respond(
                    dict(
                        meta=result.meta.to_dict(),
                        warnings=result.meta.ai_warnings,
                        preview_url="/preview/",
                    )
                )
            else:
                return self.respond({"error": "Not found"}, 404)
        return self.respond(s.state())


def create_server(port=18090, workspace=None):
    for n in range(port, min(65536, port + 100)):
        try:
            return StudioServer(n, workspace)
        except OSError as exc:
            if exc.errno not in (48, 98, 10048):
                raise
    raise OSError("No free studio port")


def run(port=18090, open_browser=True):
    with create_server(port) as server:
        url = f"http://127.0.0.1:{server.server_port}/"
        print(url, flush=True)
        if open_browser:
            webbrowser.open(url)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass
