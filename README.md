# SaveMemoir

> **Turn your 100-hour single-player game save and Steam screenshots into a publication-grade interactive memoir — zero third-party dependencies, 100% offline, printable to PDF, and shareable as a single HTML file.**
>
> **把你在《星露谷物语》里倾注上百小时的本地存档与 Steam 截图，一键编成一本值得珍藏的出版级互动回忆录——真实坐标 SVG 农场航拍图、村民羁绊星图、拍立得时空画廊、跨年成长曲线、零重依赖、支持拖拽 GUI 与可选 AI 史官润色。**

### 📖 Live Interactive Sample Book / 立即在线翻阅精装样书

**[翻阅《青溪农场 · 三年纪》（138 小时 · 3 份年度快照 · 9 座建筑 · 16 只动物 · 24 位村民 · 4 幅水彩记忆明信片）→](https://1207631449.github.io/savememoir/)**

*支持右上角一键切换 **羊皮手账 / 星夜典藏** 双主题、点击农场建筑查看禽舍动物花名册、点击星图探索每位村民羁绊、点击照片打开高清灯箱，以及 `Ctrl+P` 导出精装书排版 PDF。*

| 精装封面与版画扉页 / Hardcover & Linocut Frontispiece | 鹈鹕镇编年史与记忆明信片 / Annals & Memory Polaroids |
| :---: | :---: |
| ![Cover](assets/preview_cover.png) | ![Chronicle](assets/preview_chronicle.png) |

| 真实坐标 SVG 农场航拍图 / Interactive SVG Farm Atlas | 鹈鹕镇羁绊星图 / Villager Relationship Constellation |
| :---: | :---: |
| ![Farm Atlas](assets/preview_farm_map.png) | ![Constellation](assets/preview_constellation.png) |

---

## 🎨 SaveMemoir Studio（本地拖拽式可视化工作台 / Local Web GUI）

不会用命令行？运行 **`savememoir studio`**（或在 Windows 上直接双击根目录的 [`启动 SaveMemoir Studio.bat`](启动%20SaveMemoir%20Studio.bat)），把你的星露谷存档（无后缀主文件 / XML / `.zip`）与 Steam 截图直接拖进浏览器窗口，几秒就能实时翻阅回忆录并导出**单文件自包含 HTML**（可直接发给朋友双击打开）或**带 `.nojekyll` 的静态站点 `.zip`**。

![SaveMemoir Studio](assets/preview_studio.png)

---

## 核心特性 / Features

- **《星露谷物语》1.5 & 1.6 深度 XML 解析**：支持单存档主文件、存档文件夹、`.zip` 压缩备份，以及**多年度历史快照文件夹**（自动按年季排序生成总收入、建筑与畜牧跨年成长折线图）；兼容 1.5 直接统计节点与 1.6 `<stats><Values>` 字典、草原农场、精通 Mastery、结婚纪念日 `WeddingDate`、宠物与子女、社区中心 6 房或 Joja 路线。
- **交互式 SVG 农场航拍地图**：按存档真实 `(tileX, tileY)` 坐标还原所有建筑、作物田、果树林木、步道、洒水器与酿造小桶；支持图层筛选、缩放，以及悬停/点击建筑直接查看内部饲养的所有动物名字与好感心数。
- **交互式 SVG 村民羁绊星图**：以农夫为中心构建四层星轨（伴侣/室友 → 挚友 8–10★ → 好友 4–7★ → 相识 1–3★），附可筛选人物名录与婚礼纪念档案。
- **Steam 截图时空嵌合**：自动解析 Steam 经典截图命名 `YYYYMMDDHHMMSS_N.jpg` 与修改时间（支持同目录 `captions.json` 自定义回忆注脚），按拍摄序优雅排入各年篇章并支持点击灯箱放大。
- **零成本离线三文风 + 可选事实锚定 AI 史官**：
  - 默认 **100% 离线零 API 费**，内置 **田园手账 (`pastoral`)** / **史诗编年史 (`chronicle`)** / **星露谷考据档案 (`archival`)** 三种文风 × 中英双语；
  - 可选接入 OpenAI 兼容或 Gemini API 升级文学润色，内置 **Fact-Anchor 事实校验护栏**（严格核验农夫名、农场名、配偶、年份与金币数不漂移，异常自动回退离线文稿，且 API Key 绝不落盘）。
- **零重依赖 & 插件化多游戏架构**：核心引擎 **100% Python 3.10+ 标准库**，前端零构建、零 `innerHTML`（全面防 XSS）；底层采用游戏无关的 `Memoir` IR 与 `BaseSaveParser` 插件接口，欢迎社区 PR 扩展《环世界》《泰拉瑞亚》《我的世界》《十字军之王 3》等，详见 [`CONTRIBUTING_PARSERS.md`](CONTRIBUTING_PARSERS.md)。

---

## 快速开始 / Quick Start

需要 **Python 3.10+**（核心功能零第三方依赖；可选安装 `Pillow` 用于导入大图时自动缩放与 EXIF 旋转校正：`python -m pip install ".[images]"`）。

### 方式一：本地拖拽 GUI（推荐）

Windows 用户直接双击 [`启动 SaveMemoir Studio.bat`](启动%20SaveMemoir%20Studio.bat)，或在项目根目录执行：

```powershell
$env:PYTHONPATH = "src"
python -m savememoir studio
```

浏览器将自动打开 `http://127.0.0.1:18090/`（端口占用自动顺延）。没有现成存档时，可点击 **「✧ 一键载入星露谷三年样书」** 立即体验完整流程。

> **星露谷存档在哪？**
> - Windows：`%APPDATA%\StardewValley\Saves\<农夫名>_<数字>\`
> - macOS / Linux：`~/.config/StardewValley/Saves/<农夫名>_<数字>/`
> - **仅有 Steam 云存档（未安装游戏）**：直接登录 [Steam 星露谷云存档页](https://store.steampowered.com/account/remotestorageapp/?appid=413150) 下载体积最大的主存档文件即可！
> - Steam 截图：`Steam/userdata/<用户ID>/760/remote/413150/screenshots/`

### 方式二：命令行 CLI

也可执行 `python -m pip install .` 安装后直接运行 `savememoir`：

```powershell
$env:PYTHONPATH = "src"

# 查看已注册的游戏存档解析器
python -m savememoir parsers

# 生成 100% 离线的《青溪农场》三年样书存档、像素风景图与回忆录
python -m savememoir demo demo

# 终端速览存档摘要（农夫、农场、建筑、动物、村民与快照数）
python -m savememoir inspect demo/saves

# 编译回忆录（可选同时产出单文件 savememoir.html 与 GitHub Pages 静态包 savememoir.zip）
python -m savememoir build demo/saves -s demo/screenshots -o demo/out --style pastoral --lang zh --theme parchment --single-file --zip
```

---

## 可选 AI 史官润色 / Optional AI Chronicler

默认**完全离线、不发任何外网请求**。如需让大模型基于存档事实润色文笔，可在 Studio 展开「可选 AI 史官润色」填写单次请求密钥，或在 CLI 通过环境变量（`SAVEMEMOIR_API_KEY` / `OPENAI_API_KEY` / `GEMINI_API_KEY`）启用：

```powershell
python -m savememoir build demo/saves -o demo/ai --ai-provider openai --ai-model gpt-4o-mini
python -m savememoir build demo/saves -o demo/gemini --ai-provider gemini --ai-model gemini-2.5-flash
```

- 仅向指定服务发送结构化 `FactLedger` 与章节事件摘要，绝不上传原始 XML 存档与本地截图；
- 仅允许 HTTPS 或本机回环地址，API Key 仅用于单次请求头、绝不写入磁盘或产物；
- 每次生成均经过 `verify_grounded_prose` 事实锚定校验，出现幻觉或断网自动无缝回退至离线精排文稿。

---

## 安全边界与测试 / Security & Testing

- **存档解析安全**：拒绝 XML `<!DOCTYPE` / `<!ENTITY`（防 XXE），限制单 XML ≤ 80 MiB、ZIP 解包总量 ≤ 100 MiB，严防路径穿越与符号链接越界；
- **前端与 Studio 安全**：Book 与 Studio 全部采用 DOM / SVG 安全节点 API（零 `innerHTML` / `eval`）；Studio 仅监听 `127.0.0.1`，严格校验 `Host` 与 POST `Origin`/`Referer`；
- **运行全套自包含测试**（16 项单元测试，含 1.5/1.6 兼容、多快照、ZIP 安全、AI 事实校验护栏、Studio 安全与端到端构建）：

```powershell
$env:PYTHONPATH = "src"
python -m unittest discover -s tests -v
```

---

## 扩展更多游戏 / Adding More Games

SaveMemoir 的底层数据结构（`Memoir` IR）、叙事引擎、出版级电子书与 Studio 完全与具体游戏解耦。如果你想加入 **《环世界 (RimWorld)》**、**《泰拉瑞亚 (Terraria)》**、**《我的世界 (Minecraft)》** 或 **《十字军之王 3 (CK3)》** 解析器，只需实现一个 `BaseSaveParser` 子类——详见 [**解析器插件开发指南 `CONTRIBUTING_PARSERS.md`**](CONTRIBUTING_PARSERS.md)！

## License

MIT License — 见 [`LICENSE`](LICENSE)。本项目为独立开源工具，与游戏发行方无隶属关系。
