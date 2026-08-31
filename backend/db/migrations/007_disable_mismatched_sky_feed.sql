UPDATE sources
SET enabled = 0,
    health = 'disabled',
    last_failure_at = NULL
WHERE id = 'sky-f1';
