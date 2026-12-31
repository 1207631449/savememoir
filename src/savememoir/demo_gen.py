"""Synthetic fixtures and original pixel landscapes. No game assets."""

import json
import random
import struct
import zlib
from pathlib import Path
from xml.etree import ElementTree as ET

from .parsers import stardew_data as d


def add(parent, tag, value=None, typ=None, **children):
    node = ET.SubElement(parent, tag)
    if typ:
        node.set("xsi:type", typ)
    if value is not None:
        node.text = str(value)
    for k, v in children.items():
        add(node, k, v)
    return node


def pair(parent, key, tag, typ=None, **fields):
    item = add(parent, "item")
    k = add(item, "key")
    if isinstance(key, tuple):
        add(k, "Vector2", X=key[0], Y=key[1])
    else:
        add(k, "long" if isinstance(key, int) else "string", key)
    return add(add(item, "value"), tag, typ=typ, **fields)


def make_save(year=3):
    i = year - 1
    root = ET.Element(
        "SaveGame", {"xmlns:xsi": "http://www.w3.org/2001/XMLSchema-instance"}
    )
    p = add(
        root,
        "player",
        name="林屿",
        farmName="青溪农场",
        favoriteThing="雨后松针",
        whichPetType="Cat",
        money=[1280, 56390, 329800][i],
        totalMoneyEarned=[4870, 468250, 2846190][i],
        millisecondsPlayed=[6, 72, 138][i] * 3600000,
        deepestMineLevel=[25, 120, 238][i],
    )
    if year >= 2:
        add(p, "spouse", "Leah")
    values = add(add(p, "stats"), "Values")
    for key, v in dict(
        daysPlayed=[19, 190, 332][i],
        cropsShipped=[24, 980, 4650][i],
        stepsTaken=85376 * year,
        monstersKilled=140 * year,
        beveragesMade=[0, 192, 1860][i],
        cheeseMade=i * 82,
        preservesMade=i * 63,
        questsCompleted=13 * year,
        itemsCooked=18 * year,
        itemsCrafted=28 * year,
        timesUnconscious=i,
        diamondsFound=4 * year,
        prismaticShardsFound=i,
        trufflesFound=33 * i,
    ).items():
        pair(values, key, "unsignedInt").text = str(v)
    xp, prof = add(p, "experiencePoints"), add(p, "professions")
    for j, skill in enumerate(d.SKILLS):
        level = [3, 8, 10][i]
        add(p, skill + "Level", level)
        add(xp, "int", [850, 8580, 16300][i])
        if i:
            add(prof, "int", 6 * j + 1)
        if i == 2:
            add(prof, "int", 6 * j + 4)
            if j < 2:
                pair(values, "mastery_" + str(j), "unsignedInt").text = "1"
    mail = add(p, "mailReceived")
    for key in list(d.ROOMS)[: 3 * i] + (
        ["ccIsComplete", "willyBoatFixed"] if i == 2 else []
    ):
        add(mail, "string", key)
    friends = add(p, "friendshipData")
    for j, name in enumerate(list(d.PEOPLE)[: [8, 16, 24][i]]):
        married = name == "Leah" and i > 0
        points = (
            3500
            if married
            else min(8 if name in d.ROMANCE else 10, 1 + (j * 7) % [3, 7, 10][i]) * 250
        )
        f = pair(
            friends,
            name,
            "Friendship",
            Points=points,
            Status="Married" if married else "Friendly",
            GiftsThisWeek=j % 3,
        )
        if married:
            add(f, "WeddingDate", Year=2, Season="fall", DayOfMonth=14)
    by_cat = {}
    for k, (_, _, cat) in d.SHIPPED_ITEMS.items():
        by_cat.setdefault(cat, []).append(k)
    interleaved = []
    idx_c = 0
    while len(interleaved) < len(d.SHIPPED_ITEMS):
        added = False
        for cat in ("artisan", "crops", "fish", "animal", "forage_mining"):
            arr = by_cat.get(cat, [])
            if idx_c < len(arr):
                interleaved.append(arr[idx_c])
                added = True
        if not added:
            break
        idx_c += 1
    shipped_pool = interleaved[: [18, 64, 118][i]]
    shipped_boost = {
        "348": [2, 180, 1420][i],
        "303": [1, 95, 760][i],
        "258": [18, 220, 540][i],
        "454": [1, 48, 410][i],
        "276": [1, 145, 390][i],
        "424": [1, 74, 290][i],
        "432": [1, 32, 240][i],
        "430": [1, 42, 185][i],
        "698": [6, 52, 165][i],
        "24": [24, 68, 120][i],
        "72": [2, 18, 46][i],
    }
    for tag, ids in dict(
        basicShipped=shipped_pool,
        fishCaught=list(range(128, 128 + [12, 36, 58][i])),
        archaeologyFound=list(range(96, 96 + [6, 22, 36][i])),
        mineralsFound=list(range(538, 538 + [8, 25, 42][i])),
        cookingRecipes=[f"Recipe_{n}" for n in range([4, 24, 52][i])],
        craftingRecipes=[f"Craft_{n}" for n in range([8, 42, 86][i])],
    ).items():
        group = add(p, tag)
        for idx_k, key in enumerate(ids):
            if tag in ("fishCaught", "archaeologyFound"):
                seq = pair(group, str(key), "ArrayOfInt")
                add(seq, "int", year)
                add(seq, "int", 20)
            elif tag == "basicShipped":
                qty = shipped_boost.get(str(key), max(1, (year * 3) + (idx_k % 7)))
                if qty <= 0:
                    qty = 1
                pair(group, str(key), "int").text = str(qty)
            else:
                pair(group, str(key), "int").text = str(year)
    achievements = add(p, "achievements")
    for a in range([3, 12, 24][i]):
        add(achievements, "int", a)
    locations = add(root, "locations")
    farm = add(
        locations,
        "GameLocation",
        typ="Farm",
        name="Farm",
        grandpaScore=4 if year == 3 else 0,
    )
    house = add(locations, "GameLocation", typ="FarmHouse", name="FarmHouse")
    chars = add(house, "characters")
    add(chars, "NPC", typ="Cat", name="橘子", petType="Cat")
    if year == 3:
        add(chars, "NPC", typ="Child", name="小满", age=2)
    structures = add(farm, "buildings")
    names = "奶糖 雪梨 松露 白露 蜜桃 栗子 云朵 橡果 豆沙 芝麻 糯米 花生 软糖 棉花 小麦 芋圆".split()
    layout = [
        ("Coop" if year == 1 else "Deluxe Coop", 25, 9, 6, 3),
        ("Deluxe Barn", 10, 8, 7, 4),
        ("Greenhouse", 39, 6, 11, 6),
        ("Big Shed", 59, 10, 7, 3),
        ("Silo", 19, 8, 3, 3),
        ("Fish Pond", 58, 29, 5, 5),
        ("Mill", 49, 31, 4, 2),
        ("Stable", 68, 10, 4, 2),
        ("Well", 34, 10, 3, 3),
    ]
    for j, (typ, x, y, w, h) in enumerate(layout[: [1, 5, 9][i]]):
        b = add(
            structures,
            "Building",
            buildingType=typ,
            tileX=x,
            tileY=y,
            tilesWide=w,
            tilesHigh=h,
            daysOfConstructionLeft=0,
        )
        if j < 2:
            animals = add(add(b, "indoors", typ="AnimalHouse"), "animals")
            for a in range([2, 4, 8][i]):
                uid = 8 * j + a + 1
                species = (
                    ["White Chicken", "Brown Chicken", "Duck", "Rabbit"]
                    if not j
                    else ["White Cow", "Pig", "Sheep", "Goat"]
                )[a % 4]
                pair(
                    animals,
                    uid,
                    "FarmAnimal",
                    name=names[uid - 1],
                    type=species,
                    age=8 + i * 42 - a,
                    friendshipTowardFarmer=210 + 300 * i + 20 * a,
                    happiness=224,
                    myID=uid,
                )
    terrain, objects = add(farm, "terrainFeatures"), add(farm, "objects")
    for x in range(8, 8 + 10 * year):
        for y in range(20, 20 + 5 * year):
            if x % 5 == 0 and y % 5 == 2:
                pair(objects, (x, y), "Object", name="Iridium Sprinkler", itemId="645")
            else:
                dirt = pair(terrain, (x, y), "TerrainFeature", "HoeDirt")
                seed = ["472", "490", "499"][i] if x < 28 else "Powdermelon"
                add(
                    dirt,
                    "crop",
                    seedIndex=seed,
                    indexOfHarvest=d.SEEDS.get(seed, seed),
                    currentPhase=4,
                )
    for x in range(6, 74):
        pair(terrain, (x, 16), "TerrainFeature", "Flooring")
    for x in range(6, 74, 3):
        for y in (41, 45, 49, 53):
            pair(
                terrain,
                (x, y),
                "TerrainFeature",
                "FruitTree" if x < 42 else "Tree",
                treeType=1,
            )
    for x in range(44, 44 + i * 10):
        for y in range(20, 25):
            pair(
                objects,
                (x, y),
                "Object",
                name="Keg" if x < 56 else "Preserves Jar",
                bigCraftable="true",
            )
    for key, v in dict(
        year=year,
        currentSeason=["spring", "fall", "winter"][i],
        dayOfMonth=[19, 22, 24][i],
        whichFarm="MeadowlandsFarm",
        gameVersion="1.6.15",
        goldenWalnutsFound=[0, 0, 93][i],
    ).items():
        add(root, key, v)
    return ET.tostring(root, encoding="utf-8", xml_declaration=True)


def landscape(index):
    rng = random.Random(index)
    w, h = 320, 180
    sky, light, hill, meadow, leaf, ink = [
        bytes.fromhex(c)
        for c in [
            "86c8d1 fff0bd 84a89b b4c877 53865a 224958",
            "e69877 ffd797 a48077 cf984e 996042 50344c",
            "8cabcc fff2df 929abc ece4d6 587897 334966",
            "343962 f0b487 735176 547476 376069 202e50",
        ][index].split()
    ]
    rows = [[sky] * w for _ in range(h)]

    def rect(x, y, a, b, color):
        for row in rows[max(y, 0) : y + b]:
            left, right = max(x, 0), min(w, x + a)
            if left < right:
                row[left:right] = [color] * (right - left)

    for y in range(95):
        c = bytes(int(a + (b - a) * y / 96) for a, b in zip(sky, light))
        rect(0, y, w, 1, c)
    for _ in range(33):
        x, y = rng.randrange(w), rng.randrange(15, 72)
        rect(x, y, rng.randrange(8, 42) if index != 3 else 1, 1, light)
    for y in range(-15, 16):
        r = int((225 - y * y) ** 0.5)
        rect(227 - r, 43 + y, 2 * r + 1, 1, light)
    for layer, c in enumerate((hill, leaf, meadow)):
        for x in range(w):
            y = (
                61
                + layer * 26
                + int(abs((x + 37 * layer) % 112 - 56) * (0.65 - layer * 0.23))
            )
            rect(x, y, 1, h, c)
    for y in range(115, h):
        x = 212 + int((y - 135) ** 2 / 30)
        rect(x, y, y - 90, 1, sky)
        rect(x + rng.randrange(y - 90), y, 10, 1, light)
        for _ in range(7):
            rect(rng.randrange(200), y, 2, 1, rng.choice([leaf, light]))
    rect(86, 92, 57, 34, light)
    rect(126, 78, 7, 22, ink)
    for y in range(23):
        rect(
            96 - y,
            73 + y,
            35 + y * 2,
            1,
            ink if y % 6 == 0 else bytes.fromhex("b8553f"),
        )
    rect(97, 103, 11, 23, ink)
    rect(117, 102, 16, 12, ink)
    for x in (119, 126):
        rect(x, 104, 5, 8, light)
    for x, y, s in [
        (30, 135, 34),
        (61, 128, 23),
        (160, 129, 19),
        (295, 137, 32),
        (8, 174, 53),
        (318, 178, 46),
    ]:
        rect(x - 2, y - 18, 5, 20, ink)
        for offset in (0, 10, 20):
            for j in range(s):
                rect(
                    x - j // 2,
                    y - s - 28 + offset + j,
                    j + 1,
                    1,
                    leaf if j < s * 0.65 else ink,
                )
    raw = b"".join(b"".join(row) for row in rows)
    try:
        from PIL import Image
    except ImportError:

        def chunk(tag, data):
            return (
                struct.pack(">I", len(data))
                + tag
                + data
                + struct.pack(">I", zlib.crc32(tag + data))
            )

        scan = b"".join(b"\0" + b"".join(row) for row in rows)
        return (
            b"\x89PNG\r\n\x1a\n"
            + chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0))
            + chunk(b"IDAT", zlib.compress(scan))
            + chunk(b"IEND", b"")
        )
    from io import BytesIO

    out = BytesIO()
    Image.frombytes("RGB", (w, h), raw).resize(
        (1280, 720), Image.Resampling.NEAREST
    ).save(out, "PNG")
    return out.getvalue()


def generate_demo(folder, build=True):
    folder = Path(folder)
    for year, season in enumerate(("Spring", "Fall", "Winter"), 1):
        target = folder / "saves" / f"Year{year}_{season}"
        target.mkdir(parents=True, exist_ok=True)
        (target / "Lin_384729104").write_bytes(make_save(year))
    shots = folder / "screenshots"
    shots.mkdir(parents=True, exist_ok=True)
    captions = {}
    for i, caption in enumerate(
        ("春水绕过屋檐", "秋天的最后一束光", "初雪落在松枝上", "为归家的人留一盏灯")
    ):
        name = f"20240{i+3}15180{i}00_1.png"
        (shots / name).write_bytes(landscape(i))
        captions[name] = caption
    (shots / "captions.json").write_text(
        json.dumps(captions, ensure_ascii=False), "utf8"
    )
    if build:
        from .renderer import build_book

        return build_book(
            folder / "saves",
            folder / "demo_book",
            shots,
            source="demo",
            single_file=True,
        )
