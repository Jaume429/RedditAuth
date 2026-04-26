from __future__ import annotations

import asyncio
import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

from app.config import settings
from app.services.detector import OpportunityDetector
from app.services.detector import DashboardState

logging.basicConfig(level=logging.INFO)

templates = Jinja2Templates(directory=str(settings.base_dir / "templates"))


@asynccontextmanager
async def lifespan(app: FastAPI):
    scheduler_task: asyncio.Task[None] | None = None
    try:
        try:
            settings.validate()
            detector = OpportunityDetector(settings)
            await detector.refresh()
            scheduler_task = asyncio.create_task(detector.run_scheduler())
        except Exception as exc:  # noqa: BLE001
            detector = None
            app.state.dashboard_state = DashboardState(
                opportunities=[],
                last_refresh=None,
                last_error=str(exc),
                refresh_in_progress=False,
            )
        else:
            app.state.dashboard_state = detector.state

        app.state.detector = detector
        yield
    finally:
        if scheduler_task:
            scheduler_task.cancel()
            try:
                await scheduler_task
            except asyncio.CancelledError:
                pass


app = FastAPI(
    title="Reddit Opportunity Detector",
    lifespan=lifespan,
)
app.mount("/static", StaticFiles(directory=str(settings.base_dir / "static")), name="static")


@app.get("/", response_class=HTMLResponse)
async def dashboard(request: Request) -> HTMLResponse:
    dashboard_state = request.app.state.dashboard_state
    return templates.TemplateResponse(
        request,
        "index.html",
        {
            "opportunities": dashboard_state.opportunities,
            "last_refresh": dashboard_state.last_refresh,
            "last_error": dashboard_state.last_error,
            "refresh_in_progress": dashboard_state.refresh_in_progress,
            "refresh_interval_hours": settings.refresh_interval_seconds // 3600,
            "subreddits": settings.subreddits,
        },
    )


@app.get("/api/opportunities", response_class=JSONResponse)
async def list_opportunities() -> JSONResponse:
    dashboard_state = app.state.dashboard_state
    return JSONResponse(
        {
            "opportunities": [item.to_dict() for item in dashboard_state.opportunities],
            "last_refresh": dashboard_state.last_refresh,
            "last_error": dashboard_state.last_error,
            "refresh_in_progress": dashboard_state.refresh_in_progress,
            "refresh_interval_seconds": settings.refresh_interval_seconds,
            "subreddits": settings.subreddits,
        }
    )
