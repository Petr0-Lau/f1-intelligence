# Agent-Reach F1 新闻来源与渠道实测报告

> 核验日期：2026-08-29（Asia/Shanghai）  
> 核验服务器：`47.116.60.76`  
> Agent-Reach：`v1.5.0`（当前已是最新版本）  
> 测试原则：只记录状态、数量、耗时和错误类型，不写入 Cookie、API key、代理订阅链接或第三方文章完整正文。

## 结论摘要

| 项目 | 结果 |
|---|---:|
| README 覆盖渠道 | 15 个 |
| F1 RSS 实测 | 30 个中 29 个可解析 |
| F1 RSS 正文实测 | 8 个样本中 5 个可读取，2 个 HTTP 403，1 个 RSS 解析失败 |
| Jina 网页阅读 | 可读取 Formula 1 最新新闻页，约 19,950 字符 |
| B 站搜索 API | 可用，F1 搜索返回 12 组结果 |
| V2EX 公开 API | 可用，成功读取 1 条热门主题 |
| X 监控账号 | 47 个已配置；内容接口全部受到 X `429` 限流，不能判定账号失效 |
| Agent-Reach doctor | 原始结果为 3/15 可用；其中 Twitter 的绝对路径未被 doctor 的 PATH 探测识别，V2EX 在 doctor 中未继承代理，已做人工实测复核 |

本次测试证明：服务器代理可以访问多个海外站点，F1 新闻的 RSS + Jina 正文路线目前最可靠。X 的登录身份有效，但通过同一代理批量访问 GraphQL 内容接口触发限流；Reddit、Facebook、Instagram、小红书等登录态渠道没有在服务器上自动登录。

依据：[Agent-Reach README](https://github.com/Panniantong/Agent-Reach)、[Formula 1 最新新闻](https://www.formula1.com/en/latest)、[FIA](https://www.fia.com/)、[The Race](https://www.the-race.com/)、[RacingNews365](https://racingnews365.com/)。

## 一、F1 新闻来源评估

当前项目服务器上已经登记的 F1 RSS 来源共 30 个。它们适合做“发现入口”；RSS 条目不等于完整正文，正文仍需单独读取并记录覆盖状态。

### RSS 实测结果

`PASS` 表示 RSS 请求成功且解析到至少一条条目；测试采用 5 个并发 worker，仅记录条目数量和耗时。

| 来源 | RSS 地址 | 状态 | 条目数 | 耗时（秒） |
|---|---|---:|---:|---:|
| Adam Cooper F1 | [feed](https://adamcooperf1.com/feed/) | PASS | 10 | 0.95 |
| Autosport Formula 1 | [feed](https://www.autosport.com/rss/f1/news/) | PASS | 50 | 0.43 |
| BBC Sport Formula 1 | [feed](https://feeds.bbci.co.uk/sport/formula1/rss.xml) | PASS | 68 | 0.50 |
| ESPN F1 | [feed](https://www.espn.com/espn/rss/f1/news) | FAIL | — | 0.11 |
| F1 Analysis | [feed](https://f1-analysis.com/feed) | PASS | 5 | 0.86 |
| F1-Insider.com | [feed](https://f1-insider.com/feed/) | PASS | 12 | 0.92 |
| The F1 Stat Blog | [feed](https://f1statblog.co.uk/feed) | PASS | 10 | 2.47 |
| F1i.com | [feed](https://f1i.com/feed) | PASS | 30 | 3.84 |
| F1LATAM | [feed](https://www.f1latam.com/rss/rss.php) | PASS | 30 | 1.05 |
| F1Mania.net | [feed](https://f1mania.net/feed/) | PASS | 20 | 2.60 |
| F1Sport.it | [feed](https://www.f1sport.it/feed/) | PASS | 6 | 3.97 |
| FIA News | [feed](https://www.fia.com/rss/news) | PASS | 10 | 1.14 |
| FIA Press Releases | [feed](https://www.fia.com/rss/press-release) | PASS | 10 | 1.29 |
| FormulaPassion.it | [feed](https://formulapassion.it/feed) | PASS | 20 | 4.37 |
| Formula1.com Latest News | [feed](https://www.formula1.com/en/latest/all.xml) | PASS | 10 | 0.15 |
| GPToday.com | [feed](https://feeds.feedburner.com/totalf1-recent) | PASS | 50 | 0.50 |
| Grandprix.com | [feed](https://www.grandprix.com/rss.xml) | PASS | 150 | 3.39 |
| Joe Blogs F1 | [feed](https://joesaward.wordpress.com/feed/) | PASS | 10 | 0.39 |
| Motorsport Broadcasting | [feed](https://motorsportbroadcasting.com/feed) | PASS | 10 | 0.78 |
| Motorsport.com Formula 1 | [feed](https://www.motorsport.com/rss/f1/news/) | PASS | 50 | 0.19 |
| NewsOnF1 | [feed](https://newsonf1.com/feed) | PASS | 5 | 9.23 |
| PlanetF1 | [feed](https://planetf1.com/rss) | PASS | 10 | 1.44 |
| RaceFans | [feed](https://www.racefans.net/feed/) | PASS | 20 | 1.44 |
| RacingNews365 | [feed](https://racingnews365.com/feed/news.xml) | PASS | 254 | 2.38 |
| Sky Sports F1 | [feed](https://www.skysports.com/rss/12040) | PASS | 20 | 0.20 |
| Speedcafe F1 | [feed](https://speedcafe.com/f1/feed) | PASS | 10 | 1.63 |
| The Checkered Flag F1 | [feed](https://www.thecheckeredflag.co.uk/open-wheel/formula-1/feed/) | PASS | 16 | 1.78 |
| The F1 News | [feed](https://thef1news.com/feed) | PASS | 8 | 1.99 |
| The Race | [feed](https://www.the-race.com/feed/) | PASS | 15 | 0.90 |
| TheJudge13 | [feed](https://thejudge13.com/feed) | PASS | 10 | 0.77 |

ESPN 的地址返回 `HTTP 202`、`text/html` 且下载大小为 0，当前不能当作有效 RSS 使用；不是网络完全不可达，而是当前响应不符合 RSS 解析契约。

### 正文读取样本

正文测试从对应 RSS 的第一条链接读取，不保存正文内容，只记录正文状态和字符数。

| 来源 | 正文状态 | 字符数 | 耗时（秒） | 说明 |
|---|---|---:|---:|---|
| F1i.com | `AVAILABLE` | 2,478 | 5.57 | 可读取 |
| Formula1.com | `AVAILABLE` | 4,686 | 0.77 | 可读取 |
| RaceFans | `AVAILABLE` | 1,161 | 3.66 | 可读取 |
| Sky Sports F1 | `AVAILABLE` | 4,273 | 1.03 | 可读取 |
| The Race | `AVAILABLE` | 3,366 | 0.90 | 可读取 |
| Autosport Formula 1 | `BLOCKED` | 0 | 0.33 | 文章页 HTTP 403；RSS 仍可作为发现入口 |
| Motorsport.com Formula 1 | `BLOCKED` | 0 | 0.29 | 文章页 HTTP 403；RSS 仍可作为发现入口 |
| ESPN F1 | `FAILED` | 0 | 0.11 | RSS 响应不是可解析 feed |

建议的 F1 新闻分层：

- 事实源：Formula1.com、FIA、车队官方 RSS/X。
- 专业媒体：Autosport、Motorsport.com、The Race、Sky Sports F1、ESPN F1、RaceFans、RacingNews365、PlanetF1。
- 围场与独立记者：Joe Saward、Adam Cooper，以及已经配置的 X 围场记者账号。
- 技术与数据：F1 Analysis、F1 Stat Blog、技术记者/分析账号；这类内容应标记为解释或派生分析，不单独作为事件事实的唯一证据。
- 区域补充：FormulaPassion.it、F1Sport.it、F1Mania.net、F1LATAM、AUTOSPORT web、Motorsport Japan/Latam 等。

## 二、Agent-Reach README 渠道实测

状态含义：

- `PASS`：实际读取到内容或返回了有效结构。
- `REACHABLE_ONLY`：代理能访问站点，但该渠道的 Agent-Reach 后端、登录态或依赖尚未就绪。
- `SKIPPED_LOGIN`：按要求跳过账号登录，只做代理可用性测试。
- `MISSING_DEP`：README 指定的后端命令未安装。
- `BLOCKED/RATE_LIMITED`：站点明确拒绝或限流。

| README 渠道 / 首选后端 | 实测结果 | 证据与限制 |
|---|---|---|
| 网页 / Jina Reader | PASS | 读取 Formula1.com 最新新闻页约 19,950 字符；读取公开 GitHub 页面约 15,825 字符 |
| RSS / feedparser | PASS | 30 个 F1 feed 中 29 个成功解析 |
| YouTube / yt-dlp | MISSING_DEP + REACHABLE_ONLY | `yt-dlp` 未安装；YouTube 首页经代理 HTTP 200，未执行字幕提取 |
| GitHub / gh CLI | MISSING_DEP + REACHABLE_ONLY | `gh` 未安装；GitHub 公共 API HTTP 200，Jina 读取公开仓库成功，但这不是 `gh` CLI 路由 |
| 全网语义搜索 / Exa via mcporter | MISSING_DEP + REACHABLE_ONLY | Node/npm、mcporter 未安装；Exa MCP endpoint GET 返回 405，表示端点可达但未执行 MCP 搜索 |
| Twitter/X / twitter-cli | BLOCKED/RATE_LIMITED | Cookie 身份 `whoami` 成功；47 个监控账号的内容请求均返回 HTTP 429；X 首页经代理 HTTP 200 |
| Reddit / OpenCLI、rdt-cli | SKIPPED_LOGIN + BLOCKED | 两个后端均未安装；匿名 `r/formula1.json` 返回 HTTP 403；Reddit 登录态按要求跳过 |
| Facebook / OpenCLI | SKIPPED_LOGIN | OpenCLI 未安装；Facebook 首页经代理 HTTP 200；未登录读取 |
| Instagram / OpenCLI | SKIPPED_LOGIN | OpenCLI 未安装；Instagram 首页经代理 HTTP 200；未登录读取 |
| B 站 / B站搜索 API | PASS | 搜索 `F1 Formula 1` 返回 API code 0、12 组结果；`bili-cli` 未安装 |
| 小红书 / OpenCLI、xiaohongshu-mcp、xhs-cli | SKIPPED_LOGIN | 后端均未安装；小红书首页经代理 HTTP 200；未执行账号登录 |
| LinkedIn / mcp-server-linkedin、Jina fallback | BLOCKED/MISSING_DEP | LinkedIn MCP 未安装；公开公司页直连返回 HTTP 999；Jina 读取该页失败；未登录读取 |
| 小宇宙 / Groq Whisper + ffmpeg | MISSING_DEP | ffmpeg、ffprobe 未安装，也未配置 Groq key；小宇宙首页经代理 HTTP 200，未执行音频转写 |
| V2EX / public API | PASS | 实际读取热门主题 1 条；doctor 未继承代理时曾失败，手动代理测试成功 |
| 雪球 / Xueqiu API | WARN | API 检查返回 HTTP 400；雪球首页经代理 HTTP 200；登录 Cookie 按要求未配置 |

### 依赖状态

服务器检查结果：


| 命令/运行时 | 状态 |
|---|---|
| `gh` | 未安装 |
| `yt-dlp` | 未安装 |
| `bili` | 未安装；搜索 API 可用 |
| `mcporter` | 未安装 |
| `rdt` | 未安装 |
| `opencli` | 未安装 |
| `ffmpeg` | 未安装 |
| `curl` | `/usr/bin/curl`，可用 |
| Node/npm | 未安装 |
| Python | 3.12.3 |

项目后端实际使用的 Twitter CLI 位于服务器虚拟环境的绝对路径；`agent-reach doctor` 只按 PATH 检查，因此将它显示为“未安装”。后端 systemd 服务已配置绝对路径，不依赖 PATH。

## 三、代理可达性探测

以下只证明服务器代理能拿到站点响应，不证明已经登录或能够读取业务内容。

| 目标 | HTTP | 解释 |
|---|---:|---|
| GitHub 公共 API | 200 | 代理可达 |
| YouTube 首页 | 200 | 代理可达 |
| Reddit 公共 JSON | 403 | 匿名接口被拒绝，符合 README 对 Reddit 的说明 |
| Facebook 首页 | 200 | 代理可达，未验证登录态 |
| Instagram 首页 | 200 | 代理可达，未验证登录态 |
| 小红书首页 | 200 | 代理可达，未验证登录态 |
| LinkedIn 公开页 | 999 | LinkedIn 站点拒绝当前请求 |
| X 首页 | 200 | 代理可达；内容 GraphQL 另受 429 限流 |
| 小宇宙首页 | 200 | 代理可达 |
| 雪球首页 | 200 | 代理可达；业务 API 另返回 400 |
| Exa MCP endpoint（GET） | 405 | endpoint 可达，但 GET 不是 MCP 调用方式 |

## 四、X 监控名单实测明细

名单共 47 个账号：34 个核心账号和 13 个扩展账号。测试使用 3 个并发 worker，每个账号最多取 1 条帖子；结果仅记录错误类别，不保存帖子正文。

本轮 47 个账号全部返回 `RATE_LIMITED / HTTP 429`，所以以下列表表示“本轮未能完成内容验证”，不是“账号不存在”：

```text
F1, fia, F1Media,
McLarenF1, ScuderiaFerrari, MercedesAMGF1, redbullracing,
AstonMartinF1, AlpineF1Team, WilliamsF1, HaasF1Team, visacashapprb,
audif1_, Cadillac_F1,
autosport, Motorsport, wearetherace, SkySportsF1, ESPNF1,
racefansdotnet, Racingnews365c,
ChrisMedlandF1, tgruener, ErikvHaren, lawrobarretto, LukeSmithF1,
AlbertFabrega, ScarbsTech, FDataAnalysis, F1GuyDan,
fiadocsbot, pirellisport,
Max33Verstappen, OscarPiastri,
Planet_F1, Motor_Sport, SoyMotor, AUTOSPORT_web, MotorsportJP,
Motorsport_LAT, mesandor, natesaundersF1, eddstrawF1, f1_tempo_,
bernie_collins1, JV_F1, HondaRacingF1
```

已确认的更低层级事实是：Cookie 能被后端读取，`twitter whoami` 返回当前账号身份；X 首页可以通过代理访问。真正的 GraphQL 时间线请求在批量探测时被限流，因此不应把这些账号直接标为可用或不可用。

## 五、测试边界与后续建议

- 本次公开渠道测试没有写入 F1 Intelligence SQLite，也没有进入 Story 发布流程；没有保存第三方文章完整正文。
- 登录态渠道只做了代理或匿名接口检查，没有自动登录 Reddit、Facebook、Instagram、小红书或 LinkedIn。
- X 当前应先停止高频批量探测，等待限流恢复后用低并发、小批次验证；如果仍返回 429，再更换香港代理出口或设计分层、错峰的 X 抓取计划。
- 当前生产候选路线是：F1/FIA/车队 RSS 做事实发现，Jina 或站点正文做可读正文，X/Reddit 作为补充线索而不是唯一事实源。
- Autosport、Motorsport.com 的 RSS 可用但文章页被 403；系统应保留 RSS 证据和来源链接，不应假装已经获得完整正文。
- ESPN RSS 应暂时标记为不可用，等待其返回真正 XML/RSS 后再恢复。
- Agent-Reach 尚未发现新版本：服务器当前为 v1.5.0。
