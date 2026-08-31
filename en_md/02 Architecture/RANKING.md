# Ranking

V1 ranking is explainable and configuration-driven:

```text
score = importance × freshness × source_diversity × velocity × source_quality
```

No machine-learning recommendation model is in V1. `Top Stories` uses score, `Developing` uses recent source additions/claim changes, and `Latest` uses `last_updated_at`.

The ranking function is pure and tested with fixed timestamps so it can be tuned without a database migration.

## Related

[[PRODUCT]] · [[USER_EXPERIENCE]] · [[STORY_ENGINE]] · [[API]] · [[TESTING]] · [[CODE_MAP]]
