from __future__ import annotations

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse

from backend.api import router
from backend.db.core import init_db
from backend.editorial import backfill_story_bodies
from backend.ingestion import seed_sources
from backend.model_test_ui import MODEL_TEST_HTML
from backend.scheduler import start as start_rss_scheduler
from backend.scheduler import stop as stop_rss_scheduler


app = FastAPI(title="F1 Intelligence", version="0.1.0")
app.add_middleware(
    CORSMiddleware,
    allow_origin_regex=r"^https?://(?:localhost|127\.0\.0\.1)(?::\d+)?$",
    allow_methods=["GET", "POST"],
    allow_headers=["*"],
)
app.include_router(router)


@app.get("/model-test", response_class=HTMLResponse, include_in_schema=False)
def model_test_page() -> str:
    return MODEL_TEST_HTML


_rss_scheduler_task = None


@app.on_event("startup")
async def startup() -> None:
    global _rss_scheduler_task
    connection = init_db()
    seed_sources(connection)
    backfill_story_bodies(connection)
    connection.close()
    _rss_scheduler_task = start_rss_scheduler()


@app.on_event("shutdown")
async def shutdown() -> None:
    global _rss_scheduler_task
    await stop_rss_scheduler(_rss_scheduler_task)
    _rss_scheduler_task = None
