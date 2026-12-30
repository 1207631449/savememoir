"""Read immutable save snapshots. Never extract archive members to disk."""

import re
import zipfile
from collections import Counter
from pathlib import Path, PureWindowsPath
from xml.etree import ElementTree as ET

from . import BaseSaveParser
from . import stardew_data as d
from ..models import (
    Memoir,
    MemoirMeta,
    FactLedger,
    FarmBuilding,
    FarmTile,
    AnimalRecord,
    FarmMapData,
    SnapshotPoint,
    RelationshipNode,
    TimelineEvent,
    Chapter,
    SkillStat,
)

MB = 1024**2
LIMIT = 80 * MB


SKIP_SUFFIXES = {
    ".png",
    ".jpg",
    ".jpeg",
    ".webp",
    ".gif",
    ".bmp",
    ".zip",
    ".json",
    ".txt",
    ".md",
    ".html",
    ".css",
    ".js",
    ".py",
    ".pdf",
    ".mp4",
    ".exe",
    ".dll",
    ".bat",
    ".ps1",
    ".sh",
    ".log",
    ".bak",
    ".old",
}


def candidate(name):
    p = Path(name)
    low = p.name.lower()
    return (
        not p.name.startswith(".")
        and p.suffix.lower() not in SKIP_SUFFIXES
        and not low.endswith("_old")
        and p.stem.lower() != "savegameinfo"
        and low != "savegameinfo"
    )


def inputs(path):
    if path.is_symlink():
        raise ValueError("Symlink input")
    if path.is_dir():
        for p in sorted(path.rglob("*")):
            if (
                p.is_file()
                and not p.is_symlink()
                and p.resolve().is_relative_to(path.resolve())
                and (candidate(p) or p.suffix.lower() == ".zip")
            ):
                yield from inputs(p)
    elif path.suffix.lower() == ".zip":
        with zipfile.ZipFile(path) as archive:
            members = archive.infolist()
            if sum(i.file_size for i in members) > 100 * MB:
                raise ValueError("ZIP exceeds 100 MB")
            for i in members:
                p = PureWindowsPath(i.filename)
                if (
                    p.anchor
                    or ".." in p.parts
                    or ":" in i.filename
                    or i.external_attr >> 28 == 10
                ):
                    raise ValueError("Unsafe ZIP path")
                if not i.is_dir() and candidate(p.name):
                    if i.file_size > LIMIT:
                        raise ValueError("XML exceeds 80 MB")
                    yield p.name, archive.read(i)
    elif candidate(path):
        if path.stat().st_size > LIMIT:
            raise ValueError("XML exceeds 80 MB")
        with path.open("rb") as stream:
            yield path.name, stream.read(LIMIT + 1)


def xml_root(raw):
    if len(raw) > LIMIT:
        raise ValueError("XML exceeds 80 MB")
    if re.search(rb"<!\s*(DOCTYPE|ENTITY)", raw.replace(b"\0", b""), re.I):
        raise ValueError("DOCTYPE / ENTITY forbidden")
    try:
        root = ET.fromstring(raw)
    except ET.ParseError as exc:
        raise ValueError(f"Invalid XML: {exc}") from exc
    for node in root.iter():
        node.tag = node.tag.split("}")[-1]
    return root


def get(node, path, default=""):
    if node is None:
        return default
    match = node.find(path)
    if match is None and "/" not in path:
        match = next((n for n in node if n.tag.lower() == path.lower()), None)
    if match is None:
        return default
    return (match.text or "").strip() or default


def number(value, default=0):
    try:
        return int(value)
    except (ValueError, TypeError):
        return default


def num(node, key, default=0):
    return number(get(node, key), default)


def kind(node):
    return node.get("{http://www.w3.org/2001/XMLSchema-instance}type", node.tag).split(
        ":"
    )[-1]


def pairs(node, path):
    for item in node.findall(path + "/item"):
        key, value = item.find("key"), item.find("value")
        if key is not None and value is not None and len(value):
            yield key, value[0]


def season(value):
    s = value.lower()
    if s in d.SEASONS:
        return s
    if s == "autumn":
        return "fall"
    if s in ("0", "1", "2", "3"):
        return d.SEASONS[int(s)]
    raise ValueError("Unknown season")


def date_tuple(node):
    return (
        num(node, "year", 1),
        season(get(node, "currentSeason", get(node, "Season", "spring"))),
        num(node, "dayOfMonth", 1),
    )


def order(date):
    y, s, day = date
    return y * 10000 + d.SEASONS.index(s) * 100 + day


def label(date, zh):
    y, s, day = date
    return (
        f"第{y}年 · {'春夏秋冬'[d.SEASONS.index(s)]} {day}日"
        if zh
        else f"Year {y} · {s.title()} {day}"
    )


def stats_for(root, player):
    stats = {}
    for source in (root, player):
        for n in source.findall("stats/*"):
            if not len(n):
                stats[n.tag] = number(n.text)
            elif n.tag in ("Values", "stat_dictionary"):
                for k, v in pairs(source, "stats/" + n.tag):
                    key = get(k, "string")
                    if key:
                        stats[key] = number(v.text)
    return stats


def relationships(player, zh, today):
    spouse = get(player, "spouse")
    result, dates = {}, {}
    for path in ("friendships", "friendshipData"):
        for k, v in pairs(player, path):
            name = get(k, "string")
            if not name:
                continue
            points = num(v, "Points", num(v, "int", number(v.text)))
            status = get(v, "Status", get(v, "relation", "Friendly")).title()
            if name == spouse and status == "Friendly":
                status = "Married"
            if get(v, "RoommateMarriage").lower() == "true":
                status = "Roommate"
            wed = next(
                (x for x in v if x.tag.lower() == "weddingdate" and len(x)), None
            )
            married = status in ("Married", "Roommate")
            if wed is not None and num(wed, "Year") and num(wed, "DayOfMonth"):
                dates[name] = date_tuple(wed)
            if married and not spouse:
                spouse = name
            hearts = points // 250
            tier = (
                "spouse"
                if married
                else (
                    "inner"
                    if hearts >= 8
                    else "friend" if hearts >= 4 else "acquaintance"
                )
            )
            romance = name in d.ROMANCE
            role = (
                ("可攻略角色" if zh else "Bachelor / Bachelorette")
                if romance
                else ("居民" if zh else "Resident")
            )
            result[name] = RelationshipNode(
                name,
                name,
                d.PEOPLE.get(name, name) if zh else name,
                role,
                points,
                hearts,
                14 if married else 8 if romance and status == "Friendly" else 10,
                status,
                romance,
                label(dates[name], zh) if name in dates else "",
                num(v, "GiftsThisWeek"),
                tier,
            )
    if spouse in result and result[spouse].status in ("Engaged", "Divorced"):
        spouse = ""
    wedding = dates.get(spouse)
    if wedding and order(wedding) > order(today):
        wedding = None
    return sorted(result.values(), key=lambda n: -n.points), spouse, wedding


def read_map(root, book, zh):
    def local(key):
        return d.NAMES.get(key, key) if zh else key

    raw = get(root, "whichFarm", "0")
    ft = next(
        (
            f
            for i, f in enumerate(d.FARMS)
            if raw.lower().removesuffix("farm").replace("_", "") in (str(i), f.lower())
        ),
        raw,
    )
    m = book.farm_map = FarmMapData(ft, d.FARM_NAMES.get(ft, ft) if zh else ft)
    book.meta.world_type = m.farm_type_label
    farm = None
    for loc in root.findall("locations/*"):
        typ = get(loc, "name", kind(loc))
        if typ == "Farm" or kind(loc) == "Farm":
            farm = loc
        if typ in ("Farm", "FarmHouse") or kind(loc) in ("Farm", "FarmHouse"):
            for npc in loc.findall("characters/*"):
                species = kind(npc)
                info = dict(
                    name=get(npc, "name"),
                    age=num(npc, "age"),
                    species=get(npc, "petType", species),
                )
                if species == "Child":
                    book.children.append(info)
                elif species in ("Cat", "Dog", "Turtle", "Pet"):
                    book.pets.append(info)
    if farm is None:
        return
    seen = set()

    def animals(place, building=None):
        for key, a in pairs(place, "animals"):
            uid = get(a, "myID") or "".join(key.itertext()).strip()
            if uid and uid in seen:
                continue
            if uid:
                seen.add(uid)
            species = get(a, "type", kind(a))
            points = num(a, "friendshipTowardFarmer")
            home = building
            if home is None:
                pos = a.find("homeLocation")
                home = next(
                    (
                        b
                        for b in m.buildings
                        if (b.x, b.y) == (num(pos, "X", -1), num(pos, "Y", -1))
                    ),
                    None,
                )
            rec = AnimalRecord(
                get(a, "name"),
                species,
                local(species),
                num(a, "age"),
                points,
                min(5, points / 200),
                num(a, "happiness"),
                home.display_name if home else ("户外" if zh else "Outside"),
            )
            book.animals.append(rec)
            if home:
                home.animals.append(rec)

    for i, b in enumerate(farm.findall("buildings/*")):
        typ = get(b, "buildingType", kind(b))
        rec = FarmBuilding(
            str(i),
            typ,
            local(typ),
            num(b, "tileX"),
            num(b, "tileY"),
            max(1, num(b, "tilesWide", 4)),
            max(1, num(b, "tilesHigh", 3)),
            num(b, "daysOfConstructionLeft") > 0,
        )
        m.buildings.append(rec)
        for room in b.findall("indoors"):
            animals(room, rec)
    animals(farm)
    terrain = {
        "HoeDirt": "hoedirt",
        "Tree": "tree",
        "FruitTree": "fruit_tree",
        "Flooring": "floor",
        "Grass": "grass",
        "Bush": "grass",
    }
    for path in ("terrainFeatures", "objects"):
        for k, v in pairs(farm, path):
            if not len(k):
                continue
            typ = kind(v)
            detail = get(v, "treeType")
            name = local(typ)
            if path == "objects":
                oid = get(v, "itemId", get(v, "parentSheetIndex"))
                prefix = "(BC)" if get(v, "bigCraftable") == "true" else "(O)"
                obj = get(
                    v, "name", d.OBJECTS.get(oid, d.OBJECTS.get(prefix + oid, typ))
                )
                layer = (
                    "chest"
                    if "Chest" in obj or typ == "Chest"
                    else "sprinkler" if "Sprinkler" in obj else "machine"
                )
                if (
                    layer == "machine"
                    and obj not in d.NAMES
                    and get(v, "bigCraftable") != "true"
                ):
                    continue
                name, detail = local(obj), oid
            elif typ in terrain:
                layer = terrain[typ]
                crop = v.find("crop")
                if crop is not None and len(crop):
                    layer = "crop"
                    detail = get(
                        crop, "seedIndex", get(crop, "netSeedIndex")
                    ).removeprefix("(O)")
                    harvest = get(
                        crop, "indexOfHarvest", d.SEEDS.get(detail, detail)
                    ).removeprefix("(O)")
                    name = (
                        d.CROPS[harvest][int(zh)]
                        if harvest in d.CROPS
                        else get(crop, "name", "Crop #" + harvest)
                    )
            else:
                continue
            m.tiles.append(
                FarmTile(num(k[0], "X"), num(k[0], "Y"), layer, name, detail)
            )
    for c in farm.findall("resourceClumps/*"):
        pos = c.find("tile")
        idx = get(c, "parentSheetIndex")
        name = {"600": "Stump", "602": "Log", "622": "Meteorite", "672": "Boulder"}.get(
            idx, kind(c)
        )
        m.tiles.append(
            FarmTile(num(pos, "X"), num(pos, "Y"), "clump", local(name), idx)
        )
    m.layer_counts = dict(Counter(t.kind for t in m.tiles), building=len(m.buildings))
    for obj in m.buildings + m.tiles:
        m.min_x, m.min_y = min(m.min_x, obj.x), min(m.min_y, obj.y)
        m.width = max(m.width, obj.x + getattr(obj, "w", 1))
        m.height = max(m.height, obj.y + getattr(obj, "h", 1))
    m.width -= m.min_x
    m.height -= m.min_y


def snapshot(root, filename, lang):
    zh = lang == "zh"
    p = root.find("player")
    if root.tag != "SaveGame" or p is None or not get(p, "name"):
        raise ValueError("Expected SaveGame with player/name")
    today = date_tuple(root)
    stats = stats_for(root, p)
    folded = {k.lower(): v for k, v in stats.items()}
    m = MemoirMeta(
        "stardew",
        "Stardew Valley",
        get(root, "gameVersion", get(p, "gameVersion")),
        filename,
        get(p, "name"),
        get(p, "farmName"),
        "",
        label(today, zh),
        *today,
        folded.get("daysplayed", 0),
        round(num(p, "millisecondsPlayed") / 3600000, 2),
        num(p, "money"),
        num(p, "totalMoneyEarned"),
        lang,
    )
    ledger = FactLedger(m.protagonist, m.world_name, *today, m.money_total)
    book = Memoir(m, ledger, stats_summary=stats)
    book.relationships, ledger.spouse, wedding = relationships(p, zh, today)
    read_map(root, book, zh)
    ledger.children = [c["name"] for c in book.children]
    ledger.pet_name = next((c["name"] for c in book.pets), "")
    ledger.building_count = len(book.farm_map.buildings)
    ledger.animal_count = len(book.animals)
    ledger.deepest_mine = num(p, "deepestMineLevel", num(root, "deepestMineLevel"))
    raw_pet = get(p, "whichPetType")
    if not raw_pet:
        cat_flag = get(p, "catPerson").lower()
        raw_pet = "Cat" if cat_flag == "true" else "Dog" if cat_flag == "false" else ""
    stats.update(
        favoriteThing=get(p, "favoriteThing"),
        petType=d.NAMES.get(raw_pet, raw_pet) if zh else raw_pet,
        skullCavern=max(0, ledger.deepest_mine - 120),
        deepestMine=ledger.deepest_mine,
    )
    xp = [number(n.text) for n in p.findall("experiencePoints/*")]
    profs = [number(n.text, -1) for n in p.findall("professions/*")]
    for i, (skill, cn) in enumerate(d.SKILLS.items()):
        spec = [
            name if not zh else d.PROFS[name]
            for j, name in enumerate(d.PROFS)
            if j in profs and j // 6 == i
        ]
        mastered = any(
            folded.get(key, 0) > 0
            for key in (f"mastery_{i}", "mastery_" + skill, skill + "mastery")
        )
        book.skills.append(
            SkillStat(
                skill,
                cn if zh else skill.title(),
                num(p, skill + "Level"),
                10,
                xp[i] if i < len(xp) else 0,
                spec,
                mastered,
            )
        )
    mail = {n.text or "" for n in p.findall("mailReceived/*")}
    joja = "jojaMember" in mail
    rooms = {k: k in mail or ("ccIsComplete" in mail and not joja) for k in d.ROOMS}
    ledger.completed_rooms = [k for k, v in rooms.items() if v]
    ledger.route = (
        "joja" if joja else "community_center" if all(rooms.values()) else "in_progress"
    )
    book.community_center = dict(
        rooms=rooms,
        route=ledger.route,
        joja=sorted(k for k in mail if k.startswith("joja")),
        theater="ccMovieTheater" in mail,
    )
    col = book.collection_summary
    for key in (
        "basicShipped",
        "fishCaught",
        "archaeologyFound",
        "mineralsFound",
        "cookingRecipes",
        "craftingRecipes",
        "achievements",
    ):
        col[key] = len(p.findall(key + "/*"))
    col["museum"] = col["archaeologyFound"] + col["mineralsFound"]
    col["achievement_ids"] = [a.text for a in p.findall("achievements/*")]
    walnuts = num(root, "goldenWalnutsFound", num(p, "goldenWalnutsFound"))
    stats["goldenWalnutsFound"] = walnuts
    friends = sum(n.hearts >= 8 for n in book.relationships)
    ledger.perfection_estimate = round(
        sum(
            min(1, value / target)
            for value, target in (
                (sum(s.level for s in book.skills), 50),
                (friends, 30),
                (ledger.deepest_mine, 120),
                (col["museum"], 95),
                (col["fishCaught"], 70),
                (col["basicShipped"], 145),
                (walnuts, 130),
                (
                    (
                        len(ledger.completed_rooms)
                        if not joja
                        else len(book.community_center["joja"]) - 1
                    ),
                    6,
                ),
            )
        )
        * 12.5
    )
    point = SnapshotPoint(
        m.current_date_label,
        *today,
        order(today),
        m.money_total,
        m.money_current,
        ledger.building_count,
        ledger.animal_count,
        friends,
        folded.get("cropsshipped", 0),
        m.hours_played,
    )
    book.snapshots.append(point)
    events = []

    def event(key, category, cn, en, when=None, **facts):
        date = when or today
        text = label(date, zh)
        if not when:
            text = ("截至 " if zh else "By ") + text
        events.append(
            TimelineEvent(
                key,
                *date,
                order(date),
                text,
                category,
                cn if zh else en,
                " · ".join(map(str, facts.values())),
                facts,
            )
        )

    event(
        "arrival",
        "arrival",
        "初抵鹈鹕镇",
        "Arrival in Pelican Town",
        (1, "spring", 1),
        farm=m.world_name,
    )
    if wedding:
        ledger.wedding_date = label(wedding, zh)
        roommate = any(
            n.status == "Roommate" and n.name == ledger.spouse
            for n in book.relationships
        )
        event(
            "wedding",
            "romance",
            "共同生活" if roommate else "婚礼纪念",
            "Housemates" if roommate else "Wedding day",
            wedding,
            partner=d.PEOPLE.get(ledger.spouse, ledger.spouse) if zh else ledger.spouse,
        )
    for child in ledger.children:
        event("child-" + child, "romance", "家中的孩子", "A child at home", name=child)
    for key in book.community_center["joja"] if joja else ledger.completed_rooms:
        title = re.sub(r"(?<=[a-z])(?=[A-Z])", " ", key.removeprefix("cc")).replace(
            "joja", "Joja"
        )
        event(key, "community", d.ROOMS.get(key, d.MAIL.get(key, title)), title)
    if ledger.route == "community_center":
        event("center", "community", "社区中心修复", "Community Center restored")
    if book.community_center["theater"]:
        event("theater", "community", "电影院", "Movie theater")
    for level in (40, 80, 120):
        if ledger.deepest_mine >= level:
            event(
                f"mine{level}", "mining", f"矿井第 {level} 层", f"Mines · level {level}"
            )
    if stats["skullCavern"]:
        event("skull", "mining", "头骨山洞", "Skull Cavern", depth=stats["skullCavern"])
    if walnuts or "willyBoatFixed" in mail:
        event("island", "island", "姜岛航线", "Ginger Island", walnuts=walnuts)
    score = max(
        (
            number(n.text)
            for tag in ("grandpaScore", "candlestick")
            for n in root.iter(tag)
        ),
        default=0,
    )
    if m.year >= 3 and (
        score or any(n.text in {"558291", "558292"} for n in p.findall("eventsSeen/*"))
    ):
        event(
            "evaluation",
            "evaluation",
            "爷爷的评估",
            "Grandpa’s evaluation",
            **({"score": score} if score else {}),
        )
    if point.crops_shipped:
        event(
            "harvest-" + str(point.sort_key),
            "farming",
            "作物累计出货",
            "Crops shipped",
            count=point.crops_shipped,
        )
    event(
        "snapshot",
        "snapshot",
        "存档留影",
        "Save snapshot",
        today,
        earnings=f"{m.money_total:,} G",
        buildings=point.building_count,
        animals=point.animal_count,
    )
    ledger.key_facts = [e.title + " " + e.summary for e in events]
    return book, events


class StardewParser(BaseSaveParser):
    game_id = "stardew"
    game_name = "Stardew Valley 1.5 / 1.6"

    def detect(self, path):
        return path.is_dir() or candidate(path) or path.suffix.lower() == ".zip"

    def parse(self, path, lang="zh"):
        latest = None
        history = []
        path = Path(path)
        for name, data in inputs(path):
            if (
                path.is_dir()
                and b"SaveGame" not in data[:4096].replace(b"\0", b"")
                and not data.lstrip().startswith(b"<")
            ):
                continue
            root = xml_root(data)
            if (
                path.is_dir() or path.suffix.lower() == ".zip"
            ) and root.tag != "SaveGame":
                continue
            book, events = snapshot(root, name, lang)
            del root
            point = book.snapshots[0]
            if latest and (latest.meta.protagonist, latest.meta.world_name) != (
                book.meta.protagonist,
                book.meta.world_name,
            ):
                raise ValueError("Mixed farmers or farms in one history")
            if not latest or point.sort_key >= latest.snapshots[0].sort_key:
                latest = book
            history.append((point, events))
        if latest is None:
            raise ValueError("找不到主存档 / No main save")
        history.sort(key=lambda h: h[0].sort_key)
        latest.snapshots = [p for p, _ in history]
        latest.meta.snapshot_count = len(history)
        seen = set()
        chapters = {}
        for i, (point, events) in enumerate(history):
            for e in events:
                if e.id == "snapshot":
                    e.id += str(i)
                if e.id in seen:
                    continue
                seen.add(e.id)
                era = f"第 {e.year} 年" if lang == "zh" else f"Year {e.year}"
                chapters.setdefault(
                    e.year, Chapter(f"year-{e.year}", 0, era, era)
                ).events.append(e)
        for i, y in enumerate(sorted(chapters), 1):
            chapter = chapters[y]
            chapter.index = i
            chapter.events.sort(key=lambda e: e.sort_key)
            chapter.highlights = [
                e.title for e in chapter.events if e.category != "snapshot"
            ][:4]
            latest.chapters.append(chapter)
        return latest
