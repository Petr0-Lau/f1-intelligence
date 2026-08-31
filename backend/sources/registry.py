from __future__ import annotations

import os
import re

from backend.sources.base import SourceConfig


RSS_SOURCES = (
    SourceConfig(
        id="bbc-f1",
        name="BBC Sport Formula 1",
        type="rss",
        homepage="https://www.bbc.com/sport/formula1",
        feed_url="https://feeds.bbci.co.uk/sport/formula1/rss.xml",
        language="en",
        country="GB",
        tier="TIER_1_MEDIA",
        fetch_interval_seconds=300,
    ),
    SourceConfig(
        id="racefans",
        name="RaceFans",
        type="rss",
        homepage="https://www.racefans.net/",
        feed_url="https://www.racefans.net/feed/",
        language="en",
        country="GB",
        tier="SPECIALIST_MEDIA",
        fetch_interval_seconds=600,
    ),
    SourceConfig(
        id="f1i",
        name="F1i.com",
        type="rss",
        homepage="https://f1i.com/",
        feed_url="https://f1i.com/feed",
        language="en",
        country="FR",
        tier="SPECIALIST_MEDIA",
        fetch_interval_seconds=600,
    ),
    SourceConfig(
        id="the-race",
        name="The Race",
        type="rss",
        homepage="https://www.the-race.com/",
        feed_url="https://www.the-race.com/category/f1/feed/",
        language="en",
        country="GB",
        tier="SPECIALIST_MEDIA",
        fetch_interval_seconds=600,
    ),
    SourceConfig(
        id="autosport-f1",
        name="Autosport Formula 1",
        type="rss",
        homepage="https://www.autosport.com/f1/",
        feed_url="https://www.autosport.com/rss/f1/news/",
        language="en",
        country="GB",
        tier="TIER_1_MEDIA",
        fetch_interval_seconds=600,
    ),
    SourceConfig(
        id="motorsport-f1",
        name="Motorsport.com Formula 1",
        type="rss",
        homepage="https://www.motorsport.com/f1/",
        feed_url="https://www.motorsport.com/rss/f1/news/",
        language="en",
        country="US",
        tier="TIER_1_MEDIA",
        fetch_interval_seconds=600,
    ),
    SourceConfig(
        id="formula1-official",
        name="Formula1.com Latest News",
        type="rss",
        homepage="https://www.formula1.com/",
        feed_url="https://www.formula1.com/en/latest/all.xml",
        language="en",
        country="GB",
        tier="OFFICIAL",
        fetch_interval_seconds=300,
    ),
    SourceConfig(
        id="fia-news",
        name="FIA News",
        type="rss",
        homepage="https://www.fia.com/",
        feed_url="https://www.fia.com/rss/news",
        language="en",
        country="FR",
        tier="OFFICIAL",
        fetch_interval_seconds=300,
    ),
    SourceConfig(
        id="fia-press",
        name="FIA Press Releases",
        type="rss",
        homepage="https://www.fia.com/",
        feed_url="https://www.fia.com/rss/press-release",
        language="en",
        country="FR",
        tier="OFFICIAL",
        fetch_interval_seconds=300,
    ),
    SourceConfig(
        id="espn-f1",
        name="ESPN F1",
        type="rss",
        homepage="https://www.espn.com/f1/",
        feed_url="https://www.espn.com/espn/rss/f1/news",
        language="en",
        country="US",
        tier="TIER_1_MEDIA",
        fetch_interval_seconds=3600,
        metadata={"json_feed_url": "https://site.api.espn.com/apis/site/v2/sports/racing/f1/news"},
    ),
    SourceConfig(
        id="formula-passion",
        name="FormulaPassion.it",
        type="rss",
        homepage="https://www.formulapassion.it/",
        feed_url="https://formulapassion.it/feed",
        language="it",
        country="IT",
        tier="SPECIALIST_MEDIA",
        fetch_interval_seconds=600,
    ),
    SourceConfig(
        id="f1-insider",
        name="F1-Insider.com",
        type="rss",
        homepage="https://f1-insider.com/",
        feed_url="https://f1-insider.com/feed/",
        language="de",
        country="DE",
        tier="SPECIALIST_MEDIA",
        fetch_interval_seconds=600,
    ),
    SourceConfig(
        id="f1mania",
        name="F1Mania.net",
        type="rss",
        homepage="https://f1mania.net/",
        feed_url="https://f1mania.net/feed/",
        language="pt",
        country="BR",
        tier="SPECIALIST_MEDIA",
        fetch_interval_seconds=900,
    ),
    SourceConfig(
        id="f1sport",
        name="F1Sport.it",
        type="rss",
        homepage="https://www.f1sport.it/",
        feed_url="https://www.f1sport.it/feed/",
        language="it",
        country="IT",
        tier="SPECIALIST_MEDIA",
        fetch_interval_seconds=900,
    ),
    SourceConfig(
        id="f1latam",
        name="F1LATAM",
        type="rss",
        homepage="https://www.f1latam.com/",
        feed_url="https://www.f1latam.com/rss/rss.php",
        language="es",
        country="CO",
        tier="SPECIALIST_MEDIA",
        fetch_interval_seconds=900,
    ),
    SourceConfig(
        id="gptoday",
        name="GPToday.com",
        type="rss",
        homepage="https://www.gptoday.com/",
        feed_url="https://feeds.feedburner.com/totalf1-recent",
        language="en",
        country="GB",
        tier="GENERAL_MEDIA",
        fetch_interval_seconds=900,
    ),
    SourceConfig(
        id="joe-blogs-f1",
        name="Joe Blogs F1",
        type="rss",
        homepage="https://joesaward.wordpress.com/",
        feed_url="https://joesaward.wordpress.com/feed/",
        language="en",
        country="GB",
        tier="JOURNALIST",
        fetch_interval_seconds=900,
    ),
    SourceConfig(
        id="adam-cooper-f1",
        name="Adam Cooper F1",
        type="rss",
        homepage="https://adamcooperf1.com/",
        feed_url="https://adamcooperf1.com/feed/",
        language="en",
        country="GB",
        tier="JOURNALIST",
        fetch_interval_seconds=900,
    ),
    SourceConfig(
        id="thejudge13",
        name="TheJudge13",
        type="rss",
        homepage="https://thejudge13.com/",
        feed_url="https://thejudge13.com/feed",
        language="en",
        country="GB",
        tier="SPECIALIST_MEDIA",
        fetch_interval_seconds=900,
    ),
    SourceConfig(
        id="grandprix-com",
        name="Grandprix.com",
        type="rss",
        homepage="https://www.grandprix.com/",
        feed_url="https://www.grandprix.com/rss.xml",
        language="en",
        country="GB",
        tier="SPECIALIST_MEDIA",
        fetch_interval_seconds=900,
    ),
    SourceConfig(
        id="f1-analysis",
        name="F1 Analysis",
        type="rss",
        homepage="https://f1-analysis.com/",
        feed_url="https://f1-analysis.com/feed",
        language="en",
        country="US",
        tier="SPECIALIST_MEDIA",
        fetch_interval_seconds=3600,
    ),
    SourceConfig(
        id="f1-stat-blog",
        name="The F1 Stat Blog",
        type="rss",
        homepage="https://f1statblog.co.uk/",
        feed_url="https://f1statblog.co.uk/feed",
        language="en",
        country="GB",
        tier="SPECIALIST_MEDIA",
        fetch_interval_seconds=1200,
    ),
    SourceConfig(
        id="newsonf1",
        name="NewsOnF1",
        type="rss",
        homepage="https://newsonf1.com/",
        feed_url="https://newsonf1.com/feed",
        language="en",
        country="US",
        tier="SPECIALIST_MEDIA",
        fetch_interval_seconds=3600,
    ),
    SourceConfig(
        id="motorsport-broadcasting",
        name="Motorsport Broadcasting",
        type="rss",
        homepage="https://motorsportbroadcasting.com/",
        feed_url="https://motorsportbroadcasting.com/feed",
        language="en",
        country="GB",
        tier="SPECIALIST_MEDIA",
        fetch_interval_seconds=1200,
    ),
    SourceConfig(
        id="the-checkered-flag-f1",
        name="The Checkered Flag F1",
        type="rss",
        homepage="https://www.thecheckeredflag.co.uk/open-wheel/formula-1/",
        feed_url="https://www.thecheckeredflag.co.uk/open-wheel/formula-1/feed/",
        language="en",
        country="GB",
        tier="GENERAL_MEDIA",
        fetch_interval_seconds=900,
    ),
    SourceConfig(
        id="speedcafe-f1",
        name="Speedcafe F1",
        type="rss",
        homepage="https://speedcafe.com/f1/",
        feed_url="https://speedcafe.com/f1/feed",
        language="en",
        country="AU",
        tier="GENERAL_MEDIA",
        fetch_interval_seconds=900,
    ),
    SourceConfig(
        id="racingnews365",
        name="RacingNews365",
        type="rss",
        homepage="https://racingnews365.com/",
        feed_url="https://racingnews365.com/feed/news.xml",
        language="en",
        country="NL",
        tier="SPECIALIST_MEDIA",
        fetch_interval_seconds=600,
    ),
    SourceConfig(
        id="planetf1",
        name="PlanetF1",
        type="rss",
        homepage="https://www.planetf1.com/",
        feed_url="https://planetf1.com/rss",
        language="en",
        country="GB",
        tier="SPECIALIST_MEDIA",
        fetch_interval_seconds=600,
    ),
    SourceConfig(
        id="the-f1-news",
        name="The F1 News",
        type="rss",
        homepage="https://thef1news.com/",
        feed_url="https://thef1news.com/feed",
        language="en",
        country="US",
        tier="SPECIALIST_MEDIA",
        fetch_interval_seconds=1200,
    ),
)


def _configured_x_sources() -> tuple[SourceConfig, ...]:
    """Build one X List source when configured, otherwise account sources."""
    configured = os.environ.get("F1_X_HANDLES", "")
    try:
        interval = max(30, min(int(os.environ.get("F1_X_FETCH_INTERVAL_SECONDS", "120")), 3600))
        max_results = max(1, min(int(os.environ.get("F1_X_MAX_RESULTS", "20")), 50))
    except ValueError:
        interval, max_results = 120, 20

    handles: list[tuple[str, str]] = []
    for item in configured.split(","):
        parts = [part.strip() for part in item.split("|", 1)]
        handle = parts[0].lstrip("@").strip()
        if not re.fullmatch(r"[A-Za-z0-9_]{1,50}", handle):
            continue
        tier = parts[1] if len(parts) == 2 and parts[1] else "SPECIALIST_MEDIA"
        handles.append((handle, tier))

    list_id = os.environ.get("X_LIST_ID", "").strip()
    if list_id and re.fullmatch(r"[0-9]{1,30}", list_id):
        return (
            SourceConfig(
                id="x-f1-list",
                name="X F1 Intelligence List",
                type="twitter",
                homepage=f"https://x.com/i/lists/{list_id}",
                feed_url=f"https://x.com/i/lists/{list_id}",
                language="en",
                country="GLOBAL",
                tier="SPECIALIST_MEDIA",
                fetch_interval_seconds=interval,
                requires_auth=True,
                metadata={
                    "list_id": list_id,
                    "max_results": max_results,
                    "fallback_handles": [handle for handle, _ in handles],
                },
            ),
        )

    if not configured.strip():
        return ()

    sources: list[SourceConfig] = []
    for handle, tier in handles:
        account_url = f"https://x.com/{handle}"
        sources.append(
            SourceConfig(
                id=f"x-{handle.casefold()}",
                name=f"X @{handle}",
                type="twitter",
                homepage=account_url,
                feed_url=account_url,
                language="en",
                country="GLOBAL",
                tier=tier,
                fetch_interval_seconds=interval,
                requires_auth=True,
                metadata={"handle": handle, "max_results": max_results},
            )
        )
    return tuple(sources)


SOURCES = RSS_SOURCES + _configured_x_sources()
