from __future__ import annotations

import re
import unicodedata
from datetime import datetime, timezone

from backend.ai.schemas import Claim, Entity, Enrichment
from backend.sources.base import RawContent
from backend.sources.normalize import clean_text


TEAM_ALIASES = {
    "ferrari": ("Ferrari", "法拉利", "TEAM"),
    "mclaren": ("McLaren", "迈凯伦", "TEAM"),
    "mercedes": ("Mercedes", "梅赛德斯", "TEAM"),
    "red bull": ("Red Bull", "红牛", "TEAM"),
    "redbull": ("Red Bull", "红牛", "TEAM"),
    "red bull racing": ("Red Bull", "红牛", "TEAM"),
    "aston martin": ("Aston Martin", "阿斯顿·马丁", "TEAM"),
    "alpine": ("Alpine", "阿尔派", "TEAM"),
    "williams": ("Williams", "威廉姆斯", "TEAM"),
    "sauber": ("Sauber", "索伯", "TEAM"),
    "kick sauber": ("Sauber", "索伯", "TEAM"),
    "racing bulls": ("Racing Bulls", "红牛二队", "TEAM"),
    "rb f1": ("Racing Bulls", "红牛二队", "TEAM"),
    "audi": ("Audi", "奥迪", "TEAM"),
    "haas": ("Haas", "哈斯", "TEAM"),
    "cadillac": ("Cadillac", "凯迪拉克", "TEAM"),
    "honda": ("Honda", "本田", "TEAM"),
    "フェラーリ": ("Ferrari", "法拉利", "TEAM"),
    "メルセデス": ("Mercedes", "梅赛德斯", "TEAM"),
    "マクラーレン": ("McLaren", "迈凯伦", "TEAM"),
    "キャデラック": ("Cadillac", "凯迪拉克", "TEAM"),
}

DRIVER_ALIASES = {
    "max verstappen": ("Max Verstappen", "马克斯·维斯塔潘"),
    "verstappen": ("Max Verstappen", "马克斯·维斯塔潘"),
    "lewis hamilton": ("Lewis Hamilton", "刘易斯·汉密尔顿"),
    "hamilton": ("Lewis Hamilton", "刘易斯·汉密尔顿"),
    "charles leclerc": ("Charles Leclerc", "查尔斯·勒克莱尔"),
    "leclerc": ("Charles Leclerc", "查尔斯·勒克莱尔"),
    "lando norris": ("Lando Norris", "兰多·诺里斯"),
    "norris": ("Lando Norris", "兰多·诺里斯"),
    "oscar piastri": ("Oscar Piastri", "奥斯卡·皮亚斯特里"),
    "piastri": ("Oscar Piastri", "奥斯卡·皮亚斯特里"),
    "george russell": ("George Russell", "乔治·拉塞尔"),
    "russell": ("George Russell", "乔治·拉塞尔"),
    "fernando alonso": ("Fernando Alonso", "费尔南多·阿隆索"),
    "alonso": ("Fernando Alonso", "费尔南多·阿隆索"),
    "carlos sainz": ("Carlos Sainz", "卡洛斯·塞恩斯"),
    "sainz": ("Carlos Sainz", "卡洛斯·塞恩斯"),
    "yuki tsunoda": ("Yuki Tsunoda", "角田裕毅"),
    "tsunoda": ("Yuki Tsunoda", "角田裕毅"),
    "franco colapinto": ("Franco Colapinto", "弗朗哥·科拉平托"),
    "colapinto": ("Franco Colapinto", "弗朗哥·科拉平托"),
    "kimi antonelli": ("Kimi Antonelli", "基米·安东内利"),
    "antonelli": ("Kimi Antonelli", "基米·安东内利"),
    "pierre gasly": ("Pierre Gasly", "皮埃尔·加斯利"),
    "gasly": ("Pierre Gasly", "皮埃尔·加斯利"),
    "nico hulkenberg": ("Nico Hulkenberg", "尼科·霍肯伯格"),
    "hulkenberg": ("Nico Hulkenberg", "尼科·霍肯伯格"),
    "gabriel bortoleto": ("Gabriel Bortoleto", "加布里埃尔·博托莱托"),
    "bortoleto": ("Gabriel Bortoleto", "加布里埃尔·博托莱托"),
    "isack hadjar": ("Isack Hadjar", "伊萨克·哈贾尔"),
    "hadjar": ("Isack Hadjar", "伊萨克·哈贾尔"),
    "liam lawson": ("Liam Lawson", "利亚姆·劳森"),
    "lawson": ("Liam Lawson", "利亚姆·劳森"),
    "ralf schumacher": ("Ralf Schumacher", "拉尔夫·舒马赫"),
    "jack doohan": ("Jack Doohan", "杰克·杜汉"),
    "michael schumacher": ("Michael Schumacher", "迈克尔·舒马赫"),
    "ノリス": ("Lando Norris", "兰多·诺里斯"),
    "アントネッリ": ("Kimi Antonelli", "基米·安东内利"),
    "ペレス": ("Sergio Perez", "塞尔吉奥·佩雷兹"),
    "ピアストリ": ("Oscar Piastri", "奥斯卡·皮亚斯特里"),
    "alex brundle": ("Alex Brundle", "亚历克斯·布伦德尔"),
    "edd straw": ("Edd Straw", "埃德·斯特劳"),
    "james vowles": ("James Vowles", "詹姆斯·沃尔斯"),
    "vowles": ("James Vowles", "詹姆斯·沃尔斯"),
    "marcin budkowski": ("Marcin Budkowski", "马尔钦·布德科夫斯基"),
    "budkowski": ("Marcin Budkowski", "马尔钦·布德科夫斯基"),
    "lowdon": ("Graeme Lowdon", "格雷姆·洛登"),
    "vasseur": ("Frédéric Vasseur", "弗雷德里克·瓦瑟尔"),
}

CIRCUIT_ALIASES = {
    "monza": ("Monza", "蒙扎", "CIRCUIT"),
    "italian grand prix": ("Italian Grand Prix", "意大利大奖赛", "GRAND_PRIX"),
    "イタリアgp": ("Italian Grand Prix", "意大利大奖赛", "GRAND_PRIX"),
    "italian gp": ("Italian Grand Prix", "意大利大奖赛", "GRAND_PRIX"),
    "monaco": ("Monaco", "摩纳哥", "CIRCUIT"),
    "monaco grand prix": ("Monaco", "摩纳哥", "CIRCUIT"),
    "monaco gp": ("Monaco", "摩纳哥", "CIRCUIT"),
    "dutch grand prix": ("Dutch Grand Prix", "荷兰大奖赛", "GRAND_PRIX"),
    "dutch gp": ("Dutch Grand Prix", "荷兰大奖赛", "GRAND_PRIX"),
    "spa": ("Spa-Francorchamps", "斯帕-弗朗科尔尚", "CIRCUIT"),
    "silverstone": ("Silverstone", "银石", "CIRCUIT"),
    "zandvoort": ("Zandvoort", "赞德沃特", "CIRCUIT"),
}

F1_TERMS = {
    "formula 1",
    "formula one",
    "f1",
    "grand prix",
    "fia",
    "pit stop",
    "qualifying",
    "pole position",
    "race weekend",
    *TEAM_ALIASES,
    *DRIVER_ALIASES,
    *CIRCUIT_ALIASES,
}

STOPWORDS = {
    "the", "and", "for", "with", "from", "that", "this", "after", "before", "into", "over",
    "will", "could", "would", "have", "has", "are", "was", "were", "says", "said", "about",
    "their", "they", "team", "race", "more", "than", "how", "why", "what", "when", "where",
}

NON_F1_SERIES = (
    "indy", "indycar", "indy nxt", "nascar", "motogp", "moto gp", "formula e", "formula-e",
    "etrc", "world endurance", "wec", "rally", "rallying", "wrc", "euro rx", "euro rx1", "euro-rx",
)

# Strong non-F1 context observed in real feeds. Keep this list narrow; a
# generic automotive word alone is not enough to reject a cross-series F1 item.
NON_F1_CONTEXT = ("milwaukee mile", "rav4", "civic", "super duty")

TRANSLATIONS = {
    "reportedly": "据报道",
    "confirmed": "已确认",
    "confirmation": "确认",
    "set to": "准备",
    "expected to": "预计将",
    "may": "可能",
    "could": "或将",
    "will": "将",
    "upgrade": "升级",
    "upgrades": "升级",
    "suspension": "悬挂",
    "front wing": "前翼",
    "floor": "地板",
    "penalty": "处罚",
    "contract": "合同",
    "signing": "签约",
    "leaves": "离开",
    "return": "回归",
    "race": "比赛",
    "qualifying": "排位赛",
    "reveals": "透露",
    "reveal": "透露",
}

EVENT_NAMES = {
    "dutch grand prix": "荷兰大奖赛",
    "dutch gp": "荷兰大奖赛",
    "monaco grand prix": "摩纳哥大奖赛",
    "monaco gp": "摩纳哥大奖赛",
    "italian grand prix": "意大利大奖赛",
    "italian gp": "意大利大奖赛",
    "イタリアgp": "意大利大奖赛",
}

MATCH_TOPIC_PATTERNS = {
    "event:dutch-gp": ("dutch grand prix", "dutch gp", "zandvoort"),
    "event:monaco-gp": ("monaco grand prix", "monaco gp", "monaco"),
    "event:italian-gp": ("italian grand prix", "italian gp", "monza"),
    "event:hungarian-gp": ("hungarian grand prix", "hungarian gp", "hungary gp", "hungary"),
    "event:spanish-gp": ("spanish grand prix", "spanish gp", "madring"),
    "event:british-gp": ("british grand prix", "british gp", "silverstone"),
    "event:belgian-gp": ("belgian grand prix", "belgian gp", "spa-francorchamps"),
    "event:austrian-gp": ("austrian grand prix", "austrian gp", "spielberg"),
    "event:canadian-gp": ("canadian grand prix", "canadian gp", "montreal"),
    "event:miami-gp": ("miami grand prix", "miami gp"),
    "topic:drive-to-survive": ("drive to survive", "netflix"),
    "topic:radio": ("radio", "outburst", "outbursts", "fury", "exchange"),
    "topic:steward-abuse": ("abuse", "steward", "legal option", "legal options"),
    "topic:grid-penalty": ("grid penalty", "grid", "penalty"),
    "topic:crash": ("crash", "crashes", "crashed", "shunt", "accident"),
    "topic:kart-race": ("kart", "world-record"),
    "topic:team-boss": ("team boss", "replace", "replaces", "replaced"),
    "topic:technical": ("upgrade", "upgrades", "suspension", "front wing", "floor", "aero"),
    "topic:strategy": ("strategy", "strategies", "pit", "pit orders", "team order", "orders"),
    "topic:contract": ("contract", "renew", "signing"),
    "topic:performance": ("fastest car", "fight for the championship", "horrible to drive"),
    "topic:championship": ("championship", "title"),
    "topic:team-strategy": ("guinea pig", "team order", "orders"),
    "topic:appeal": ("appeal", "controversy", "fairness", "integrity"),
    "topic:qualifying": ("qualifying", "pole"),
    "topic:practice": ("practice", "free practice", "fp1", "fp2", "fp3"),
    "topic:sprint": ("sprint",),
    "topic:race-result": ("victory", "wins", "race result", "podium", "finishes"),
}

GENERIC_TITLE_RE = re.compile(r"相关报道出现新进展|合同谈判出现新进展|引发关注|消息传出")


def match_topics(text: str) -> set[str]:
    lowered = text.casefold()
    return {
        topic
        for topic, patterns in MATCH_TOPIC_PATTERNS.items()
        if any(pattern in lowered for pattern in patterns)
    }


def normalize_name(value: str) -> str:
    return " ".join(unicodedata.normalize("NFKD", value).casefold().split())


def tokenize(value: str) -> set[str]:
    return {
        token
        for token in re.findall(r"[a-zA-Z][a-zA-Z0-9'-]{2,}", value.casefold())
        if token not in STOPWORDS
    }


def _contains_term(text: str, term: str) -> bool:
    return re.search(rf"(?<!\w){re.escape(term)}(?!\w)", text) is not None


def is_explicit_non_f1_only(title: str, entity_names: set[str] | None = None) -> bool:
    """Return true only for a title anchored to another racing series."""
    lowered = title.casefold()
    explicit_non_f1 = any(_contains_term(lowered, term) for term in NON_F1_SERIES)
    strong_non_f1_context = any(_contains_term(lowered, term) for term in NON_F1_CONTEXT)
    # Broadcaster account names (for example ``@SkySportsF1``) are not story
    # anchors. Remove the brand before checking whether the title itself names
    # an F1 event or series; otherwise an IndyCar promo can pass the boundary.
    anchor_text = lowered.replace("sky sports f1", " ").replace("skysportsf1", " ")
    title_f1_anchor = any(
        _contains_term(anchor_text, term)
        for term in ("formula 1", "formula one", "f1", "grand prix")
    )
    meaningful_entities = {
        normalize_name(name) for name in (entity_names or set())
    } - {"fia"}
    return (
        (explicit_non_f1 and not meaningful_entities)
        or strong_non_f1_context
    ) and not title_f1_anchor


def _find_entities(text: str) -> list[Entity]:
    lowered = text.casefold()
    found: dict[tuple[str, str], Entity] = {}
    for alias, (name, _, kind) in {**TEAM_ALIASES, **CIRCUIT_ALIASES}.items():
        if (alias in lowered if not alias.isascii() else _contains_term(lowered, alias)):
            found[(normalize_name(name), kind)] = Entity(
                name=name, normalized_name=normalize_name(name), type=kind
            )
    for alias, (name, _) in DRIVER_ALIASES.items():
        if (alias in lowered if not alias.isascii() else re.search(rf"\b{re.escape(alias)}\b", lowered)):
            found[(normalize_name(name), "DRIVER")] = Entity(
                name=name, normalized_name=normalize_name(name), type="DRIVER"
            )
    if "fia" in lowered:
        found[("fia", "REGULATION")] = Entity(
            name="FIA", normalized_name="fia", type="REGULATION"
        )
    return list(found.values())


def _certainty(text: str, official: bool) -> tuple[str, str]:
    lowered = text.casefold()
    if official or re.search(r"\b(confirmed|official|announced)\b", lowered):
        return "CONFIRMED", "CONFIRMED"
    if re.search(r"\b(may|could|possible|reportedly|expected|rumou?r)\b", lowered):
        return "POSSIBLE", "UNCONFIRMED"
    return "REPORTED", "UNCONFIRMED"


def _category(text: str) -> str:
    lowered = text.casefold()
    if any(word in lowered for word in ("upgrade", "suspension", "floor", "wing", "aero", "technical")):
        return "TECHNICAL"
    if "fia" in lowered or any(word in lowered for word in ("regulation", "rule change", "penalty")):
        return "FIA"
    if any(word in lowered for word in ("qualifying", "grand prix", "race weekend", "pole")):
        return "RACE_WEEKEND"
    if any(alias in lowered for alias in DRIVER_ALIASES):
        return "DRIVER"
    if any(alias in lowered for alias in TEAM_ALIASES):
        return "TEAM"
    return "BREAKING"


def _translate_title(title: str, entities: list[Entity]) -> str:
    lowered = title.casefold()
    driver = next((DRIVER_ALIASES[alias][1] for alias in DRIVER_ALIASES if (alias in lowered if not alias.isascii() else re.search(rf"\b{re.escape(alias)}\b", lowered))), None)
    team = next((TEAM_ALIASES[alias][1] for alias in TEAM_ALIASES if alias in lowered), None)
    event = next((chinese for alias, chinese in EVENT_NAMES.items() if alias in lowered), None)
    subject = driver or team or event or "F1"
    if "drive to survive" in lowered:
        season = re.search(r"season\s+(\d+)", lowered)
        season_text = f"第{season.group(1)}季" if season else "新一季"
        return f"F1纪录片《Drive to Survive》{season_text}或将聚焦哪些故事"
    if "turn up the heat" in lowered and "ferrari" in lowered and "mercedes" in lowered:
        return "刘易斯·汉密尔顿希望法拉利在争冠中向梅赛德斯施压"
    if "power and influence" in lowered and "mclaren" in lowered:
        return "兰多·诺里斯在迈凯伦获得更大话语权"
    if "set to honour" in lowered and "michael schumacher" in lowered and "monza" in lowered:
        return "法拉利将在蒙扎以特别涂装致敬迈克尔·舒马赫"
    if "bad moments" in lowered and "title charge" in lowered:
        return "基米·安东内利借低谷冲击F1冠军"
    if (
        "antonelli" in lowered
        and "2026" in lowered
        and any(term in lowered for term in ("struggl", "diffic", "dificul"))
        and ("2025" in lowered or "momenti difficili" in lowered)
    ):
        return "基米·安东内利将2025赛季困难转化为2026年争冠动力"
    if (
        "pirelli" in lowered
        and "alonso" in lowered
        and "safety talks" in lowered
        and "failure" in lowered
    ):
        return "费尔南多·阿隆索异常故障后倍耐力准备重启F1安全讨论"
    if "audi issue dampener following bright f1 run" in lowered:
        return "奥迪连续四场得分后为近期F1势头降温"
    if (
        "good chemistry" in lowered
        and "laurent mekies" in lowered
        and "verstappen" in lowered
        and "red bull" in lowered
    ):
        return "梅基斯与维斯塔潘默契良好，红牛持续重建"
    if (
        "2026 f1 italian grand prix" in lowered
        and "monza" in lowered
        and "schedule" in lowered
    ):
        return "2026年F1意大利大奖赛蒙扎赛程一览"
    if (
        "ralf schumacher" in lowered
        and any(term in lowered for term in ("jet ski", "jet-ski"))
        and any(term in lowered for term in ("accident", "crash", "capsize"))
    ):
        return "拉尔夫·舒马赫遭遇喷气式摩托艇事故"
    if "silly season" in lowered and "verstappen" in lowered and "deal" in lowered:
        return "马克斯·维斯塔潘新合同或令车手市场趋于平静"
    if "dead" in lowered and "driver market" in lowered and "new contract" in lowered and "norris" in lowered:
        return "兰多·诺里斯新合同折射F1车手市场趋于沉寂"
    if "interest from elsewhere" in lowered and "mclaren contract" in lowered:
        return "兰多·诺里斯确认签署迈凯伦新合同前曾获其他车队兴趣"
    if "radio" in lowered or "team order" in lowered:
        return f"{subject}回应{event or '大奖赛'}无线电或车队指令争议"
    if "abuse" in lowered and "steward" in lowered:
        return f"FIA回应{subject}处罚引发的网络攻击"
    if "kart" in lowered:
        return f"{subject}将参加卡丁车特别赛事"
    if "タイトル争い" in lowered or "冠军争夺" in lowered:
        return f"{subject}回应冠军争夺"
    if "アップグレード" in lowered or "改良版エンジン" in lowered:
        return f"{subject}计划在{event or 'F1'}投入技术升级"
    if any(term in lowered for term in ("現役を続けたい", "苦戦", "不振", "困惑", "ひどいパフォーマンス")):
        return f"{subject}谈及F1表现与未来计划"
    if "grid" in lowered and "penalty" in lowered:
        return f"{subject}确认{event or '大奖赛'}发车位处罚"
    if "appeal" in lowered:
        return f"{subject}就{event or '大奖赛'}结果提出上诉"
    if "strategy" in lowered or re.search(r"\bpit\b", lowered):
        return f"{subject}回应{event or '大奖赛'}策略决定"
    if "penalty" in lowered or "sanction" in lowered:
        return f"{subject}相关处罚争议升级"
    if "contract" in lowered or "renew" in lowered or "signing" in lowered:
        return f"{subject}合同谈判出现新进展"
    if "upgrade" in lowered or "suspension" in lowered or "front wing" in lowered or "floor" in lowered:
        return f"{subject}准备带来赛车技术升级"
    if "qualifying" in lowered or "pole" in lowered:
        return f"{event or '大奖赛'}排位赛出现新进展"
    if (
        any(term in lowered for term in ("crash", "accident", "shunt", "collision", "capsize"))
        and not re.search(r"\bby accident\b", lowered)
    ):
        accident_event = event if not any(
            marker in lowered for marker in ("jet ski", "watercraft", "moto acuática", "moto aquática")
        ) else None
        accident_subject = driver or team or "F1"
        return f"{accident_subject}{f'在{accident_event}' if accident_event else ''}发生事故"
    if any(word in lowered for word in ("wins", "victory", "podium", "pole")):
        return f"{subject}在{event or '大奖赛'}取得新进展"
    if any(word in lowered for word in ("explains", "reveals", "warns", "claims", "says", "names", "why", "discusses", "plans", "affect")):
        return f"{subject}就{event or 'F1相关议题'}作出回应"
    return f"{subject}相关报道出现新进展"


def title_for_display(story: dict) -> str:
    """Use a newer deterministic title for historic generic fallback rows."""
    stored = story.get("title_zh") or ""
    title_en = story.get("title_en") or ""
    if not title_en or not GENERIC_TITLE_RE.search(stored):
        return stored
    # ponytail: only reparse the ten measured phrase families; a broader
    # historical replay adds avoidable API latency and needs a labelled sample.
    lowered = title_en.casefold()
    phrase_match = any(
        phrase in lowered
        for phrase in (
            "turn up the heat", "power and influence", "set to honour", "bad moments", "silly season",
            "'dead' f1 driver market", "interest from elsewhere",
        )
    )
    antonelli_recovery = (
        "antonelli" in lowered
        and "2026" in lowered
        and any(term in lowered for term in ("struggl", "diffic", "dificul"))
        and ("2025" in lowered or "momenti difficili" in lowered)
    )
    pirelli_safety_recovery = (
        "pirelli" in lowered
        and "alonso" in lowered
        and "safety talks" in lowered
        and "failure" in lowered
    )
    audi_dampener_recovery = "audi issue dampener following bright f1 run" in lowered
    red_bull_chemistry_recovery = (
        "good chemistry" in lowered
        and "laurent mekies" in lowered
        and "verstappen" in lowered
        and "red bull" in lowered
    )
    italian_schedule_recovery = (
        "2026 f1 italian grand prix" in lowered
        and "monza" in lowered
        and "schedule" in lowered
    )
    ralf_accident_recovery = (
        "ralf schumacher" in lowered
        and any(term in lowered for term in ("jet ski", "jet-ski"))
        and any(term in lowered for term in ("accident", "crash", "capsize"))
    )
    if not (
        phrase_match
        or antonelli_recovery
        or pirelli_safety_recovery
        or audi_dampener_recovery
        or red_bull_chemistry_recovery
        or italian_schedule_recovery
        or ralf_accident_recovery
    ):
        return stored
    candidate = _translate_title(title_en, _find_entities(title_en))
    if GENERIC_TITLE_RE.search(candidate):
        return stored
    return f"据报道：{candidate}" if stored.startswith("据报道：") else candidate


def enrich(raw: RawContent, source_tier: str) -> Enrichment:
    text = clean_text(f"{raw.title}. {raw.content}")
    lowered = text.casefold()
    relevance = sum(1 for term in F1_TERMS if term != "fia" and _contains_term(lowered, term))
    # ponytail: title-only match features avoid ingesting every entity/event
    # from a publisher's long RSS excerpt; use a claim-aware extractor when
    # title recall becomes the measured bottleneck.
    match_text = clean_text(raw.title)
    topics = match_topics(match_text)
    entities = _find_entities(match_text)
    meaningful_entities = [entity for entity in entities if entity.normalized_name != "fia"]
    relevant = (relevance > 0 or bool(meaningful_entities)) and not is_explicit_non_f1_only(
        match_text,
        {entity.normalized_name for entity in meaningful_entities},
    )
    certainty, confirmation = _certainty(raw.title, source_tier == "OFFICIAL")
    title_zh = _translate_title(raw.title, entities)
    if certainty == "POSSIBLE" and not title_zh.startswith("据报道"):
        title_zh = f"据报道：{title_zh}"
    summary_en = clean_text(raw.content)[:360] or raw.title
    summary_zh = (
        f"{title_zh}。当前状态为{'已确认' if confirmation == 'CONFIRMED' else '尚未获官方确认'}，"
        "仍需结合更多来源观察。"
    )
    claim_text = summary_en.split(". ", 1)[0]
    subject = entities[0].name if entities else "F1 paddock"
    return Enrichment(
        generated_at=datetime.now(timezone.utc),
        provider_status="heuristic",
        is_f1_relevant=relevant,
        category=_category(match_text),
        title_en=raw.title,
        title_zh=title_zh,
        summary_en=summary_en,
        summary_zh=summary_zh,
        keywords=sorted(set(tokenize(match_text)) | topics),
        entities=entities,
        claim=Claim(
            text=claim_text,
            subject=subject,
            action=claim_text,
            event=next((entity.name for entity in entities if entity.type in {"CIRCUIT", "GRAND_PRIX"}), None),
            certainty=certainty,
            confirmation=confirmation,
        ),
    )
