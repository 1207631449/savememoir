from abc import ABC, abstractmethod
from pathlib import Path
from ..models import Memoir


class BaseSaveParser(ABC):
    game_id: str
    game_name: str

    @abstractmethod
    def detect(self, path: Path) -> bool: ...

    @abstractmethod
    def parse(self, path: Path, lang: str = "zh") -> Memoir: ...


class ParserRegistry:
    def __init__(self):
        self.parsers = {}

    def register(self, parser):
        if isinstance(parser, type):
            parser = parser()
        if parser.game_id in self.parsers:
            raise ValueError("Duplicate parser")
        self.parsers[parser.game_id] = parser
        return parser

    def detect(self, path):
        for parser in reversed(self.parsers.values()):
            if parser.detect(Path(path)):
                return parser
        raise ValueError("未识别主存档 / No supported save found")


registry = ParserRegistry()
register_parser = registry.register
detect_parser = registry.detect


def parse_save(path, lang="zh", game_id=None):
    parser = registry.parsers[game_id] if game_id else detect_parser(path)
    return parser.parse(Path(path), lang)


from .stardew import StardewParser

register_parser(StardewParser)
