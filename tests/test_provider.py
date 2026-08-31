import json
import sqlite3
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

import pytest

from backend.ai.provider import NewsAIProvider, PublishBlockedError, enrich, source_structure
from backend.ai.schemas import (
    ArticleDraft,
    DraftParagraph,
    EditorialAngle,
    IndependentOutline,
    OutlineSection,
    ResearchedFactPack,
    SourceReference,
)
from backend.config import AISettings
from backend.editorial import _draft_body
from backend.sources.base import RawContent, SourceConfig


def _raw() -> RawContent:
    return RawContent(
        source_id="test", source_name="Test", source_type="rss", external_id="1",
        url="https://example.com/story", canonical_url="https://example.com/story",
        title="Ferrari confirms a new front wing for Monza",
        content="The team will test the upgrade during the Italian Grand Prix.",
        author=None, language="en", published_at="2026-08-26T00:00:00+00:00",
        discovered_at="2026-08-26T00:00:00+00:00", fetched_at="2026-08-26T00:00:00+00:00",
    )


class _ProviderHandler(BaseHTTPRequestHandler):
    mode = "valid"
    calls = 0
    request_json = None
    authorization = None

    def do_POST(self):  # noqa: N802
        type(self).calls += 1
        type(self).authorization = self.headers.get("Authorization")
        body = self.rfile.read(int(self.headers["Content-Length"]))
        type(self).request_json = json.loads(body)
        if type(self).mode == "invalid":
            payload = {"choices": [{"message": {"content": "not-json"}}]}
        else:
            result = {
                "is_f1_relevant": True,
                "category": "TECHNICAL",
                "title_zh": "法拉利确认蒙扎前翼升级",
                "summary_en": "Ferrari confirms a new front wing for Monza.",
                "summary_zh": "法拉利确认蒙扎前翼升级。",
                "keywords": ["ferrari", "front wing", "monza"],
                "entities": [{"name": "Ferrari", "normalized_name": "ferrari", "type": "TEAM"}],
                "claim": {
                    "text": "Ferrari confirms a new front wing for Monza.",
                    "subject": "Ferrari", "action": "confirms front wing", "event": "Monza",
                    "certainty": "CONFIRMED", "confirmation": "CONFIRMED",
                },
            }
            content = json.dumps(result)
            if type(self).mode == "fenced":
                result["entities"] = ["McLaren", "Formula 1"]
                content = f"```json\n{json.dumps(result)}\n```"
            payload = {"choices": [{"message": {"content": content}}]}
        encoded = json.dumps(payload).encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(encoded)))
        self.end_headers()
        self.wfile.write(encoded)

    def log_message(self, *_args):
        return


def _server():
    _ProviderHandler.calls = 0
    _ProviderHandler.request_json = None
    _ProviderHandler.authorization = None
    server = ThreadingHTTPServer(("127.0.0.1", 0), _ProviderHandler)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    return server, thread


def test_openai_compatible_provider_validates_live_structured_output(monkeypatch):
    _ProviderHandler.mode = "valid"
    server, thread = _server()
    try:
        monkeypatch.setenv("AI_PROVIDER", "openai_compatible")
        monkeypatch.setenv("AI_PROVIDER_API_KEY", "test-secret")
        monkeypatch.setenv("AI_PROVIDER_BASE_URL", f"http://127.0.0.1:{server.server_port}/v1")
        monkeypatch.setenv("AI_PROVIDER_MODEL", "test-model")
        monkeypatch.setenv("AI_PROVIDER_MAX_RETRIES", "0")
        monkeypatch.setenv("AI_PROVIDER_JSON_MODE", "true")
        result = enrich(_raw(), "SPECIALIST_MEDIA")
        assert result.provider_status == "live"
        assert result.model == "test-model"
        assert result.title_en == _raw().title
        assert result.title_zh == "法拉利确认蒙扎前翼升级"
        assert _ProviderHandler.authorization == "Bearer test-secret"
        assert _ProviderHandler.request_json["model"] == "test-model"
        assert _ProviderHandler.request_json["response_format"] == {"type": "json_object"}

        assert _ProviderHandler.request_json["max_completion_tokens"] == 2048
    finally:
        server.shutdown()
        server.server_close()
        thread.join(timeout=2)


def test_minimax_compatible_request_omits_undocumented_json_mode(monkeypatch):
    _ProviderHandler.mode = "valid"
    server, thread = _server()
    try:
        monkeypatch.setenv("AI_PROVIDER", "openai_compatible")
        monkeypatch.setenv("AI_PROVIDER_API_KEY", "test-secret")
        monkeypatch.setenv("AI_PROVIDER_BASE_URL", f"http://127.0.0.1:{server.server_port}/v1")
        monkeypatch.setenv("AI_PROVIDER_MODEL", "MiniMax-M3")
        monkeypatch.setenv("AI_PROVIDER_JSON_MODE", "false")
        monkeypatch.setenv("AI_PROVIDER_REASONING_SPLIT", "true")
        monkeypatch.setenv("AI_PROVIDER_MAX_RETRIES", "0")
        result = enrich(_raw(), "SPECIALIST_MEDIA")
        assert result.provider_status == "live"
        assert "response_format" not in _ProviderHandler.request_json
        assert _ProviderHandler.request_json["reasoning_split"] is True
    finally:
        server.shutdown()
        server.server_close()
        thread.join(timeout=2)


def test_invalid_provider_output_uses_explicit_fallback(monkeypatch):
    _ProviderHandler.mode = "invalid"
    server, thread = _server()
    try:
        monkeypatch.setenv("AI_PROVIDER", "openai_compatible")
        monkeypatch.setenv("AI_PROVIDER_API_KEY", "test-secret")
        monkeypatch.setenv("AI_PROVIDER_BASE_URL", f"http://127.0.0.1:{server.server_port}/v1")
        monkeypatch.setenv("AI_PROVIDER_MAX_RETRIES", "0")
        result = enrich(_raw(), "SPECIALIST_MEDIA")
        assert result.provider_status == "fallback"
        assert _ProviderHandler.calls == 1
    finally:
        _ProviderHandler.mode = "valid"
        server.shutdown()
        server.server_close()
        thread.join(timeout=2)


def test_provider_accepts_fenced_json_and_drops_unstructured_entities(monkeypatch):
    _ProviderHandler.mode = "fenced"
    server, thread = _server()
    try:
        monkeypatch.setenv("AI_PROVIDER", "openai_compatible")
        monkeypatch.setenv("AI_PROVIDER_API_KEY", "test-secret")
        monkeypatch.setenv("AI_PROVIDER_BASE_URL", f"http://127.0.0.1:{server.server_port}/v1")
        monkeypatch.setenv("AI_PROVIDER_MAX_RETRIES", "0")
        result = enrich(_raw(), "SPECIALIST_MEDIA")
        assert result.provider_status == "live"
        assert result.entities == []
    finally:
        _ProviderHandler.mode = "valid"
        server.shutdown()
        server.server_close()
        thread.join(timeout=2)


def test_ingestion_persists_live_provider_result(monkeypatch, tmp_path):
    _ProviderHandler.mode = "valid"
    server, thread = _server()
    try:
        import backend.ingestion as ingestion

        monkeypatch.setenv("F1_DB_PATH", str(tmp_path / "f1.db"))
        monkeypatch.setenv("AI_PROVIDER", "openai_compatible")
        monkeypatch.setenv("AI_PROVIDER_API_KEY", "test-secret")
        monkeypatch.setenv("AI_PROVIDER_BASE_URL", f"http://127.0.0.1:{server.server_port}/v1")
        monkeypatch.setenv("AI_PROVIDER_MAX_RETRIES", "0")
        monkeypatch.setattr(
            ingestion,
            "SOURCES",
            (SourceConfig("test", "Test", "rss", "https://example.com", "https://example.com/feed", "en", "US", "SPECIALIST_MEDIA"),),
        )
        monkeypatch.setattr(ingestion, "fetch", lambda _source: [_raw()])

        result = ingestion.ingest_all()
        connection = sqlite3.connect(tmp_path / "f1.db")
        stored = json.loads(connection.execute("SELECT enrichment_json FROM contents").fetchone()[0])
        connection.close()
        assert result["new_content"] == 1
        assert stored["provider_status"] == "live"
    finally:
        server.shutdown()
        server.server_close()
        thread.join(timeout=2)


def test_editorial_pipeline_is_structured_and_writer_prompt_has_no_raw_source():
    raw = RawContent(
        source_id="test-long", source_name="Test", source_type="rss", external_id="2",
        url="https://example.com/editorial", canonical_url="https://example.com/editorial",
        title="Ferrari reports a new front wing test at Monza",
        content=(
            "Ferrari reports a new front wing test at Monza. "
            "This long source paragraph contains evidence that belongs to the extractor only. "
            "It must never be handed to the writer as raw prose. "
        ) * 5,
        author=None, language="en", published_at="2026-08-26T00:00:00+00:00",
        discovered_at="2026-08-26T00:00:00+00:00", fetched_at="2026-08-26T00:00:00+00:00",
    )
    provider = NewsAIProvider(AISettings())
    fact_pack = provider.classifyClaims(provider.extractFacts(raw, "SPECIALIST_MEDIA"))
    researched = provider.enrichWithResearch(fact_pack)
    angle = provider.createEditorialAngle(researched)
    outline = provider.createIndependentOutline(researched, angle)
    prompt = provider._stage_prompt("writeArticle", {"facts": researched, "angle": angle, "outline": outline}, ArticleDraft)

    assert fact_pack.source_refs[0].source_id == raw.source_id
    assert fact_pack.facts[0].attribution_required
    assert raw.content not in prompt
    assert "Structured input" in prompt


def test_heuristic_writer_uses_each_fact_once_and_body_drops_duplicate_paragraphs():
    provider = NewsAIProvider(AISettings(provider="heuristic"))
    result = provider.buildEditorialDraft(_raw())
    fact_ids = [fact_id for paragraph in result.draft.paragraphs for fact_id in paragraph.fact_ids]
    duplicated_draft = result.draft.model_copy(
        update={"paragraphs": result.draft.paragraphs + result.draft.paragraphs}
    )
    duplicated_result = result.model_copy(update={"draft": duplicated_draft})

    assert fact_ids == list(dict.fromkeys(fact_ids))
    assert _draft_body(duplicated_result) == _draft_body(result)


def test_attribution_and_certainty_audits_block_unsafe_draft():
    provider = NewsAIProvider(AISettings())
    facts = ResearchedFactPack(
        model="test", prompt_version="test", generated_at="2026-08-26T00:00:00Z", provider_status="heuristic",
        source_refs=[SourceReference(source_id="source-1", source_name="Source", url="https://example.com", tier="MEDIA")],
        facts=[{
            "fact_id": "fact-1", "text": "A reported claim", "confidence": "REPORTED",
            "kind": "REPORTED_CLAIM", "source_ids": ["source-1"], "attribution_required": True,
        }],
        source_count=1,
    )
    draft = ArticleDraft(
        model="test", prompt_version="test", generated_at="2026-08-26T00:00:00Z", provider_status="heuristic",
        title="Independent title", dek="Independent dek", source_ids=["source-1"],
        paragraphs=[DraftParagraph(
            text="A reported claim is confirmed.", fact_ids=["fact-1"], source_ids=[], certainty="CONFIRMED",
        )],
    )
    attribution = provider.verifyAttribution(draft, facts)
    certainty = provider.auditCertainty(draft, facts)
    assert not attribution.passed
    assert not certainty.passed


def test_similarity_audit_detects_copied_phrasing_and_missing_structure():
    provider = NewsAIProvider(AISettings())
    draft = ArticleDraft(
        model="test", prompt_version="test", generated_at="2026-08-26T00:00:00Z", provider_status="heuristic",
        title="Ferrari confirms a new front wing for Monza",
        dek="Ferrari confirms a new front wing for Monza.", source_ids=["source-1"],
        paragraphs=[DraftParagraph(
            text="Ferrari confirms a new front wing for Monza during the Italian Grand Prix.",
            fact_ids=["fact-1"], source_ids=["source-1"], certainty="CONFIRMED",
        )],
        outline_section_ids=["section-1"],
    )
    outline = IndependentOutline(
        model="test", prompt_version="test", generated_at="2026-08-26T00:00:00Z", provider_status="heuristic",
        working_title="Copied", dek="Copied", sections=[OutlineSection(
            section_id="section-1", heading="Ferrari confirms a new front wing for Monza",
            purpose="Copied structure", fact_ids=["fact-1"], source_ids=["source-1"],
        )],
    )
    audit = provider.auditSimilarity(
        draft,
        ["Ferrari confirms a new front wing for Monza during the Italian Grand Prix."],
        [source_structure(_raw())],
        outline,
    )
    assert not audit.passed
    assert audit.lexical_similarity > 0.35
    assert audit.repeated_ngrams


def test_final_editorial_audit_is_fail_closed():
    provider = NewsAIProvider(AISettings())
    attribution = provider.verifyAttribution(
        ArticleDraft(model="test", prompt_version="test", generated_at="2026-08-26T00:00:00Z", provider_status="heuristic", title="x", dek="x"),
        ResearchedFactPack(model="test", prompt_version="test", generated_at="2026-08-26T00:00:00Z", provider_status="heuristic"),
    )
    certainty = provider.auditCertainty(
        ArticleDraft(model="test", prompt_version="test", generated_at="2026-08-26T00:00:00Z", provider_status="heuristic", title="x", dek="x"),
        ResearchedFactPack(model="test", prompt_version="test", generated_at="2026-08-26T00:00:00Z", provider_status="heuristic"),
    )
    similarity = provider.auditSimilarity(
        ArticleDraft(model="test", prompt_version="test", generated_at="2026-08-26T00:00:00Z", provider_status="heuristic", title="x", dek="x"),
        [], [], None,
    )
    final = provider.finalEditorialAudit(attribution, certainty, similarity)
    assert not final.ready_to_publish
    assert not final.low_structural_similarity
    with pytest.raises(PublishBlockedError):
        provider.publishArticle(
            ArticleDraft(model="test", prompt_version="test", generated_at="2026-08-26T00:00:00Z", provider_status="heuristic", title="x", dek="x"),
            final,
        )
