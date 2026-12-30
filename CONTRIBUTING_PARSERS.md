# 接入新的存档解析器

解析层只产生事实。模型位于 `src/savememoir/models.py`，嵌套 dataclass 可通过 `to_dict()` 导出。插件继承 `BaseSaveParser`，提供稳定的 `game_id`、可读的 `game_name`、轻量探测和完整解析。可以注册类或实例。后注册的插件优先探测，重复 ID 会报错。

以下示例约定一个 UTF-8 的 `example.orchard` 文件，内容为 `{"owner":"禾","place":"溪园","income":320}`。日期采用这个教学格式约定的第一年春季第一天。

```python
import json
from pathlib import Path

from savememoir.models import MemoirMeta, FactLedger, Memoir, Chapter, TimelineEvent
from savememoir.parsers import BaseSaveParser, register_parser, parse_save
from savememoir.renderer import build_book


class OrchardParser(BaseSaveParser):
    game_id = "orchard"
    game_name = "Orchard"

    def detect(self, path: Path) -> bool:
        return path.is_file() and path.suffix == ".orchard"

    def parse(self, path: Path, lang="zh") -> Memoir:
        if path.is_symlink() or path.stat().st_size > 1024 * 1024:
            raise ValueError("Invalid Orchard save")
        raw = json.loads(path.read_text(encoding="utf-8"))
        owner, place = raw["owner"], raw["place"]
        if not all(isinstance(s, str) and s.strip() for s in (owner, place)):
            raise ValueError("Missing name")
        amount = int(raw["income"])
        date = "第1年 · 春 1日" if lang == "zh" else "Year 1 · Spring 1"
        meta = MemoirMeta(self.game_id, self.game_name, save_name=path.name,
                          protagonist=owner, world_name=place, money_total=amount,
                          current_date_label=date, language=lang)
        ledger = FactLedger(owner, place, 1, "spring", 1, amount)
        event = TimelineEvent("start", 1, "spring", 1, 10001, date, "snapshot",
                              place, "", {"income": amount})
        chapter = Chapter("year-1", 1, date, place, events=[event])
        return Memoir(meta, ledger, chapters=[chapter])


register_parser(OrchardParser)
print(parse_save("example.orchard").fact_ledger)
build_book("example.orchard", "orchard-book", single_file=True)
```

注册只影响当前 Python 进程。若要接入自己的 CLI，在注册后调用 `savememoir.cli.main()`。内置解析器由 `parsers/__init__.py` 显式注册。当前书籍界面围绕星露谷设计，其他游戏可复用 IR，也可按需扩展章节和图层。

## 提交前核对

- 识别独有格式或文件头，避免抢占其他解析器。上层也可以使用 `parse_save(path, game_id="orchard")` 指定解析器。
- 多快照按游戏时间稳定排序，同一条事实跨快照使用同一 ID。保留第一次出现的证据，未知日期标明观察截止时间。快照不得混入不同世界。
- 按文件、解压总体积和路径设限，检查符号链接与归档成员，避免向磁盘解压不可信内容。错误信息勿包含密钥或完整存档。
- 只返回可 JSON 序列化的数据。保留原名和本地化显示名，游戏专属词表放在解析器旁。前端通过安全 DOM 文本节点渲染外部字符串。
- 在 tests 下加入无网络的最小样例和坏档测试，覆盖版本、排序、字段缺失、转义和边界。请勿提交个人存档、游戏资源或密钥。
