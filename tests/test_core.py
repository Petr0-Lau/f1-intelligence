from __future__ import annotations

from datetime import datetime, timezone

from fastapi.testclient import TestClient

from backend.ai.heuristic import enrich, is_explicit_non_f1_only, title_for_display
from backend.ranking import story_score
from backend.sources.base import RawContent
from backend.ingestion import _content_id
from backend.main import app
from backend.sources.normalize import canonicalize_url, content_hash
from backend.stories.engine import classify


def test_local_expo_web_origins_can_read_the_api():
    response = TestClient(app).options(
        "/api/health",
        headers={
            "Origin": "http://localhost:18081",
            "Access-Control-Request-Method": "GET",
        },
    )
    assert response.status_code == 200
    assert response.headers["access-control-allow-origin"] == "http://localhost:18081"


def test_non_local_browser_origins_remain_blocked():
    response = TestClient(app).options(
        "/api/health",
        headers={
            "Origin": "https://untrusted.example",
            "Access-Control-Request-Method": "GET",
        },
    )
    assert response.status_code == 400
    assert "access-control-allow-origin" not in response.headers


def test_canonicalize_removes_tracking_and_fragment():
    assert canonicalize_url(
        "HTTPS://Example.com:443/news/?utm_source=x&b=2&a=1#comments"
    ) == "https://example.com/news?a=1&b=2"


def test_heuristic_enrichment_is_structured_and_conservative():
    raw = RawContent(
        source_id="test", source_name="Test", source_type="rss", external_id="1",
        url="https://example.com/f1", canonical_url="https://example.com/f1",
        title="Ferrari reportedly prepares a new front wing for Monza",
        content="The team may test the upgrade during the Italian Grand Prix.",
        author=None, language="en", published_at="2026-08-26T00:00:00+00:00",
        discovered_at="2026-08-26T00:00:00+00:00", fetched_at="2026-08-26T00:00:00+00:00",
    )
    result = enrich(raw, "SPECIALIST_MEDIA")
    assert result.is_f1_relevant
    assert result.category == "TECHNICAL"
    assert result.claim.certainty == "POSSIBLE"
    assert any(entity.normalized_name == "ferrari" for entity in result.entities)
    assert result.provider_status == "heuristic"
    assert "claims" not in result.title_zh


def test_observed_headline_verbs_produce_specific_driver_titles():
    common = dict(
        source_id="test", source_name="Test", source_type="rss", external_id="title",
        url="https://example.com/title", canonical_url="https://example.com/title",
        content="F1 report.", author=None, language="en", published_at="2026-08-31T00:00:00+00:00",
        discovered_at="2026-08-31T00:00:00+00:00", fetched_at="2026-08-31T00:00:00+00:00",
    )
    accident = enrich(RawContent(**common, title="F1 star Ralf Schumacher injured in jet ski accident"), "SPECIALIST_MEDIA")
    assert accident.title_zh == "拉尔夫·舒马赫遭遇喷气式摩托艇事故"
    ambiguous_accident = enrich(
        RawContent(
            **common,
            title="Schumacher injured in bizarre jet ski crash with Italian GP return now in doubt",
        ),
        "SPECIALIST_MEDIA",
    )
    assert ambiguous_accident.title_zh == "F1发生事故"
    injured_adjective = enrich(
        RawContent(**common, title="Marquez explains why he told injured Isack Hadjar to miss Dutch GP"),
        "SPECIALIST_MEDIA",
    )
    assert injured_adjective.title_zh == "伊萨克·哈贾尔就荷兰大奖赛作出回应"
    assert "发生事故" not in injured_adjective.title_zh
    spanish_accident = enrich(
        RawContent(
            **common,
            title="Así fue el violento accidente de Katsuta. Los pilotos fueron llevados al hospital fuera de peligro",
        ),
        "SPECIALIST_MEDIA",
    )
    assert spanish_accident.title_zh == "F1发生事故"
    idiomatic_accident = enrich(
        RawContent(**common, title="Records like this don't happen by accident"),
        "SPECIALIST_MEDIA",
    )
    assert "发生事故" not in idiomatic_accident.title_zh
    race_accident = enrich(
        RawContent(**common, title="Max Verstappen triggers red flag with huge Dutch GP accident"),
        "SPECIALIST_MEDIA",
    )
    assert race_accident.title_zh == "马克斯·维斯塔潘在荷兰大奖赛发生事故"
    interview = enrich(RawContent(**common, title="Why Jack Doohan values his F1 neighbour"), "SPECIALIST_MEDIA")
    assert interview.title_zh == "杰克·杜汉就F1相关议题作出回应"
    commentary = enrich(RawContent(**common, title="Liam Lawson names the most challenging aspect of his F1 return"), "SPECIALIST_MEDIA")
    assert commentary.title_zh == "利亚姆·劳森就F1相关议题作出回应"


def test_observed_english_headline_phrases_produce_specific_titles():
    common = dict(
        source_id="test", source_name="Test", source_type="rss", external_id="phrase-title",
        url="https://example.com/phrase-title", canonical_url="https://example.com/phrase-title",
        content="F1 report.", author=None, language="en", published_at="2026-08-31T00:00:00+00:00",
        discovered_at="2026-08-31T00:00:00+00:00", fetched_at="2026-08-31T00:00:00+00:00",
    )
    pressure = enrich(RawContent(**common, title="Lewis Hamilton is hoping Ferrari 'turn up the heat' in Mercedes title pursuit"), "SPECIALIST_MEDIA")
    assert pressure.title_zh == "刘易斯·汉密尔顿希望法拉利在争冠中向梅赛德斯施压"
    influence = enrich(RawContent(**common, title="Lando Norris wielding new 'power and influence' at McLaren"), "SPECIALIST_MEDIA")
    assert influence.title_zh == "兰多·诺里斯在迈凯伦获得更大话语权"
    tribute = enrich(RawContent(**common, title="Ferrari set to honour Michael Schumacher with special Monza livery"), "SPECIALIST_MEDIA")
    assert tribute.title_zh == "法拉利将在蒙扎以特别涂装致敬迈克尔·舒马赫"
    charge = enrich(RawContent(**common, title="Kimi Antonelli is using 'bad moments' to inspire historic F1 title charge"), "SPECIALIST_MEDIA")
    assert charge.title_zh == "基米·安东内利借低谷冲击F1冠军"
    silly = enrich(
        RawContent(**common, title="Featured Comment: Expect a quiet 'silly season' after Verstappen deal"),
        "SPECIALIST_MEDIA",
    )
    assert silly.title_zh == "马克斯·维斯塔潘新合同或令车手市场趋于平静"
    market = enrich(
        RawContent(**common, title="Lando Norris new contract a sign of increasingly 'dead' F1 driver market"),
        "SPECIALIST_MEDIA",
    )
    assert market.title_zh == "兰多·诺里斯新合同折射F1车手市场趋于沉寂"
    interest = enrich(
        RawContent(**common, title="Lando confirms there was 'interest from elsewhere' before signing that new McLaren contract"),
        "SPECIALIST_MEDIA",
    )
    assert interest.title_zh == "兰多·诺里斯确认签署迈凯伦新合同前曾获其他车队兴趣"
    for title in (
        "Kimi Antonelli credits 2025 struggles for stronger 2026 F1 campaign",
        "F1: Antonelli usa dificuldades de 2025 como impulso para buscar título em 2026",
        "Antonelli, due anni fa l’esordio a Monza con il botto: tutti i momenti difficili mi sono serviti nel 2026",
    ):
        assert enrich(RawContent(**common, title=title), "SPECIALIST_MEDIA").title_zh == "基米·安东内利将2025赛季困难转化为2026年争冠动力"
    safety = "Pirelli open to resuming key F1 safety talks after unusual Fernando Alonso failure"
    assert enrich(RawContent(**common, title=safety), "SPECIALIST_MEDIA").title_zh == "费尔南多·阿隆索异常故障后倍耐力准备重启F1安全讨论"
    audi = "Audi issue dampener following bright F1 run"
    assert enrich(RawContent(**common, title=audi), "SPECIALIST_MEDIA").title_zh == "奥迪连续四场得分后为近期F1势头降温"
    chemistry = "Red Bull has 'good chemistry' as Laurent Mekies and Max Verstappen continue rebuild"
    assert enrich(RawContent(**common, title=chemistry), "SPECIALIST_MEDIA").title_zh == "梅基斯与维斯塔潘默契良好，红牛持续重建"
    ralf = "F1 star Ralf Schumacher injured in jet ski accident after boat capsizes"
    assert enrich(RawContent(**common, title=ralf), "SPECIALIST_MEDIA").title_zh == "拉尔夫·舒马赫遭遇喷气式摩托艇事故"
    schedule = "2026 F1 Italian Grand Prix - Monza Time Schedule"
    assert enrich(RawContent(**common, title=schedule), "SPECIALIST_MEDIA").title_zh == "2026年F1意大利大奖赛蒙扎赛程一览"


def test_display_title_repairs_historic_generic_fallback_without_mutation():
    story = {
        "title_zh": "刘易斯·汉密尔顿相关报道出现新进展",
        "title_en": "Lewis Hamilton is hoping Ferrari 'turn up the heat' in Mercedes title pursuit",
    }
    assert title_for_display(story) == "刘易斯·汉密尔顿希望法拉利在争冠中向梅赛德斯施压"
    assert story["title_zh"] == "刘易斯·汉密尔顿相关报道出现新进展"
    assert title_for_display({"title_zh": "法拉利确认蒙扎前翼升级", "title_en": "Ferrari front wing upgrade confirmed"}) == "法拉利确认蒙扎前翼升级"
    silly = {
        "title_zh": "马克斯·维斯塔潘相关报道出现新进展",
        "title_en": "Featured Comment: Expect a quiet 'silly season' after Verstappen deal",
    }
    assert title_for_display(silly) == "马克斯·维斯塔潘新合同或令车手市场趋于平静"
    assert silly["title_zh"] == "马克斯·维斯塔潘相关报道出现新进展"
    assert title_for_display({
        "title_zh": "兰多·诺里斯合同谈判出现新进展",
        "title_en": "Lando Norris new contract a sign of increasingly 'dead' F1 driver market",
    }) == "兰多·诺里斯新合同折射F1车手市场趋于沉寂"
    assert title_for_display({
        "title_zh": "兰多·诺里斯合同谈判出现新进展",
        "title_en": "Lando confirms there was 'interest from elsewhere' before signing that new McLaren contract",
    }) == "兰多·诺里斯确认签署迈凯伦新合同前曾获其他车队兴趣"
    for title in (
        "Kimi Antonelli credits 2025 struggles for stronger 2026 F1 campaign",
        "F1: Antonelli usa dificuldades de 2025 como impulso para buscar título em 2026",
        "Antonelli, due anni fa l’esordio a Monza con il botto: tutti i momenti difficili mi sono serviti nel 2026",
    ):
        assert title_for_display({
            "title_zh": "基米·安东内利相关报道出现新进展",
            "title_en": title,
        }) == "基米·安东内利将2025赛季困难转化为2026年争冠动力"

    safety = "Pirelli open to resuming key F1 safety talks after unusual Fernando Alonso failure"
    assert title_for_display({
        "title_zh": "费尔南多·阿隆索相关报道出现新进展",
        "title_en": safety,
    }) == "费尔南多·阿隆索异常故障后倍耐力准备重启F1安全讨论"
    assert title_for_display({
        "title_zh": "奥迪相关报道出现新进展",
        "title_en": "Audi issue dampener following bright F1 run",
    }) == "奥迪连续四场得分后为近期F1势头降温"
    assert title_for_display({
        "title_zh": "马克斯·维斯塔潘相关报道出现新进展",
        "title_en": "Red Bull has 'good chemistry' as Laurent Mekies and Max Verstappen continue rebuild",
    }) == "梅基斯与维斯塔潘默契良好，红牛持续重建"
    assert title_for_display({
        "title_zh": "F1相关报道出现新进展",
        "title_en": "F1 star Ralf Schumacher injured in jet ski accident after boat capsizes",
    }) == "拉尔夫·舒马赫遭遇喷气式摩托艇事故"
    assert title_for_display({
        "title_zh": "意大利大奖赛相关报道出现新进展",
        "title_en": "2026 F1 Italian Grand Prix - Monza Time Schedule",
    }) == "2026年F1意大利大奖赛蒙扎赛程一览"


def test_observed_japanese_headlines_keep_entities_and_specific_signals():
    common = dict(
        source_id="test", source_name="Test", source_type="rss", external_id="jp-title",
        url="https://example.com/jp-title", canonical_url="https://example.com/jp-title",
        content="F1 report.", author=None, language="ja", published_at="2026-08-31T00:00:00+00:00",
        discovered_at="2026-08-31T00:00:00+00:00", fetched_at="2026-08-31T00:00:00+00:00",
    )
    title = enrich(RawContent(**common, title="ノリス、今季タイトル争いに自信"), "SPECIALIST_MEDIA")
    assert title.title_zh == "兰多·诺里斯回应冠军争夺"
    assert any(entity.normalized_name == "lando norris" for entity in title.entities)
    technical = enrich(RawContent(**common, title="フェラーリがF1イタリアGPで改良版エンジン投入を計画"), "SPECIALIST_MEDIA")
    assert technical.title_zh == "法拉利计划在意大利大奖赛投入技术升级"


def test_circuit_alias_does_not_match_inside_spanish():
    raw = RawContent(
        source_id="test", source_name="Test", source_type="rss", external_id="spanish-gp",
        url="https://example.com/spanish-gp", canonical_url="https://example.com/spanish-gp",
        title="La F1 llega al Gran Premio de España en el circuito de Madring",
        content="F1 report.", author=None, language="es", published_at="2026-08-31T00:00:00+00:00",
        discovered_at="2026-08-31T00:00:00+00:00", fetched_at="2026-08-31T00:00:00+00:00",
    )
    result = enrich(raw, "SPECIALIST_MEDIA")
    assert result.is_f1_relevant
    assert not any(entity.normalized_name == "spa-francorchamps" for entity in result.entities)


def test_content_hash_changes_when_content_changes():
    assert content_hash("same", "one") != content_hash("same", "two")


def test_same_url_from_two_sources_keeps_two_content_ids():
    first = RawContent("one", "One", "rss", None, "https://example.com/story", "https://example.com/story", "title", "body", None, "en", None, "now", "now", "now")
    second = RawContent("two", "Two", "rss", None, "https://example.com/story", "https://example.com/story", "title", "body", None, "en", None, "now", "now", "now")
    assert _content_id(first) != _content_id(second)


def test_ranking_prefers_fresh_multi_source_story():
    now = datetime(2026, 8, 26, tzinfo=timezone.utc)
    fresh = {"importance_score": 0.5, "source_count": 3, "velocity": 2, "last_updated_at": now.isoformat()}
    old = {"importance_score": 0.5, "source_count": 1, "velocity": 0, "last_updated_at": "2026-08-24T00:00:00+00:00"}
    assert story_score(fresh, now) > story_score(old, now)


def test_ranking_uses_category_and_confirmation_when_importance_is_default():
    now = datetime(2026, 8, 26, tzinfo=timezone.utc)
    important = {
        "importance_score": 0.5, "category": "FIA", "status": "CONFIRMED",
        "source_count": 1, "velocity": 0, "last_updated_at": now.isoformat(),
    }
    routine = {
        "importance_score": 0.5, "category": "BREAKING", "status": "REPORTED",
        "source_count": 1, "velocity": 0, "last_updated_at": now.isoformat(),
    }
    assert story_score(important, now) > story_score(routine, now)


def test_ranking_deprioritizes_obvious_social_promotions_only():
    now = datetime(2026, 8, 26, tzinfo=timezone.utc)
    promo = {
        "title_en": "@McLarenF1: Things we love to see! 🧡🙌",
        "importance_score": 0.5, "category": "DRIVER", "status": "REPORTED",
        "source_count": 1, "velocity": 0, "last_updated_at": now.isoformat(),
    }
    news = {
        "title_en": "@Racingnews365c: Lando confirms a new McLaren contract #F1",
        "importance_score": 0.5, "category": "DRIVER", "status": "REPORTED",
        "source_count": 1, "velocity": 0, "last_updated_at": now.isoformat(),
    }
    assert story_score(promo, now) < story_score(news, now)


def test_story_matching_does_not_merge_shared_team_into_different_event():
    story = {
        "title_en": "McLaren appealing Monaco GP result",
        "entities_json": '["mclaren", "monaco"]',
        "keywords_json": '["mclaren", "appealing", "monaco", "result"]',
    }
    raw = RawContent(
        source_id="test", source_name="Test", source_type="rss", external_id="2",
        url="https://example.com/honda", canonical_url="https://example.com/honda",
        title="Why Honda's F1 project looks different from its Red Bull years",
        content="The engine project is entering a new phase.", author=None, language="en",
        published_at="2026-08-26T00:00:00+00:00", discovered_at="2026-08-26T00:00:00+00:00",
        fetched_at="2026-08-26T00:00:00+00:00",
    )
    result = enrich(raw, "SPECIALIST_MEDIA")
    relationship, confidence = classify(result, story)
    assert relationship == "UNRELATED"
    assert confidence == 0.0


def test_story_matching_merges_observed_social_article_pair():
    story = {
        "title_en": "@Racingnews365c: Lando is discovering the new \"power and influence\" he holds at McLaren - and using it",
        "entities_json": '["mclaren", "lando norris"]',
        "keywords_json": '["lando", "norris", "mclaren", "power", "influence"]',
    }
    raw = RawContent(
        source_id="racingnews365", source_name="RacingNews365", source_type="rss", external_id="power-influence",
        url="https://racingnews365.com/lando-norris-wielding-new-power-and-influence-at-mclaren",
        canonical_url="https://racingnews365.com/lando-norris-wielding-new-power-and-influence-at-mclaren",
        title="Lando Norris wielding new 'power and influence' at McLaren",
        content="Lando Norris is wielding new power and influence at McLaren.", author=None, language="en",
        published_at="2026-08-31T00:00:00+00:00", discovered_at="2026-08-31T00:00:00+00:00",
        fetched_at="2026-08-31T00:00:00+00:00",
    )
    relationship, confidence = classify(enrich(raw, "TIER_1_MEDIA"), story)
    assert relationship == "SAME_STORY"
    assert confidence == 0.99


def test_observed_shared_phrase_requires_two_matching_entities():
    story = {
        "title_en": "Lando Norris wielding new 'power and influence' at McLaren",
        "entities_json": '["mclaren", "lando norris"]',
        "keywords_json": '["lando", "norris", "mclaren", "power", "influence"]',
    }
    raw = RawContent(
        source_id="test", source_name="Test", source_type="rss", external_id="power-influence-variant",
        url="https://example.com/variant", canonical_url="https://example.com/variant",
        title="Lando Norris discusses 'power and influence' at Mercedes",
        content="A separate team context.", author=None, language="en",
        published_at="2026-08-31T00:00:00+00:00", discovered_at="2026-08-31T00:00:00+00:00",
        fetched_at="2026-08-31T00:00:00+00:00",
    )
    relationship, _ = classify(enrich(raw, "TIER_1_MEDIA"), story)
    assert relationship != "SAME_STORY"


def test_story_matching_merges_observed_lawson_return_pair():
    story = {
        "title_en": "Liam Lawson names 'most challenging' aspect of super-sub Red Bull appearance",
        "entities_json": '["red bull", "liam lawson"]',
        "keywords_json": '["liam", "lawson", "red", "bull", "challenging", "aspect", "appearance"]',
    }
    raw = RawContent(
        source_id="x-f1-list", source_name="X F1 List", source_type="twitter", external_id="lawson-return",
        url="https://x.com/example/status/1", canonical_url="https://x.com/example/status/1",
        title='@Racingnews365c: Liam has named the "most challenging" aspect he faced during his return to Red Bull #Lawson #RedBull #F1',
        content="Liam Lawson discussed the most challenging aspect of his return to Red Bull.", author=None, language="en",
        published_at="2026-08-31T00:00:00+00:00", discovered_at="2026-08-31T00:00:00+00:00",
        fetched_at="2026-08-31T00:00:00+00:00",
    )
    relationship, confidence = classify(enrich(raw, "TIER_2_MEDIA"), story)
    assert relationship == "SAME_STORY"
    assert confidence == 0.99


def test_story_matching_preserves_opposite_claims():
    story = {
        "title_en": "FIA confirms front wing flex tests at Monza",
        "entities_json": '["fia", "monza"]',
        "keywords_json": '["fia", "front", "wing", "tests", "monza", "event:italian-gp", "topic:technical"]',
    }
    raw = RawContent(
        source_id="test", source_name="Test", source_type="rss", external_id="3",
        url="https://example.com/contradiction", canonical_url="https://example.com/contradiction",
        title="FIA denies front wing flex tests at Monza", content="FIA denies front wing flex tests at Monza",
        author=None, language="en", published_at="2026-08-26T00:00:00+00:00",
        discovered_at="2026-08-26T00:00:00+00:00", fetched_at="2026-08-26T00:00:00+00:00",
    )
    relationship, _ = classify(enrich(raw, "SPECIALIST_MEDIA"), story)
    assert relationship == "CONTRADICTING_CLAIM"


def test_viewpoint_negation_is_not_a_contradiction():
    story = {
        "title_en": "What Charles Leclerc did not understand about Ferrari strategy",
        "entities_json": '["ferrari", "charles leclerc"]',
        "keywords_json": '["charles", "leclerc", "ferrari", "strategy", "event:dutch-gp", "topic:strategy"]',
    }
    raw = RawContent(
        source_id="test", source_name="Test", source_type="rss", external_id="6",
        url="https://example.com/confirmed", canonical_url="https://example.com/confirmed",
        title="Pit-lane start for Dutch GP confirmed after rule breach", content="Dutch GP confirmed",
        author=None, language="en", published_at="2026-08-26T00:00:00+00:00",
        discovered_at="2026-08-26T00:00:00+00:00", fetched_at="2026-08-26T00:00:00+00:00",
    )
    assert classify(enrich(raw, "SPECIALIST_MEDIA"), story)[0] != "CONTRADICTING_CLAIM"


def test_fia_non_f1_feed_item_is_not_relevant():
    raw = RawContent(
        source_id="fia", source_name="FIA", source_type="rss", external_id="7",
        url="https://example.com/rally", canonical_url="https://example.com/rally",
        title="FIA World Rally Championship event preview",
        content="Rally regulations and event information. The FIA Formula 1 World Championship is also mentioned in the footer.", author=None, language="en",
        published_at="2026-08-26T00:00:00+00:00", discovered_at="2026-08-26T00:00:00+00:00",
        fetched_at="2026-08-26T00:00:00+00:00",
    )
    assert not enrich(raw, "OFFICIAL").is_f1_relevant


def test_non_f1_series_item_is_not_relevant_without_an_f1_title_anchor():
    raw = RawContent(
        source_id="test", source_name="Test", source_type="rss", external_id="8",
        url="https://example.com/motogp", canonical_url="https://example.com/motogp",
        title="MotoGP: Márquez wins Aragon sprint",
        content="MotoGP race coverage; the site's footer also links to Formula 1 coverage.",
        author=None, language="en", published_at="2026-08-26T00:00:00+00:00",
        discovered_at="2026-08-26T00:00:00+00:00", fetched_at="2026-08-26T00:00:00+00:00",
    )
    assert not enrich(raw, "SPECIALIST_MEDIA").is_f1_relevant


def test_indy_item_with_f1_term_in_body_is_not_relevant():
    raw = RawContent(
        source_id="test", source_name="Test", source_type="rss", external_id="8b",
        url="https://example.com/indy", canonical_url="https://example.com/indy",
        title="Indy: O’Ward recovers from bad pit stop to win Milwaukee race 2",
        content="The footer also links to Formula 1 coverage.", author=None, language="en",
        published_at="2026-08-26T00:00:00+00:00", discovered_at="2026-08-26T00:00:00+00:00",
        fetched_at="2026-08-26T00:00:00+00:00",
    )
    assert not enrich(raw, "SPECIALIST_MEDIA").is_f1_relevant


def test_euro_rx_item_with_f1_term_in_body_is_not_relevant():
    raw = RawContent(
        source_id="test", source_name="Test", source_type="rss", external_id="8c",
        url="https://example.com/euro-rx", canonical_url="https://example.com/euro-rx",
        title="Pailler delivers home masterclass to claim maiden Euro RX victory in France",
        content="The footer also links to Formula 1 coverage.", author=None, language="en",
        published_at="2026-08-26T00:00:00+00:00", discovered_at="2026-08-26T00:00:00+00:00",
        fetched_at="2026-08-26T00:00:00+00:00",
    )
    assert not enrich(raw, "SPECIALIST_MEDIA").is_f1_relevant


def test_historic_non_f1_visibility_guard_preserves_f1_crossover():
    assert is_explicit_non_f1_only("Palou wins the Indy title", set())
    assert not is_explicit_non_f1_only("Tsunoda considers IndyCar as F1 options narrow", {"yuki tsunoda"})


def test_strong_non_f1_context_overrides_automotive_entity_aliases():
    assert is_explicit_non_f1_only(
        "Milwaukee Mile 2026: O’Ward wins ahead of Palou", set()
    )
    assert is_explicit_non_f1_only(
        "New Year’s Day increase could raise prices on the Toyota RAV4 and Honda Civic",
        {"honda"},
    )
    assert not is_explicit_non_f1_only(
        "Honda confirms its F1 project for the 2026 season", {"honda"}
    )


def test_broadcaster_brand_does_not_anchor_non_f1_promo():
    assert is_explicit_non_f1_only(
        "@SkySportsF1: Join us LIVE for more IndyCar - Milwaukee Mile 250", set()
    )
    assert not is_explicit_non_f1_only(
        "@SkySportsF1: F1 qualifying is live from Monza", set()
    )


def test_f1_crossover_with_non_f1_series_remains_relevant():
    raw = RawContent(
        source_id="test", source_name="Test", source_type="rss", external_id="9",
        url="https://example.com/hadjar", canonical_url="https://example.com/hadjar",
        title="Isack Hadjar turned to MotoGP legend over injury advice",
        content="The F1 driver's injury recovery is discussed.",
        author=None, language="en", published_at="2026-08-26T00:00:00+00:00",
        discovered_at="2026-08-26T00:00:00+00:00", fetched_at="2026-08-26T00:00:00+00:00",
    )
    assert enrich(raw, "SPECIALIST_MEDIA").is_f1_relevant


def test_story_matching_does_not_merge_roundup_titles():
    story = {
        "title_en": "Ferrari team orders after the Dutch GP",
        "entities_json": '["ferrari", "dutch grand prix"]',
        "keywords_json": '["ferrari", "team", "orders", "event:dutch-gp", "topic:strategy"]',
    }
    raw = RawContent(
        source_id="test", source_name="Test", source_type="rss", external_id="4",
        url="https://example.com/roundup", canonical_url="https://example.com/roundup",
        title="Mercedes upgrades and Ferrari team orders - F1 Q&A",
        content="A multi-topic roundup.", author=None, language="en",
        published_at="2026-08-26T00:00:00+00:00", discovered_at="2026-08-26T00:00:00+00:00",
        fetched_at="2026-08-26T00:00:00+00:00",
    )
    relationship, _ = classify(enrich(raw, "SPECIALIST_MEDIA"), story)
    assert relationship == "RELATED_STORY"

    narrow = RawContent(
        source_id="test", source_name="Test", source_type="rss", external_id="5",
        url="https://example.com/narrow", canonical_url="https://example.com/narrow",
        title="Hamilton: Ferrari pushing hard for car upgrades", content="Ferrari upgrades",
        author=None, language="en", published_at="2026-08-26T00:00:00+00:00",
        discovered_at="2026-08-26T00:00:00+00:00", fetched_at="2026-08-26T00:00:00+00:00",
    )
    assert classify(enrich(narrow, "SPECIALIST_MEDIA"), story)[0] in {"RELATED_STORY", "UNRELATED"}


def test_matching_keeps_identical_roundup_titles_non_mutating():
    story = {
        "title_en": "Ferrari McLaren title fight questions - F1 Roundup",
        "entities_json": '["ferrari", "mclaren"]',
        "keywords_json": '["ferrari", "mclaren", "title", "fight", "questions"]',
    }
    raw = RawContent(
        source_id="test", source_name="Test", source_type="rss", external_id="10",
        url="https://example.com/exact-roundup", canonical_url="https://example.com/exact-roundup",
        title="Ferrari McLaren title fight questions - F1 Roundup",
        content="Several independent topics are collected in one article.", author=None, language="en",
        published_at="2026-08-26T00:00:00+00:00", discovered_at="2026-08-26T00:00:00+00:00",
        fetched_at="2026-08-26T00:00:00+00:00",
    )
    relationship, _ = classify(enrich(raw, "SPECIALIST_MEDIA"), story)
    assert relationship == "RELATED_STORY"
