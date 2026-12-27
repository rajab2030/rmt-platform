import logging
from pathlib import Path
from typing import Literal

from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import HTMLResponse

from app.apps import service
from app.ops.auth import OperatorIdentity, require_operator
from app.ops.logging_config import log_event
from app.ops.ratelimit import rate_limit_execute

router = APIRouter(prefix="/apps", tags=["apps"])
logger = logging.getLogger("rmt.http")

_PAGE = Path(__file__).with_name("page.html")


@router.get("/ui", response_class=HTMLResponse, include_in_schema=False)
def page():
    """The page itself holds no data; every call it makes is authenticated."""
    return HTMLResponse(
        _PAGE.read_text(encoding="utf-8"),
        headers={"X-Frame-Options": "DENY", "Cache-Control": "no-store"},
    )


@router.get("", dependencies=[Depends(require_operator)])
def list_apps():
    return service.list_apps()


@router.post("/{app_id}/{operation}", dependencies=[Depends(rate_limit_execute)])
def operate(
    app_id: str,
    operation: Literal["start", "stop", "restart"],
    operator: OperatorIdentity = Depends(require_operator),
):
    result = service.operate(app_id, operation, operator.name)
    if result is None:
        raise HTTPException(status_code=404, detail="application is not configured")
    log_event(
        logger,
        "governed_app_operation",
        principal=operator.name,
        app=app_id,
        operation=operation,
        governed_status=result["status"],
        verification=result["verification"],
        action_id=result["action_id"],
        execution_id=result["execution_id"],
    )
    return result
