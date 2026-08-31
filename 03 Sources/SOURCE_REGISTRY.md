# 来源注册表（Source Registry）

注册表从一组规模较小、已经验证的来源开始。只有通过 [[SOURCE_STRATEGY]] 中的验证清单，来源才可进入生产。

## 已验证 RSS 来源——2026-08-26

本地 `feedparser` 探测对下面每个启用 URL 都收到了 HTTP 响应，并解析出至少一条条目。这只证明探测时的可达性和可解析性，不证明编辑质量、转载许可或长期在线能力。

| 来源 | Tier | 语言 | Feed | 探测结果 |
| --- | --- | --- | --- | --- |
| BBC Sport Formula 1 | TIER_1_MEDIA | en | https://feeds.bbci.co.uk/sport/formula1/rss.xml | 200 / 67 |
| RaceFans | SPECIALIST_MEDIA | en | https://www.racefans.net/feed/ | 200 / 20 |
| F1i.com | SPECIALIST_MEDIA | en | https://f1i.com/feed | 200 / 30 |
| The Race | SPECIALIST_MEDIA | en | https://www.the-race.com/feed/ | 301 / 15 |
| Autosport Formula 1 | TIER_1_MEDIA | en | https://www.autosport.com/rss/f1/news/ | 200 / 50 |
| Motorsport.com Formula 1 | TIER_1_MEDIA | en | https://www.motorsport.com/rss/f1/news/ | 200 / 50 |
| Formula1.com Latest News | OFFICIAL | en | https://www.formula1.com/en/latest/all.xml | 200 / 10 |
| FIA News | OFFICIAL | en | https://www.fia.com/rss/news | 200 / 10 |
| FIA Press Releases | OFFICIAL | en | https://www.fia.com/rss/press-release | 200 / 10 |
| Sky Sports F1 | TIER_1_MEDIA | en | https://www.skysports.com/rss/12040 | 200 / 20 |
| ESPN F1 | TIER_1_MEDIA | en | https://www.espn.com/espn/rss/f1/news | 200 / 30 |
| FormulaPassion.it | SPECIALIST_MEDIA | it | https://formulapassion.it/feed | 200 / 20 |
| F1-Insider.com | SPECIALIST_MEDIA | de | https://f1-insider.com/feed/ | 200 / 12 |
| F1Mania.net | SPECIALIST_MEDIA | pt | https://f1mania.net/feed/ | 200 / 20 |
| F1Sport.it | SPECIALIST_MEDIA | it | https://www.f1sport.it/feed/ | 200 / 6 |
| F1LATAM | SPECIALIST_MEDIA | es | https://www.f1latam.com/rss/rss.php | 200 / 30 |
| GPToday.com | GENERAL_MEDIA | en | https://feeds.feedburner.com/totalf1-recent | 200 / 50 |
| Joe Blogs F1 | JOURNALIST | en | https://joesaward.wordpress.com/feed/ | 200 / 10 |
| Adam Cooper F1 | JOURNALIST | en | https://adamcooperf1.com/feed/ | 200 / 10 |
| TheJudge13 | SPECIALIST_MEDIA | en | https://thejudge13.com/feed | 200 / 10 |
| Grandprix.com | SPECIALIST_MEDIA | en | https://www.grandprix.com/rss.xml | 200 / 150 |
| F1 Analysis | SPECIALIST_MEDIA | en | https://f1-analysis.com/feed | 200 / 5 |
| The F1 Stat Blog | SPECIALIST_MEDIA | en | https://f1statblog.co.uk/feed | 200 / 10 |
| NewsOnF1 | SPECIALIST_MEDIA | en | https://newsonf1.com/feed | 200 / 5 |
| Motorsport Broadcasting | SPECIALIST_MEDIA | en | https://motorsportbroadcasting.com/feed | 200 / 10 |
| The Checkered Flag F1 | GENERAL_MEDIA | en | https://www.thecheckeredflag.co.uk/open-wheel/formula-1/feed/ | 200 / 16 |
| Speedcafe F1 | GENERAL_MEDIA | en | https://speedcafe.com/f1/feed | 200 / 10 |
| RacingNews365 | SPECIALIST_MEDIA | en | https://racingnews365.com/feed/news.xml | 200 / 257 |
| PlanetF1 | SPECIALIST_MEDIA | en | https://planetf1.com/rss | 200 / 11 |
| The F1 News | SPECIALIST_MEDIA | en | https://thef1news.com/feed | 200 / 8 |

早期候选 FIA `https://www.fia.com/news/feed` 没有返回条目，早期候选 PlanetF1 `/feed` 返回 HTTP 404，因此两者均未启用。上表中可用的 FIA 和 PlanetF1 URL 已另行验证。失败候选继续记录在此，避免猜测出的 URL 进入注册表。

适配器只保存 Feed 提供的标题和简短描述。它保留原始 URL 并将读者引导到发布者页面；许可和商业再分发仍未验证，也不是产品声明。

最终本地运行证据：三轮运行后，30 个启用来源全部健康，共抓取 941 条 Feed 条目。这是特定时间点的可达性和可解析性观察，不保证长期在线能力或编辑质量。

## 状态字段

`candidate → verified → enabled → degraded → disabled`。

来源仅有主页存在这一事实，不能据此标记为 verified。

## 相关文档

[[SOURCE_STRATEGY]] · [[SOURCE_AUTHORING]] · [[INGESTION]] · [[DATA_MODEL]] · [[OPERATIONS]] · [[CODE_MAP]]
