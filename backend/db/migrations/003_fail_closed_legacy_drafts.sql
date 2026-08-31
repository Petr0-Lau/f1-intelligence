UPDATE editorial_drafts
SET ready_to_publish=0
WHERE provider_status <> 'live';
