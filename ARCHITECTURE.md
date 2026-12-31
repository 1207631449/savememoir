# `savememoir` 架构与实现详解

> 本文档说明 **`savememoir` v0.2.0（单机游戏存档与截图回忆录生成器）** 的插件化架构、星露谷真机存档断代算法、数据流动与双模式交互前端实现。

---

## 1. 设计哲学与核心取舍

市面上的游戏年度报告通常只给“玩了多少小时”，读不到玩家在存档里亲手经营的真实经历；而单一游戏解析脚本又难以扩展。`savememoir` 的核心设计原则是：

1. **统一中间表示（`Memoir` IR）+ 插件解析器**：解析层只负责从特定游戏存档中抽取“不可篡改的客观事实（`FactLedger` + 编年事件 + 地图 + 羁绊）”，叙事层和前端渲染层完全游戏无关，方便社区通过 `CONTRIBUTING_PARSERS.md` 接入《环世界》《我的世界》等新游戏。
2. **真机单存档也能自动分年（地层学断代算法）**：大多数玩家只有一份最新云存档，没有每年手动备份。针对《星露谷物语》，利用其只追加不重排的 `<mailReceived>` 日历锚点信件与动物年龄反推，把一份 3 年终局单存档精准拆回第 1/2/3 年编年史。
3. **事实锚定、零幻觉叙事**：默认 0 API 费离线输出 3 种风格（田园手账 / 编年史 / 考据馆藏）+ 年度农夫灵魂签；若启用远端 LLM（OpenAI 兼容 / Gemini），必须经过确定性数字/事实核验器，若模型胡编金币数或配偶名立即回退离线文本，保证回忆录零幻觉。
4. **阅读双模一体**：一套静态 HTML 产物同时内置 **QQ 音乐/B 站式沉浸翻页模式（Story Deck）** 与 **可打印精装 PDF 的长卷典藏模式（Book View）**，完全离线且 `file://` 可直接双击打开。

---

## 2. 整体系统架构图

```mermaid
flowchart LR
    subgraph Input["输入层 (只读不改原存档)"]
        SAV["单存档 XML / 多年度快照目录 / Steam 云存档 / ZIP"]
        SHOT["可选: Steam 截图目录 + captions.json"]
    end

    subgraph Core["Python 编译流水线 (src/savememoir/)"]
        REG["parsers/__init__.py (ParserRegistry 自动嗅探)"]
        SDV["parsers/stardew.py + stardew_data.py (1.5 & 1.6 XML + 地层断代)"]
        IR["models.py (Memoir 统一中间表示 + FactLedger)"]
        PIC["screenshots.py (时间解析 + EXIF 旋转 + 缩略图)"]
        NAR["narrator.py (3 风格离线文稿 + 灵魂签 + 可选事实核验 LLM)"]
        REN["renderer.py (HTML/CSS/JS 装配 + 流式 Base64 单文件 + ZIP)"]
    end

    subgraph Output["静态回忆录产物"]
        SITE["index.html + memoir.css + memoir.js + memoir.json + media/"]
        ONE["savememoir.html (单文件便携版)"]
        ZIP["savememoir.zip (含 .nojekyll 可直传 GitHub Pages)"]
    end

    subgraph Entry["交互入口"]
        CLI["cli.py (build / inspect / demo / studio)"]
        STUDIO["studio.py + studio/* (本机拖拽工作台)"]
    end

    SAV --> REG --> SDV --> IR
    SHOT --> PIC --> IR
    IR --> NAR --> REN
    REN --> SITE
    REN --> ONE
    REN --> ZIP
    CLI --> REN
    STUDIO --> REN
```

---

## 3. 输入 → 中间表示（IR）→ 输出 数据流动

### 3.1 输入形态与安全读取
- **存档输入**：支持单个无扩展名 XML（如 Steam 云端下载的 `%WinAppDataRoaming%StardewValley_Saves_...`）、包含多年份快照的文件夹、或 `.zip` 压缩包（全内存读取，绝不把压缩包解压到磁盘，严防 Zip-Slip 与 XXE 实体注入，单 XML 限 80 MB、ZIP 限 100 MB）。
- **截图输入**：支持 `.png`/`.jpg`/`.webp`，自动识别 Steam 命名格式 `YYYYMMDDHHMMSS_N.jpg` 的精确拍摄时间（回退文件 `mtime`），并可选读取 `captions.json` 图注。

### 3.2 核心中间表示（[src/savememoir/models.py](src/savememoir/models.py)）
`Memoir` 聚合了 12 个强类型数据块：
- `meta: MemoirMeta`（游戏版本、农场名、天数、游玩时长、总收益、当前日期、快照数）
- `fact_ledger: FactLedger`（**叙事与 AI 核验的唯一事实账本**：配偶、婚期、子女、宠物、社区中心/Joja 路线、建筑数、动物数、最深矿层、估算完美度）
- `chapters: list[Chapter]`（按年切分的编年章节，每章包含 `events: list[TimelineEvent]` 与按时间区间自动分配的 `screenshots: list[MediaAttachment]`）
- `farm_map: FarmMapData`（按真实存档网格坐标提取的 `buildings` 与 `tiles` 及图层统计）
- `relationships: list[RelationshipNode]`（按 4 圈层划分的村民好感数据：`spouse` / `inner ≥8♥` / `friend 4-7♥` / `acquaintance <4♥`）
- `skills`、`animals`、`pets`、`children`、`snapshots`（多快照成长折线）、`stats_summary` 与 `collection_summary`（**严格分离**，避免 1.5.6 中 `fishCaught` 鱼种数与总钓起次数同名覆盖）
- `preface` / `epilogue` / `badges` / `persona`（年度农夫灵魂签称号、金句与标签）

### 3.3 《星露谷》单存档地层学断代算法（[src/savememoir/parsers/stardew.py](src/savememoir/parsers/stardew.py)）
当玩家只拖入**一份终局存档**时，解析器执行两项确定性时间重构：
1. **`<mailReceived>` 锚点地层夹逼（`mail_stratigraphy`）**：
   - 星露谷的 `<mailReceived>` 按领取先后顺序追加，其中包含周期性日历信件（正则 `^(spring|summer|fall|winter)_(\d+)_(\d+)$`，以及 `hasSeenGrandpaNote` → 第 3 年春 1 日）。
   - 解析器先过滤出时间单调递增的合法锚点序列，再用每个里程碑信件（如社区中心完成、矿井 120 层、冒险家公会、头骨山洞、博物馆奖励、姜岛解锁等）在列表中的下标位置，夹逼出精确的前后日历区间（如 `约 第2年 · 春 6–15日`），从而将其归入真实的对应年份章节。
2. **动物年龄反推入住日**：
   - 利用 `入住日 = daysPlayed - animal.age` 精确反推出农场首批牲畜的真实入住日期（如第 2 年夏 27 日）。
3. **1.5.6 与 1.6 双版本兼容**：自动识别 1.5.6 的 `<player><stats>` 平铺字段 + `<catPerson>` 布尔值，以及 1.6 的 `<stats><Values><item>` 键值字典 + 字符串型 `whichFarm` + `whichPetType`，并将 75+ 中后期建筑/物品/动物完整映射为中英文双语名称（`stardew_data.py`）。

### 3.4 渲染与流式内联输出（[src/savememoir/renderer.py](src/savememoir/renderer.py)）
- JSON 注入 `<script id="data" type="application/json">` 前严格转义 `<`、`>`、`&` 为 `\u003c`、`\u003e`、`\u0026`，杜绝 `</script>` 注入。
- 生成单文件 `savememoir.html` 时，`write_inline()` 以 `3 × 65536` 字节（3 的整数倍，避免 Base64 截断补位错误）分块流式编码嵌入图片，即使大图多张也低内存不 OOM。

---

## 4. 核心模块逐一拆解

| 模块路径 | 核心职责与实现细节 |
| :--- | :--- |
| [src/savememoir/models.py](src/savememoir/models.py) | 定义跨游戏通用的 `Memoir` 中间表示与全部序列化 dataclass。 |
| [src/savememoir/parsers/__init__.py](src/savememoir/parsers/__init__.py) | `BaseSaveParser` 抽象基类与 `ParserRegistry` 注册嗅探机制。 |
| [src/savememoir/parsers/stardew.py](src/savememoir/parsers/stardew.py) | 星露谷 1.5/1.6 深度 XML 解析器、多快照演进对比、单存档地层断代、动物入住反推、农场建筑与地块坐标抽取。 |
| [src/savememoir/parsers/stardew_data.py](src/savememoir/parsers/stardew_data.py) | 村民中文名与可攻略表、职业名、中后期建筑/加工设备/动物中英词典。 |
| [src/savememoir/screenshots.py](src/savememoir/screenshots.py) | 魔数校验（PNG/JPG/WEBP）、纯二进制头解析宽高、Pillow `exif_transpose` 先正方向再 `thumbnail(1920×1440)` 清空 EXIF 元数据、按时间线均分挂章。 |
| [src/savememoir/narrator.py](src/savememoir/narrator.py) | 离线 3 风格双语生成 + 确定性年度农夫灵魂签（`persona`）+ 可选 stdlib `urllib` 远端 AI 史官（带事实数字守卫，超纲或超时静默回退并记录脱敏警告）。 |
| [src/savememoir/renderer.py](src/savememoir/renderer.py) | 静态目录、流式单文件 HTML、含 `.nojekyll` 的 Pages ZIP 三合一导出。 |
| [src/savememoir/studio.py](src/savememoir/studio.py) | 本机回环 Studio 服务：管理临时隔离目录、接受主存档/ZIP/截图上传、支持一键示例生成与实时预览导出。 |
| [src/savememoir/book/memoir.js](src/savememoir/book/memoir.js) | 710 行零依赖双模前端交互引擎（详见第 5 节）。 |

---

## 5. 双模式沉浸式前端与安全设计

### 5.1 Story Deck vs Book View（[memoir.js](src/savememoir/book/memoir.js) / [memoir.css](src/savememoir/book/memoir.css)）
1. **默认模式 `mode="story"`（沉浸翻页，QQ 音乐 / B 站风格）**：
   - 采用全屏纵向弹性布局（`100dvh` + `main { flex: 1; min-height: 0 }`），共 9+ 页：封面门扉 → 时光刻度数字滚动揭示 → 每年独立篇章页（带季节漂浮粒子、拍立得灯箱、可滚里程碑卡）→ 交互式 SVG 农场航拍图 → 星夜村民羁绊星图 → 五项技能与牧场生灵录 → 年度农夫灵魂签海报卡。
   - **安全居中防裁切布局**：每页 `.slide` 为顶部起始可滚动容器，`.slide-inner` 用 `margin: auto 0` 实现“短内容垂直居中、长内容从顶留白向下完整滚动”，并通过 `.slide::after` 预留底部避让区避免翻页胶囊遮挡卡片；滚轮/触控支持嵌套内滚动感知（长页先滑到底再翻下一页）。
2. **典藏模式 `mode="book"`（长卷与打印 PDF）**：
   - 顶栏一键切换，并在触发 `beforeprint` 时自动切到长卷模式，配合 `@media print` 产出干净 A4 排版，含 32 项精选生涯账本 + 其余原始统计项折叠 `<details>`。
3. **高密 SVG 交互细节**：
   - 农场地图按真实坐标渲染建筑与地块，默认优先选中首个有动物的建筑，自定义陶土金 `.selected` 发光替代浏览器缩放黑框。
   - 村民星图在单圈超过 16 人时自动交错标签上下偏移，避免 26 位村民挤在同一外圈时文字重叠。

### 5.2 安全与隐私约束
- XML 解析前置禁止 `<!DOCTYPE` / `<!ENTITY` 防 XXE；ZIP 拒绝绝对路径、盘符、符号链接与 `..` 穿越。
- Studio 严格仅绑 `127.0.0.1`，校验 `Host` / `Origin` / `Referer`，严苛 CSP；AI API Key 仅存请求内存，绝不写入生成的 HTML、JSON、ZIP 或临时目录。
- 前端零 `innerHTML` / `eval`，所有 DOM 与 SVG 节点纯代码创建。

---

## 6. 扩展新游戏指南

新增一款游戏只需继承 `BaseSaveParser`（实现 `sniff()` 与 `parse()`）产出标准 `Memoir` 对象并注册到 `ParserRegistry`，即可自动复用整套双语叙事、灵魂签、Story Deck 翻页动效、长卷打印和本地 Studio。详细接口规范见 [CONTRIBUTING_PARSERS.md](CONTRIBUTING_PARSERS.md)。
