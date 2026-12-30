import json
import re
import struct
from datetime import datetime
from pathlib import Path

from .models import MediaAttachment

EXTENSIONS = {".jpg", ".jpeg", ".png", ".webp"}


def capture_time(path):
    path = Path(path)
    match = re.fullmatch(r"(\d{14})_\d+", path.stem)
    if match:
        try:
            return datetime.strptime(match[1], "%Y%m%d%H%M%S")
        except ValueError:
            pass
    return datetime.fromtimestamp(path.stat().st_mtime)


def image_type(data):
    if data.startswith(b"\x89PNG\r\n\x1a\n"):
        return ".png"
    if data.startswith(b"\xff\xd8\xff"):
        return ".jpg"
    if data.startswith(b"RIFF") and data[8:12] == b"WEBP":
        return ".webp"
    raise ValueError("Unsupported image content")


def scan_screenshots(folder, limit=48):
    folder = Path(folder)
    if folder.is_symlink() or not folder.is_dir():
        raise ValueError("Invalid screenshot directory")
    files = [
        p
        for p in folder.iterdir()
        if p.suffix.lower() in EXTENSIONS
        and not p.name.startswith(".")
        and not p.is_symlink()
        and p.is_file()
        and p.resolve().is_relative_to(folder.resolve())
    ]
    return sorted(files, key=lambda p: (capture_time(p), p.name))[: max(0, limit)]


def dimensions(data, ext):
    if ext == ".png" and len(data) >= 24:
        return struct.unpack(">II", data[16:24])
    if ext == ".webp" and len(data) >= 30:
        mode = data[12:16]
        if mode == b"VP8X":
            return (
                int.from_bytes(data[24:27], "little") + 1,
                int.from_bytes(data[27:30], "little") + 1,
            )
        if mode == b"VP8L":
            bits = int.from_bytes(data[21:25], "little")
            return (bits & 16383) + 1, ((bits >> 14) & 16383) + 1
        if mode == b"VP8 ":
            return tuple(n & 16383 for n in struct.unpack("<HH", data[26:30]))
    if ext == ".jpg":
        offset = 2
        while offset + 9 <= len(data) and data[offset] == 255:
            marker = data[offset + 1]
            if marker == 255:
                offset += 1
                continue
            if marker in (0xC0, 0xC1, 0xC2, 0xC3):
                height, width = struct.unpack_from(">HH", data, offset + 5)
                return width, height
            if marker == 0xDA:
                break
            offset += 2 + int.from_bytes(data[offset + 2 : offset + 4], "big")
    return 0, 0


def copy_picture(path, target):
    if any(target.with_suffix(ext).is_symlink() for ext in EXTENSIONS):
        raise ValueError("Unsafe media link")
    data = path.read_bytes()
    ext = image_type(data)
    width, height = dimensions(data, ext)
    try:
        from PIL import Image, ImageOps
    except ImportError:
        target.with_suffix(ext).write_bytes(data)
    else:
        from io import BytesIO

        with Image.open(BytesIO(data), formats=["PNG", "JPEG", "WEBP"]) as im:
            if im.width * im.height > 50000000:
                raise ValueError("Image dimensions too large")
            im = ImageOps.exif_transpose(im)
            im.thumbnail((1920, 1440))
            im.info.clear()
            width, height = im.size
            im.save(target.with_suffix(ext))
    return ext, width, height


def attach_screenshots(book, folder, media, limit=48, source="steam"):
    if not folder or not book.chapters:
        return
    files = scan_screenshots(folder, limit)
    notes = Path(folder) / "captions.json"
    captions = {}
    if not notes.is_symlink() and notes.is_file() and notes.stat().st_size <= 2097152:
        captions = json.loads(notes.read_text("utf-8-sig"))
        if not isinstance(captions, dict):
            raise ValueError("Expected captions object")
    for i, path in enumerate(files):
        stamp = capture_time(path)
        key = f"photo-{i:04}"
        ext, w, h = copy_picture(path, Path(media) / key)
        photo = MediaAttachment(
            key,
            path.name,
            "media/" + key + ext,
            stamp.isoformat(),
            stamp.strftime("%Y.%m.%d"),
            str(captions.get(path.name, "")),
            source,
            w,
            h,
        )
        index = round(i * (len(book.chapters) - 1) / max(1, len(files) - 1))
        book.chapters[index].screenshots.append(photo)
