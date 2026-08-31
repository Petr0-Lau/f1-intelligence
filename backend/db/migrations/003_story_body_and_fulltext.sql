ALTER TABLE contents ADD COLUMN fulltext TEXT NOT NULL DEFAULT '';
ALTER TABLE contents ADD COLUMN content_fulltext_status TEXT NOT NULL DEFAULT 'RSS_ONLY';
ALTER TABLE contents ADD COLUMN fulltext_fetched_at TEXT;
ALTER TABLE contents ADD COLUMN fulltext_error TEXT;

ALTER TABLE stories ADD COLUMN story_type TEXT NOT NULL DEFAULT 'STANDALONE';
ALTER TABLE stories ADD COLUMN timeline_enabled INTEGER NOT NULL DEFAULT 0;
ALTER TABLE stories ADD COLUMN body_zh TEXT NOT NULL DEFAULT '';
ALTER TABLE stories ADD COLUMN body_generated_at TEXT;
ALTER TABLE stories ADD COLUMN body_version TEXT NOT NULL DEFAULT 'story_body.v1';
ALTER TABLE stories ADD COLUMN body_provider_status TEXT NOT NULL DEFAULT 'heuristic';
ALTER TABLE stories ADD COLUMN body_coverage TEXT NOT NULL DEFAULT 'RSS_ONLY';

ALTER TABLE story_events ADD COLUMN significance TEXT NOT NULL DEFAULT 'NORMAL';
ALTER TABLE story_events ADD COLUMN title_zh TEXT NOT NULL DEFAULT '';
ALTER TABLE story_events ADD COLUMN description_zh TEXT NOT NULL DEFAULT '';
ALTER TABLE story_events ADD COLUMN supporting_content_ids_json TEXT NOT NULL DEFAULT '[]';

UPDATE stories
SET body_zh=summary_zh,
    body_generated_at=updated_at,
    body_version='story_body.legacy.v0',
    body_provider_status='heuristic',
    body_coverage='RSS_ONLY';

UPDATE stories
SET story_type='DEVELOPING', timeline_enabled=1
WHERE id IN (
    SELECT story_id FROM story_events GROUP BY story_id HAVING COUNT(*) > 1
);

UPDATE story_events
SET title_zh=CASE WHEN title_zh='' THEN body_zh ELSE title_zh END,
    description_zh=CASE WHEN description_zh='' THEN body_zh ELSE description_zh END;
