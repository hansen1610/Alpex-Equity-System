"""Settings endpoint — runtime-customizable parameters (no restart)."""

from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_session
from app.core.runtime_settings import CUSTOMIZABLE, apply_overrides, get_effective_settings

router = APIRouter(prefix="/settings", tags=["settings"])


@router.get("")
async def get_settings_endpoint() -> dict:
    s = get_effective_settings()
    return {
        "fields": [
            {
                "key": f.key,
                "label": f.label,
                "group": f.group,
                "type": f.type,
                "min": f.min,
                "max": f.max,
                "value": getattr(s, f.key),
            }
            for f in CUSTOMIZABLE
        ]
    }


@router.put("")
async def put_settings_endpoint(
    payload: dict, session: AsyncSession = Depends(get_session)
) -> dict:
    try:
        await apply_overrides(session, payload)
        await session.commit()
    except ValueError as exc:
        await session.rollback()
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail=str(exc)) from exc
    # return refreshed effective values
    s = get_effective_settings()
    return {
        "fields": [
            {"key": f.key, "label": f.label, "value": getattr(s, f.key)} for f in CUSTOMIZABLE if f.key in payload
        ]
    }
