# Source Registry

The registry starts with a small verified set. Sources enter production only after the validation checklist in [[SOURCE_STRATEGY]] passes.

## Verified RSS sources — 2026-08-26

The local `feedparser` probe returned an HTTP response and at least one entry for every enabled URL below. This proves reachability and parseability at probe time, not editorial quality, permission to republish, or long-term uptime.

| Source | Tier | Language | Feed | Probe result |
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

The earlier FIA candidate `https://www.fia.com/news/feed` returned no entries and the earlier PlanetF1 candidate `/feed` returned HTTP 404; neither is enabled. The working FIA and PlanetF1 URLs above were separately verified. Failed candidates remain recorded here to prevent guessed URLs from entering the registry.

The adapter stores feed-provided headlines and short descriptions only. It preserves the original URL and sends readers to the publisher; licensing and commercial redistribution remain unverified and are not a product claim.

Final local run evidence: all 30 enabled sources were healthy after three passes; 941 feed items were fetched. This is a point-in-time reachability and parseability observation, not a guarantee of uptime or editorial quality.

## Status fields

`candidate → verified → enabled → degraded → disabled`.

No source is marked verified merely because a homepage exists.

## Related

[[SOURCE_STRATEGY]] · [[SOURCE_AUTHORING]] · [[INGESTION]] · [[DATA_MODEL]] · [[OPERATIONS]] · [[CODE_MAP]]
