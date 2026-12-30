import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from savememoir.demo_gen import generate_demo
from savememoir.parsers import parse_save
from savememoir.screenshots import capture_time, scan_screenshots, attach_screenshots


class Photos(unittest.TestCase):
    def test_order_and_fallback(self):
        with (
            tempfile.TemporaryDirectory(dir=".") as folder,
            patch.dict("sys.modules", {"PIL": None}),
        ):
            root = Path(folder)
            generate_demo(root, False)
            shots = root / "screenshots"
            (shots / ".hidden.png").touch()
            files = scan_screenshots(shots)
            self.assertEqual(len(files), 4)
            self.assertEqual(capture_time(files[0]).isoformat(), "2024-03-15T18:00:00")
            extra = shots / "misc.jpg"
            extra.touch()
            os.utime(extra, (1700000000, 1700000000))
            self.assertEqual(capture_time(extra).timestamp(), 1700000000)
            extra.unlink()
            b = parse_save(root / "saves")
            attach_screenshots(b, shots, root, 3)
            pics = [c.screenshots[0] for c in b.chapters]
            self.assertEqual([a.filename for a in pics], [p.name for p in files[:3]])
            self.assertEqual(pics[0].caption, "春水绕过屋檐")
            self.assertEqual(pics[0].width, 320)
