from __future__ import annotations

from datetime import datetime
from typing import Literal, Optional

from pydantic import BaseModel, Field


class Entity(BaseModel):
    name: str
    normalized_name: str
    type: Literal[
        "DRIVER",
        "TEAM",
        "PERSON",
        "CIRCUIT",
        "GRAND_PRIX",
        "REGULATION",
        "CAR",
        "COMPONENT",
    ]


class Claim(BaseModel):
    text: str
    subject: Optional[str] = None
    action: Optional[str] = None
    event: Optional[str] = None
    certainty: Literal["POSSIBLE", "REPORTED", "CONFIRMED"]
    confirmation: Literal["UNCONFIRMED", "PARTIALLY_CONFIRMED", "CONFIRMED"]


FactConfidence = Literal[
    "CONFIRMED",
    "HIGH_CONFIDENCE",
    "REPORTED",
    "SPECULATIVE",
    "UNKNOWN",
]
FactKind = Literal["CONFIRMED_FACT", "REPORTED_CLAIM", "EXCLUSIVE_CLAIM", "ANALYSIS", "INFERENCE"]


class AIArtifact(BaseModel):
    schema_version: str
    model: str
    prompt_version: str
    generated_at: datetime
    provider_status: Literal["live", "heuristic", "fallback"]


class SourceReference(BaseModel):
    source_id: str
    source_name: str
    url: str
    tier: str
    published_at: Optional[str] = None


class SourceStructure(BaseModel):
    source_id: str
    paragraph_count: int = 0
    labels: list[str] = Field(default_factory=list)


class NewsFact(BaseModel):
    fact_id: str
    text: str
    subject: Optional[str] = None
    action: Optional[str] = None
    event: Optional[str] = None
    confidence: FactConfidence
    kind: FactKind
    source_ids: list[str] = Field(default_factory=list)
    attribution_required: bool = False
    quote: Optional[str] = None
    quote_speaker: Optional[str] = None


class FactPack(AIArtifact):
    schema_version: str = "fact_pack.v1"
    source_refs: list[SourceReference] = Field(default_factory=list)
    facts: list[NewsFact] = Field(default_factory=list)
    entities: list[Entity] = Field(default_factory=list)
    dates: list[str] = Field(default_factory=list)
    numbers: list[str] = Field(default_factory=list)
    history: list[str] = Field(default_factory=list)
    uncertainties: list[str] = Field(default_factory=list)
    open_questions: list[str] = Field(default_factory=list)


class ResearchNote(BaseModel):
    source_ids: list[str] = Field(default_factory=list)
    new_information: list[str] = Field(default_factory=list)
    supports_fact_ids: list[str] = Field(default_factory=list)
    contradicts_fact_ids: list[str] = Field(default_factory=list)
    unresolved_questions: list[str] = Field(default_factory=list)


class ResearchedFactPack(AIArtifact):
    schema_version: str = "researched_fact_pack.v1"
    source_refs: list[SourceReference] = Field(default_factory=list)
    facts: list[NewsFact] = Field(default_factory=list)
    entities: list[Entity] = Field(default_factory=list)
    dates: list[str] = Field(default_factory=list)
    numbers: list[str] = Field(default_factory=list)
    history: list[str] = Field(default_factory=list)
    uncertainties: list[str] = Field(default_factory=list)
    open_questions: list[str] = Field(default_factory=list)
    research_notes: list[ResearchNote] = Field(default_factory=list)
    source_count: int = 0


class EditorialAngle(AIArtifact):
    schema_version: str = "editorial_angle.v1"
    core_question: str
    editorial_angle: str
    reader_value: str
    main_takeaway: str


class OutlineSection(BaseModel):
    section_id: str
    heading: str
    purpose: str
    fact_ids: list[str] = Field(default_factory=list)
    source_ids: list[str] = Field(default_factory=list)


class IndependentOutline(AIArtifact):
    schema_version: str = "independent_outline.v1"
    working_title: str
    dek: str
    sections: list[OutlineSection] = Field(default_factory=list)


class DraftParagraph(BaseModel):
    text: str
    fact_ids: list[str] = Field(default_factory=list)
    source_ids: list[str] = Field(default_factory=list)
    certainty: FactConfidence
    section_id: Optional[str] = None


class ArticleDraft(AIArtifact):
    schema_version: str = "article_draft.v1"
    language: str = "zh-CN"
    title: str
    dek: str
    paragraphs: list[DraftParagraph] = Field(default_factory=list)
    source_ids: list[str] = Field(default_factory=list)
    outline_section_ids: list[str] = Field(default_factory=list)


class AttributionAudit(AIArtifact):
    schema_version: str = "attribution_audit.v1"
    passed: bool
    required_fact_ids: list[str] = Field(default_factory=list)
    covered_fact_ids: list[str] = Field(default_factory=list)
    missing_fact_ids: list[str] = Field(default_factory=list)
    issues: list[str] = Field(default_factory=list)


class CertaintyAudit(AIArtifact):
    schema_version: str = "certainty_audit.v1"
    passed: bool
    violations: list[str] = Field(default_factory=list)


class SimilarityAudit(AIArtifact):
    schema_version: str = "similarity_audit.v1"
    passed: bool
    lexical_similarity: float = 0.0
    structural_similarity: float = 0.0
    repeated_ngrams: list[str] = Field(default_factory=list)
    issues: list[str] = Field(default_factory=list)


class FinalEditorialAudit(AIArtifact):
    schema_version: str = "final_editorial_audit.v1"
    has_required_attributions: bool
    certainty_preserved: bool
    low_lexical_similarity: bool
    low_structural_similarity: bool
    no_unsupported_claims: bool
    multi_source_research: bool
    all_ai_stages_live: bool
    ready_to_publish: bool
    blocking_reasons: list[str] = Field(default_factory=list)


class EditorialPipelineResult(BaseModel):
    fact_pack: FactPack
    researched_facts: ResearchedFactPack
    angle: EditorialAngle
    outline: IndependentOutline
    draft: ArticleDraft
    attribution: AttributionAudit
    certainty: CertaintyAudit
    similarity: SimilarityAudit
    final_audit: FinalEditorialAudit


class Enrichment(BaseModel):
    schema_version: str = "enrichment.v1"
    model: str = "heuristic"
    prompt_version: str = "none"
    generated_at: datetime
    provider_status: Literal["live", "heuristic", "fallback"]
    is_f1_relevant: bool
    category: str
    title_en: str
    title_zh: str
    summary_en: str
    summary_zh: str
    keywords: list[str] = Field(default_factory=list)
    entities: list[Entity] = Field(default_factory=list)
    claim: Claim
