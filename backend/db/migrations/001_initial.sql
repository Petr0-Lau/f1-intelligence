CREATE TABLE sources (
    id TEXT PRIMARY KEY,
    name TEXT NOT NULL,
    type TEXT NOT NULL,
    homepage TEXT NOT NULL,
    feed_url TEXT,
    language TEXT NOT NULL DEFAULT 'en',
    country TEXT,
    tier TEXT NOT NULL,
    enabled INTEGER NOT NULL DEFAULT 0,
    fetch_interval_seconds INTEGER NOT NULL DEFAULT 900,
    requires_auth INTEGER NOT NULL DEFAULT 0,
    last_success_at TEXT,
    last_failure_at TEXT,
    health TEXT NOT NULL DEFAULT 'unknown',
    metadata_json TEXT NOT NULL DEFAULT '{}'
);

CREATE TABLE contents (
    id TEXT PRIMARY KEY,
    source_id TEXT NOT NULL REFERENCES sources(id),
    source_type TEXT NOT NULL,
    external_id TEXT,
    url TEXT NOT NULL,
    canonical_url TEXT NOT NULL,
    title TEXT NOT NULL,
    content TEXT NOT NULL,
    author TEXT,
    language TEXT NOT NULL DEFAULT 'en',
    published_at TEXT,
    discovered_at TEXT NOT NULL,
    fetched_at TEXT NOT NULL,
    content_hash TEXT NOT NULL,
    relevant INTEGER,
    enrichment_json TEXT NOT NULL DEFAULT '{}',
    metadata_json TEXT NOT NULL DEFAULT '{}',
    UNIQUE(source_id, canonical_url),
    UNIQUE(source_id, content_hash)
);

CREATE TABLE stories (
    id TEXT PRIMARY KEY,
    title_en TEXT NOT NULL,
    title_zh TEXT NOT NULL,
    summary_en TEXT NOT NULL,
    summary_zh TEXT NOT NULL,
    status TEXT NOT NULL,
    category TEXT NOT NULL,
    importance_score REAL NOT NULL DEFAULT 0.5,
    first_seen_at TEXT NOT NULL,
    last_updated_at TEXT NOT NULL,
    source_count INTEGER NOT NULL DEFAULT 0,
    velocity INTEGER NOT NULL DEFAULT 0,
    keywords_json TEXT NOT NULL DEFAULT '[]',
    entities_json TEXT NOT NULL DEFAULT '[]',
    claims_json TEXT NOT NULL DEFAULT '[]',
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL
);

CREATE TABLE claims (
    id TEXT PRIMARY KEY,
    content_id TEXT NOT NULL REFERENCES contents(id),
    story_id TEXT REFERENCES stories(id),
    text TEXT NOT NULL,
    subject TEXT,
    action TEXT,
    event TEXT,
    certainty TEXT NOT NULL,
    confirmation TEXT NOT NULL,
    payload_json TEXT NOT NULL DEFAULT '{}'
);

CREATE TABLE entities (
    id TEXT PRIMARY KEY,
    name TEXT NOT NULL,
    normalized_name TEXT NOT NULL,
    type TEXT NOT NULL,
    UNIQUE(normalized_name, type)
);

CREATE TABLE content_entities (
    content_id TEXT NOT NULL REFERENCES contents(id),
    entity_id TEXT NOT NULL REFERENCES entities(id),
    PRIMARY KEY(content_id, entity_id)
);

CREATE TABLE story_entities (
    story_id TEXT NOT NULL REFERENCES stories(id),
    entity_id TEXT NOT NULL REFERENCES entities(id),
    PRIMARY KEY(story_id, entity_id)
);

CREATE TABLE story_contents (
    story_id TEXT NOT NULL REFERENCES stories(id),
    content_id TEXT NOT NULL REFERENCES contents(id),
    relationship TEXT NOT NULL,
    is_primary_source INTEGER NOT NULL DEFAULT 0,
    is_first_report INTEGER NOT NULL DEFAULT 0,
    added_at TEXT NOT NULL,
    PRIMARY KEY(story_id, content_id)
);

CREATE TABLE story_events (
    id TEXT PRIMARY KEY,
    story_id TEXT NOT NULL REFERENCES stories(id),
    content_id TEXT REFERENCES contents(id),
    event_type TEXT NOT NULL,
    body_en TEXT NOT NULL,
    body_zh TEXT NOT NULL,
    occurred_at TEXT,
    created_at TEXT NOT NULL
);

CREATE INDEX contents_published_idx ON contents(published_at);
CREATE INDEX stories_updated_idx ON stories(last_updated_at);
CREATE INDEX story_events_story_idx ON story_events(story_id, occurred_at);
