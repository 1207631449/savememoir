"""Canonical identifiers stay English even in a Chinese edition."""

SEASONS = ["spring", "summer", "fall", "winter"]
PEOPLE = dict(
    zip(
        "Abigail Alex Elliott Emily Haley Harvey Leah Maru Penny Sam Sebastian Shane Caroline Clint Demetrius Dwarf Evelyn George Gus Jas Jodi Kent Krobus Leo Lewis Linus Marnie Pam Pierre Robin Sandy Vincent Willy Wizard".split(),
        "阿比盖尔 亚历克斯 艾利欧特 艾米丽 海莉 哈维 莉亚 玛鲁 潘妮 山姆 塞巴斯蒂安 谢恩 卡洛琳 克林特 德米特里厄斯 矮人 艾芙琳 乔治 格斯 贾斯 乔迪 肯特 科罗布斯 雷欧 刘易斯 莱纳斯 玛妮 潘姆 皮埃尔 罗宾 桑迪 文森特 威利 法师".split(),
    )
)
PEOPLE.update(
    {
        "Morris": "莫里斯",
        "Marlon": "马龙",
        "Gil": "吉尔",
        "Henchman": "哥布林仆从",
        "Birdie": "贝蒂",
        "Professor Snail": "蜗牛教授",
        "Gunther": "冈瑟",
        "Mr. Qi": "齐先生",
        "Qi": "齐先生",
        "Fizz": "菲兹",
        "Bouncer": "保安",
    }
)
ROMANCE = set(list(PEOPLE)[:12])
FARMS = [
    "Standard",
    "Riverland",
    "Forest",
    "Hilltop",
    "Wilderness",
    "FourCorners",
    "Beach",
    "Meadowlands",
]
FARM_NAMES = dict(
    zip(
        FARMS,
        "标准农场 河边农场 森林农场 山顶农场 荒野农场 四角农场 海滩农场 草原农场".split(),
    )
)
ROOMS = dict(
    zip(
        "ccBoilerRoom ccCraftsRoom ccPantry ccFishTank ccBulletin ccVault".split(),
        "锅炉房 工艺室 茶水间 鱼缸 布告栏 金库".split(),
    )
)
MAIL = {
    "ccIsComplete": "社区中心修复",
    "ccMovieTheater": "电影院",
    "jojaMember": "Joja 会员",
    "willyBoatFixed": "姜岛航线",
}
SKILLS = dict(
    zip(
        "farming fishing foraging mining combat".split(),
        "耕种 钓鱼 采集 采矿 战斗".split(),
    )
)
PROFS = dict(
    zip(
        "Rancher Tiller Coopmaster Shepherd Artisan Agriculturist Fisher Trapper Angler Pirate Mariner Luremaster Forester Gatherer Lumberjack Tapper Botanist Tracker Miner Geologist Blacksmith Prospector Excavator Gemologist Fighter Scout Brute Defender Acrobat Desperado".split(),
        "牧场主 农耕人 鸡舍大师 牧羊人 工匠 农业学家 渔夫 捕猎者 垂钓者 海盗 水手 诱饵大师 护林人 采集者 伐木工 萃取者 植物学家 追踪者 矿工 地质学家 铁匠 勘探者 挖掘者 宝石专家 战士 侦察兵 野蛮人 防御者 特技者 亡命徒".split(),
    )
)
NAMES = {
    "Barn": "畜棚",
    "Big Barn": "大畜棚",
    "Deluxe Barn": "豪华畜棚",
    "Coop": "鸡舍",
    "Big Coop": "大鸡舍",
    "Deluxe Coop": "豪华鸡舍",
    "Shed": "大棚",
    "Big Shed": "大型酿造棚",
    "Fish Pond": "鱼塘",
    "Greenhouse": "温室",
    "Mill": "磨坊",
    "Silo": "筒仓",
    "Stable": "马厩",
    "Well": "水井",
    "Slime Hutch": "史莱姆屋",
    "Junimo Hut": "祝尼魔小屋",
    "Cabin": "小屋",
    "Stone Cabin": "石屋小屋",
    "Plank Cabin": "木板小屋",
    "Log Cabin": "原木小屋",
    "Shipping Bin": "出货箱",
    "Gold Clock": "黄金时钟",
    "Earth Obelisk": "大地图腾柱",
    "Water Obelisk": "水之图腾柱",
    "Desert Obelisk": "沙漠图腾柱",
    "Island Obelisk": "姜岛图腾柱",
    "Pet Bowl": "宠物碗",
    "Farmhouse": "农舍",
    "Keg": "小桶",
    "Preserves Jar": "罐头瓶",
    "Bee House": "蜂房",
    "Chest": "箱子",
    "Sprinkler": "洒水器",
    "Quality Sprinkler": "优质洒水器",
    "Iridium Sprinkler": "铱制洒水器",
    "Scarecrow": "稻草人",
    "Deluxe Scarecrow": "豪华稻草人",
    "Rarecrow": "珍奇乌鸦",
    "Cheese Press": "压酪机",
    "Mayonnaise Machine": "蛋黄酱机",
    "Crystalarium": "宝石复制机",
    "Lightning Rod": "避雷针",
    "Cask": "木桶",
    "Furnace": "熔炉",
    "Tapper": "树液采集器",
    "Heavy Tapper": "重型树液采集器",
    "Mini-Obelisk": "迷你图腾尖塔",
    "Oil Maker": "产油机",
    "Sewing Machine": "缝纫机",
    "Farm Computer": "农场电脑",
    "Recycling Machine": "回收机",
    "Singing Stone": "歌唱石",
    "Charcoal Kiln": "煤炭窑",
    "Stone Owl": "石猫头鹰",
    "Loom": "织布机",
    "Seed Maker": "种子生产器",
    "Wood Chipper": "碎木机",
    "Solar Panel": "太阳能板",
    "Bone Mill": "碎骨机",
    "Deconstructor": "分解机",
    "Hopper": "加料器",
    "Geode Crusher": "晶球破开器",
    "Workbench": "工作台",
    "Mini-Shipping Bin": "迷你出货箱",
    "Mini-Jukebox": "迷你点唱机",
    "Worm Bin": "蚯蚓箱",
    "Deluxe Worm Bin": "高级蚯蚓箱",
    "Slime Incubator": "史莱姆孵化器",
    "Slime Egg-Press": "史莱姆压蛋器",
    "Auto-Grabber": "自动采集器",
    "Auto-Petter": "自动抚摸机",
    "Heater": "取暖器",
    "Fish Smoker": "熏鱼机",
    "Dehydrator": "烘干机",
    "Bait Maker": "鱼饵制造机",
    "Statue Of Perfection": "完美雕像",
    "Statue Of True Perfection": "真正完美雕像",
    "Statue Of Endless Fortune": "无尽财富雕像",
    "Cow": "奶牛",
    "White Cow": "白牛",
    "Brown Cow": "棕牛",
    "Goat": "山羊",
    "Pig": "猪",
    "Sheep": "绵羊",
    "Duck": "鸭",
    "Rabbit": "兔子",
    "White Chicken": "白鸡",
    "Brown Chicken": "棕鸡",
    "Blue Chicken": "蓝鸡",
    "Void Chicken": "虚空鸡",
    "Golden Chicken": "金鸡",
    "Dinosaur": "恐龙",
    "Ostrich": "鸵鸟",
    "Cat": "猫",
    "Dog": "狗",
    "Turtle": "龟",
    "Tree": "树",
    "FruitTree": "果树",
    "Grass": "草地",
    "Bush": "灌木",
    "Flooring": "步道",
    "HoeDirt": "耕地",
    "Stump": "树桩",
    "Boulder": "巨石",
    "Meteorite": "陨石",
    "Log": "原木",
    "Pet": "宠物",
}
CROPS = {
    "454": ("Ancient Fruit", "上古水果"),
    "24": ("Parsnip", "防风草"),
    "188": ("Green Bean", "青豆"),
    "190": ("Cauliflower", "花椰菜"),
    "192": ("Potato", "土豆"),
    "254": ("Melon", "甜瓜"),
    "256": ("Tomato", "西红柿"),
    "258": ("Blueberry", "蓝莓"),
    "260": ("Hot Pepper", "辣椒"),
    "262": ("Wheat", "小麦"),
    "264": ("Radish", "萝卜"),
    "266": ("Red Cabbage", "红叶卷心菜"),
    "268": ("Starfruit", "杨桃"),
    "270": ("Corn", "玉米"),
    "272": ("Eggplant", "茄子"),
    "274": ("Artichoke", "洋蓟"),
    "276": ("Pumpkin", "南瓜"),
    "278": ("Bok Choy", "小白菜"),
    "280": ("Yam", "山药"),
    "282": ("Cranberries", "蔓越莓"),
    "284": ("Beet", "甜菜"),
    "400": ("Strawberry", "草莓"),
    "433": ("Coffee Bean", "咖啡豆"),
    "304": ("Hops", "啤酒花"),
    "832": ("Pineapple", "菠萝"),
    "Carrot": ("Carrot", "胡萝卜"),
    "Powdermelon": ("Powdermelon", "霜瓜"),
}
SEEDS = dict(
    zip(
        map(str, range(472, 490)),
        "24 188 190 192 248 250 252 254 256 258 260 262 264 266 268 270 272 274".split(),
    )
)
SEEDS.update(
    {"499": "454", "745": "400", "490": "276", "493": "282", "833": "832", "302": "304"}
)
OBJECTS = {
    "(BC)12": "Keg",
    "(BC)15": "Preserves Jar",
    "(BC)10": "Bee House",
    "(BC)130": "Chest",
    "(O)599": "Sprinkler",
    "(O)621": "Quality Sprinkler",
    "(O)645": "Iridium Sprinkler",
}
