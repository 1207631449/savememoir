import argparse
import json
import os
import zipfile
from pathlib import Path

from . import __version__
from .parsers import parse_save, registry
from .renderer import build_book
from .narrator import STYLES


def summary(book):
    return dict(
        game=book.meta.game_name,
        version=book.meta.game_version,
        farmer=book.meta.protagonist,
        farm=book.meta.world_name,
        date=book.meta.current_date_label,
        buildings=len(book.farm_map.buildings),
        animals=len(book.animals),
        villagers=len(book.relationships),
        snapshots=len(book.snapshots),
        earnings=book.meta.money_total,
    )


def main(argv=None):
    cli = argparse.ArgumentParser(prog="savememoir")
    cli.add_argument("--version", action="version", version=__version__)
    commands = cli.add_subparsers(dest="cmd", required=True)
    commands.add_parser("parsers")
    commands.add_parser("inspect").add_argument("save")
    commands.add_parser("demo").add_argument("out", type=Path)
    studio = commands.add_parser("studio")
    studio.add_argument("--port", type=int, default=18090)
    studio.add_argument("--no-browser", action="store_true")
    build = commands.add_parser("build")
    build.add_argument("save")
    build.add_argument("-s", "--screenshots")
    build.add_argument("-o", "--output", type=Path, default=Path("dist"))
    build.add_argument("--single-file", action="store_true")
    build.add_argument("--zip", action="store_true", dest="export_zip")
    build.add_argument("--lang", choices=("zh", "en"), default="zh")
    build.add_argument(
        "--theme", choices=("parchment", "midnight"), default="parchment"
    )
    build.add_argument("--style", choices=STYLES, default="pastoral")
    build.add_argument("--limit", "--max-screenshots", type=int, default=48)
    build.add_argument("--ai-provider", choices=("openai", "gemini"), default="")
    build.add_argument("--ai-model", default="")
    build.add_argument("--ai-base-url", default="")
    build.add_argument("--timeout", type=float, default=15)
    args = cli.parse_args(argv)
    try:
        if args.cmd == "parsers":
            for key, p in registry.parsers.items():
                print(key, p.game_name)
        elif args.cmd == "inspect":
            print(
                json.dumps(summary(parse_save(args.save)), ensure_ascii=False, indent=2)
            )
        elif args.cmd == "studio":
            from .studio import run

            run(args.port, not args.no_browser)
        elif args.cmd == "demo":
            from .demo_gen import generate_demo

            generate_demo(args.out)
            print(args.out / "demo_book" / "index.html")
        else:
            options = vars(args).copy()
            options.pop("cmd")
            key = os.getenv("SAVEMEMOIR_API_KEY", "") or os.getenv(
                args.ai_provider.upper() + "_API_KEY", ""
            )
            book = build_book(**options, ai_api_key=key)
            for warning in book.meta.ai_warnings:
                print(warning)
            print(args.output / "index.html")
            if args.single_file:
                print(args.output / "savememoir.html")
            if args.export_zip:
                print(args.output / "savememoir.zip")
    except (ValueError, OSError, RuntimeError, zipfile.BadZipFile) as exc:
        cli.error(str(exc))
