UPDATE story_events
SET event_type='UPDATE', significance='NORMAL'
WHERE event_type='NEW_DEVELOPMENT';

DELETE FROM story_events
WHERE event_type NOT IN (
    'FIRST_REPORT', 'UPDATE', 'CONFIRMATION', 'DENIAL',
    'CONTRADICTION', 'OFFICIAL_CONFIRMATION'
);

UPDATE stories
SET story_type='DEVELOPING', timeline_enabled=1
WHERE id IN (
    SELECT DISTINCT story_id FROM story_events
    WHERE event_type <> 'FIRST_REPORT'
);

UPDATE stories
SET story_type='STANDALONE', timeline_enabled=0
WHERE id NOT IN (
    SELECT DISTINCT story_id FROM story_events
    WHERE event_type <> 'FIRST_REPORT'
);
