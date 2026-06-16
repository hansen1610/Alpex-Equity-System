"""API v1 router composition."""

from __future__ import annotations

from fastapi import APIRouter

from app.api.v1 import evaluation, features, marketdata, rankings, system

api_router = APIRouter()
api_router.include_router(system.router)
api_router.include_router(marketdata.router)
api_router.include_router(features.router)
api_router.include_router(rankings.router)
api_router.include_router(evaluation.router)
