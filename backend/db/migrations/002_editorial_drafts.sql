CREATE TABLE editorial_drafts (
    id TEXT PRIMARY KEY,
    story_id TEXT NOT NULL REFERENCES stories(id),
    draft_json TEXT NOT NULL,
    audit_json TEXT NOT NULL,
    provider_status TEXT NOT NULL,
    ready_to_publish INTEGER NOT NULL DEFAULT 0,
    created_at TEXT NOT NULL
);

CREATE INDEX editorial_drafts_story_idx ON editorial_drafts(story_id, created_at);
