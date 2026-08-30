-- Keep historical display text consistent with already stored confirmed claims.
UPDATE stories
SET status = 'OFFICIAL'
WHERE status <> 'CONFIRMED'
  AND summary_zh LIKE '%当前状态为尚未获官方确认%'
  AND EXISTS (
      SELECT 1 FROM claims
      WHERE claims.story_id = stories.id AND claims.confirmation = 'CONFIRMED'
  )
  AND EXISTS (
      SELECT 1 FROM story_contents sc
      JOIN contents c ON c.id = sc.content_id
      JOIN sources s ON s.id = c.source_id
      WHERE sc.story_id = stories.id AND s.tier = 'OFFICIAL'
  );

UPDATE stories
SET summary_zh = REPLACE(summary_zh, '当前状态为尚未获官方确认', '当前状态为已确认'),
    body_zh = REPLACE(body_zh, '当前状态为尚未获官方确认', '当前状态为已确认')
WHERE summary_zh LIKE '%当前状态为尚未获官方确认%'
  AND EXISTS (
      SELECT 1 FROM claims
      WHERE claims.story_id = stories.id AND claims.confirmation = 'CONFIRMED'
  );
