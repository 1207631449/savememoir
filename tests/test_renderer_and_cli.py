import base64
import contextlib
import io
import json
import re
import subprocess
import tempfile
import unittest
import zipfile
from pathlib import Path
from unittest.mock import patch
from savememoir.cli import main
from savememoir.demo_gen import make_save
from savememoir.renderer import build_book, BOOK, write_inline


class Export(unittest.TestCase):
    def test_multi_chunk_image(self):
        with tempfile.TemporaryDirectory(dir=".") as folder:
            image = Path(folder) / "test.png"
            source = bytes(range(256)) * 2501
            image.write_bytes(source)
            output = io.BytesIO()
            write_inline(
                output, '{"rel_path":"media/test.png"}', {"media/test.png": image}
            )
            data = json.loads(output.getvalue())["rel_path"].split(",")[1]
            self.assertEqual(base64.b64decode(data, validate=True), source)

    def test_scripts(self):
        for script in (BOOK / "memoir.js", BOOK.parent / "studio/studio.js"):
            subprocess.run(["node", "--check", str(script)], check=True)
            self.assertNotRegex(
                script.read_text("utf8"),
                r"innerHTML|outerHTML|insertAdjacentHTML|\beval\b",
            )

    def test_cli(self):
        with (
            tempfile.TemporaryDirectory(dir=".") as folder,
            contextlib.redirect_stdout(io.StringIO()) as console,
            patch.dict("sys.modules", {"PIL": None}),
        ):
            root = Path(folder)
            main(["parsers"])
            main(["demo", folder])
            main(["inspect", str(root / "saves")])
            self.assertIn("林屿", console.getvalue())
            out = root / "out"
            main(
                [
                    "build",
                    str(root / "saves"),
                    "-s",
                    str(root / "screenshots"),
                    "-o",
                    str(out),
                    "--single-file",
                    "--zip",
                ]
            )
            self.assertEqual(
                json.loads((out / "memoir.json").read_text("utf8"))["meta"][
                    "snapshot_count"
                ],
                3,
            )
            with zipfile.ZipFile(out / "savememoir.zip") as z:
                self.assertIn(".nojekyll", z.namelist())
                self.assertNotIn("savememoir.html", z.namelist())
            self.assertEqual(len(list((out / "media").iterdir())), 4)
            page = (out / "savememoir.html").read_text("utf8")
            images = re.findall(r"data:image/png;base64,([A-Za-z0-9+/=]+)", page)
            self.assertEqual(
                [base64.b64decode(value, validate=True) for value in images],
                [pic.read_bytes() for pic in sorted((out / "media").glob("*.png"))],
            )

    def test_escaping(self):
        with tempfile.TemporaryDirectory(dir=".") as folder:
            root = Path(folder)
            save = root / "save"
            save.write_bytes(
                make_save().replace(
                    "林屿".encode(), b"&lt;/script&gt;&lt;script&gt;alert(1)"
                )
            )
            build_book(save, root / "book", single_file=True)
            page = (root / "book" / "savememoir.html").read_text("utf8")
            self.assertNotIn("</script><script>alert", page)
            self.assertIn(r"\u003c/script", page)
            self.assertNotIn('src="memoir.js"', page)
            self.assertNotIn('href="memoir.css"', page)
