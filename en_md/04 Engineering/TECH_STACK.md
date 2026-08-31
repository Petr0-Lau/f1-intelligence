# Tech Stack

- Backend: Python 3.9-compatible FastAPI, Uvicorn, Pydantic 2, feedparser and SQLite for the first runnable slice.
- Client: Expo/React Native/TypeScript, with native primitives and minimal dependencies.
- Production database direction: PostgreSQL with pgvector when deployment and measured retrieval volume justify it.
- Queue direction: a single worker process first; Redis + a queue only when scheduled ingestion needs durable distributed execution.
- Tests: pytest for domain and API checks; fixture dataset for Story matching.

The local-first choice is recorded in [[DECISIONS]] because PostgreSQL, Redis, Docker and Agent-Reach are not available in the audited environment.

## Related

[[ARCHITECTURE]] · [[DECISIONS]] · [[OPERATIONS]] · [[TESTING]] · [[CODE_MAP]] · [[ROADMAP]]
