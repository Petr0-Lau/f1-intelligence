-- Existing deployments contain historical cross-source duplicates. Keep them
-- as evidence and enforce tweet_id uniqueness at the ingestion boundary.
CREATE INDEX IF NOT EXISTS contents_x_external_id_idx
    ON contents(source_type, external_id);
