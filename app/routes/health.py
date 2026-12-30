"""Liveness, and what the startup warm-up is doing."""

from __future__ import annotations

from fastapi import APIRouter

from app import warmup

router = APIRouter()


@router.get("/health")
def health() -> dict:
    return {"status": "ok", "stub": True, "warmup": warmup.status()}
