"""Compile a book that also runs over file:// without network requests."""

import base64
import json
import mimetypes
import re
import zipfile
from pathlib import Path

from .parsers import parse_save
from .screenshots import attach_screenshots
from .narrator import narrate, enhance

BOOK = Path(__file__).with_name("book")


def asset(name):
    return (BOOK / name).read_text("utf8")


def encode(data):
    return (
        json.dumps(data, ensure_ascii=False, separators=(",", ":"), allow_nan=False)
        .replace("<", r"\u003c")
        .replace(">", r"\u003e")
        .replace("&", r"\u0026")
    )


def write_inline(stream, text, media):
    """Encode one chunk at a time, even when Pillow is unavailable."""
    pos = 0
    for match in re.finditer(r'"rel_path":"([^"]+)"', text):
        path = media.get(match[1])
        if path is None:
            continue
        stream.write(text[pos : match.start(1)].encode("utf8"))
        mime = mimetypes.guess_type(path.name)[0]
        stream.write(f"data:{mime};base64,".encode("ascii"))
        with path.open("rb") as source:
            # Full chunks must be multiples of three to avoid padding mid-image.
            while chunk := source.read(3 * 65536):
                stream.write(base64.b64encode(chunk))
        pos = match.end(1)
    stream.write(text[pos:].encode("utf8"))


def render_book(book, output, theme="parchment", single_file=False, export_zip=False):
    out = Path(output)
    out.mkdir(exist_ok=True, parents=True)
    (out / "media").mkdir(exist_ok=True)
    data = book.to_dict()
    data["theme"] = theme if theme == "midnight" else "parchment"
    css, js = asset("memoir.css"), asset("memoir.js")
    template = asset("index.html").replace(
        'lang="zh"', 'lang="en"' if book.meta.language == "en" else 'lang="zh"'
    )
    text = encode(data)
    files = {
        "memoir.css": css,
        "memoir.js": js,
        "memoir.json": text,
        "index.html": template.replace("<!--DATA-->", text),
        ".nojekyll": "",
    }
    for name, content in files.items():
        dest = out / name
        if dest.is_symlink():
            raise ValueError("Unsafe output link")
        dest.write_text(content, "utf8")
    media = {}
    for chapter in data["chapters"]:
        for group in [chapter, *chapter["events"]]:
            for pic in group["screenshots"]:
                name = pic["rel_path"]
                path = out / name
                if path.is_symlink() or not path.resolve().is_relative_to(
                    (out / "media").resolve()
                ):
                    raise ValueError("Unsafe attachment")
                media[name] = path
    if export_zip:
        with zipfile.ZipFile(
            out / "savememoir.zip", "w", zipfile.ZIP_DEFLATED
        ) as archive:
            for name in list(files) + list(media):
                archive.write(out / name, name)
    if single_file:
        page = template.replace(
            '<link rel="stylesheet" href="memoir.css">', "<style>" + css + "</style>"
        )
        page = page.replace(
            '<script src="memoir.js"></script>', "<script>" + js + "</script>"
        )
        start, end = page.split("<!--DATA-->")
        with (out / "savememoir.html").open("wb") as stream:
            stream.write(start.encode("utf8"))
            write_inline(stream, text, media)
            stream.write(end.encode("utf8"))
    return book


def build_book(
    save,
    output,
    screenshots=None,
    *,
    lang="zh",
    style="pastoral",
    theme="parchment",
    limit=48,
    single_file=False,
    export_zip=False,
    source="steam",
    **ai,
):
    book = parse_save(save, lang)
    media = Path(output) / "media"
    if media.is_symlink() or any(
        (Path(output) / name).is_symlink()
        for name in ("savememoir.html", "savememoir.zip")
    ):
        raise ValueError("Unsafe media link")
    media.mkdir(parents=True, exist_ok=True)
    attach_screenshots(book, screenshots, media, limit, source)
    narrate(book, style)
    enhance(book, **ai)
    return render_book(book, output, theme, single_file, export_zip)
