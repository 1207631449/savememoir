import tempfile
import unittest
import zipfile
from unittest.mock import patch
from pathlib import Path

from savememoir.demo_gen import make_save
from savememoir.parsers import parse_save
from savememoir.parsers.stardew import LIMIT

OLD = b"""<SaveGame xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance">
<player><name>Lin</name><farmName>Vale</farmName><spouse>Leah</spouse>
<mailReceived><string>jojaMember</string><string>jojaVault</string></mailReceived>
<friendships><item><key><string>Leah</string></key><value><Friendship>
<points>3000</points><relation>Married</relation>
<weddingDate><year>2</year><season>2</season><dayOfMonth>14</dayOfMonth></weddingDate>
</Friendship></value></item></friendships></player>
<gameVersion>1.5.6</gameVersion><whichFarm>2</whichFarm><year>3</year>
<stats><daysPlayed>210</daysPlayed><itemsCooked>15</itemsCooked></stats>
<locations><GameLocation xsi:type="Farm"><animals><item><key><long>2</long></key>
<value><FarmAnimal><name>Clover</name><type>Goat</type></FarmAnimal></value></item></animals>
<terrainFeatures><item><key><Vector2><X>105</X><Y>-3</Y></Vector2></key>
<value><TerrainFeature xsi:type="Tree"/></value></item></terrainFeatures>
</GameLocation></locations></SaveGame>"""


class Saves(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory(dir=".")
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.path = self.root / "Lin_12"

    def test_legacy(self):
        self.path.write_bytes(OLD)
        (self.root / "SaveGameInfo").write_text("bad")
        (self.root / "Lin_12_old").write_text("bad")
        b = parse_save(self.root, "en")
        self.assertEqual(b.meta.days_played, 210)
        self.assertEqual(b.fact_ledger.route, "joja")
        self.assertEqual(b.fact_ledger.wedding_date, "Year 2 · Fall 14")
        self.assertEqual(b.relationships[0].hearts, 12)
        self.assertEqual(b.animals[0].name, "Clover")
        self.assertEqual((b.farm_map.width, b.farm_map.min_y), (106, -3))
        self.assertEqual(b.farm_map.farm_type, "Forest")
        self.assertNotIn("evaluation", [e.id for c in b.chapters for e in c.events])

    def test_real_cloud_156_quirks(self):
        xml = b"""\xef\xbb\xbf<?xml version="1.0" encoding="utf-8"?><SaveGame xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance">
<player><name>CX</name><farmName>CX1</farmName><catPerson>true</catPerson>
<fishCaught><item><key><int>128</int></key><value><ArrayOfInt><int>4</int><int>12</int></ArrayOfInt></value></item></fishCaught>
<friendshipData><item><key><string>Henchman</string></key><value><Friendship><Points>250</Points><Status>Friendly</Status></Friendship></value></item></friendshipData>
<stats><daysPlayed>269</daysPlayed><fishCaught>1363</fishCaught>
<specificMonstersKilled><item><key><string>Green Slime</string></key><value><int>99</int></value></item></specificMonstersKilled>
</stats></player>
<gameVersion>1.5.6</gameVersion><whichFarm>0</whichFarm><year>3</year><currentSeason>summer</currentSeason><dayOfMonth>17</dayOfMonth>
<locations><GameLocation xsi:type="Farm">
<buildings>
<Building><buildingType>Shipping Bin</buildingType><tileX>71</tileX><tileY>14</tileY><tilesWide>2</tilesWide><tilesHigh>1</tilesHigh></Building>
<Building><buildingType>Stone Cabin</buildingType><tileX>47</tileX><tileY>15</tileY><tilesWide>5</tilesWide><tilesHigh>3</tilesHigh></Building>
</buildings>
<objects><item><key><Vector2><X>10</X><Y>10</Y></Vector2></key><value><Object><name>Tapper</name><bigCraftable>true</bigCraftable></Object></value></item></objects>
</GameLocation></locations></SaveGame>"""
        cloud = self.root / "%WinAppDataRoaming%StardewValley_Saves_Mr.CX_363270348"
        cloud.write_bytes(xml)
        b = parse_save(cloud, "zh")
        self.assertEqual(b.collection_summary["fishCaught"], 1)
        self.assertEqual(b.stats_summary["fishCaught"], 1363)
        self.assertNotIn("Green Slime", b.stats_summary)
        self.assertEqual(b.stats_summary["petType"], "猫")
        self.assertEqual(b.relationships[0].display_name, "哥布林仆从")
        self.assertEqual(
            [x.display_name for x in b.farm_map.buildings], ["出货箱", "石屋小屋"]
        )
        self.assertEqual(b.farm_map.tiles[0].label, "树液采集器")

    def test_current(self):
        self.path.write_bytes(make_save())
        b = parse_save(self.path)
        self.assertEqual(
            (b.meta.days_played, b.stats_summary["cropsShipped"]), (332, 4650)
        )
        self.assertEqual(b.fact_ledger.route, "community_center")
        self.assertEqual(len(b.fact_ledger.completed_rooms), 6)
        self.assertEqual(b.fact_ledger.wedding_date, "第2年 · 秋 14日")
        self.assertEqual(len(b.relationships), 24)
        self.assertEqual(b.relationships[0].name, "Leah")
        self.assertEqual(b.fact_ledger.pet_name, "橘子")
        self.assertEqual(b.fact_ledger.children, ["小满"])
        self.assertTrue(b.skills[0].mastered)
        self.assertEqual(b.stats_summary["skullCavern"], 118)
        m = b.farm_map
        self.assertEqual(m.farm_type, "Meadowlands")
        self.assertEqual(len(m.buildings), 9)
        self.assertEqual(len(m.buildings[1].animals), 8)
        self.assertEqual(len(b.animals), 16)
        self.assertGreater(m.layer_counts["crop"], 100)
        self.assertTrue(
            {"小桶", "上古水果", "铱制洒水器"} <= {v.label for v in m.tiles}
        )

    def test_evolution_and_archive(self):
        for i in range(3):
            p = self.root / str(i) / "save.xml"
            p.parent.mkdir()
            p.write_bytes(make_save(3 - i))
        b = parse_save(self.root)
        self.assertEqual([p.year for p in b.snapshots], [1, 2, 3])
        self.assertEqual(
            [e.id for c in b.chapters for e in c.events].count("wedding"), 1
        )
        self.assertEqual(b.meta.year, 3)
        path = self.root / "backup.zip"
        with zipfile.ZipFile(path, "w") as z:
            z.writestr("root/Lin_123", OLD)
            z.writestr("root/SaveGameInfo", "bad")
        self.assertEqual(parse_save(path).meta.game_version, "1.5.6")

    def test_unsafe(self):
        with zipfile.ZipFile(self.root / "large.zip", "w") as archive:
            archive.writestr("save.xml", OLD)
        with patch("savememoir.parsers.stardew.MB", 1):
            with self.assertRaisesRegex(ValueError, "100 MB"):
                parse_save(self.root / "large.zip")
        for name in ["../test.xml", r"C:\outside", "/file", r"..\file"]:
            zpath = self.root / "bad.zip"
            with zipfile.ZipFile(zpath, "w") as z:
                z.writestr(name, OLD)
            with self.assertRaisesRegex(ValueError, "Unsafe"):
                parse_save(zpath)
        for encoding in ("utf-8", "utf-16"):
            self.path.write_bytes(
                '<!DOCTYPE foo [<!ENTITY x "abc">]><SaveGame/>'.encode(encoding)
            )
            with self.assertRaisesRegex(ValueError, "DOCTYPE"):
                parse_save(self.path)
        with self.path.open("wb") as file:
            file.truncate(LIMIT + 1)
        with self.assertRaisesRegex(ValueError, "80 MB"):
            parse_save(self.path)
