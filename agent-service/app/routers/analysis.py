import asyncio
import logging

import httpx
from fastapi import APIRouter, BackgroundTasks, HTTPException

from app.crew.analysis_crew import run_analysis_crew
from app.schemas.models import AnalysisCallbackPayload, AnalysisRequest

router = APIRouter()
logger = logging.getLogger(__name__)


@router.post("/analyze", status_code=202)
async def analyze(request: AnalysisRequest, background_tasks: BackgroundTasks):
    """
    Accepts an analysis request from the Quarkus backend.
    Immediately returns 202 Accepted and runs the CrewAI crew in the background.
    On completion, POSTs the result back to request.callback_url.
    """
    logger.info(
        "Received analysis request: session_id=%s, tickers=%s, action=%s",
        request.session_id,
        request.tickers,
        request.action,
    )
    background_tasks.add_task(_run_and_callback, request)
    return {"status": "ACCEPTED", "session_id": str(request.session_id)}


async def _run_and_callback(request: AnalysisRequest):
    """Run CrewAI crew in a thread pool and POST results back to the backend."""
    loop = asyncio.get_event_loop()
    try:
        # Run synchronous CrewAI in a thread pool to avoid blocking the event loop
        agent_reports, recommendations = await loop.run_in_executor(
            None, run_analysis_crew, request.tickers, request.action
        )

        payload = AnalysisCallbackPayload(
            session_id=request.session_id,
            success=True,
            agent_reports=agent_reports,
            recommendations=recommendations,
        )
        logger.info("Analysis complete for session %s, posting callback", request.session_id)

    except Exception as exc:
        logger.exception("Analysis failed for session %s: %s", request.session_id, exc)
        payload = AnalysisCallbackPayload(
            session_id=request.session_id,
            success=False,
            error_message=str(exc),
        )

    await _post_callback(request.callback_url, payload)


async def _post_callback(callback_url: str, payload: AnalysisCallbackPayload):
    """POST the analysis result back to the Quarkus backend."""
    try:
        async with httpx.AsyncClient(timeout=30.0) as client:
            response = await client.post(
                callback_url,
                json=payload.model_dump(mode="json", by_alias=True),
            )
            response.raise_for_status()
            logger.info("Callback posted successfully to %s", callback_url)
    except Exception as exc:
        logger.error("Failed to post callback to %s: %s", callback_url, exc)

