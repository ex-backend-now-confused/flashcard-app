"""Turn a document into flashcards.

A deployed skeleton: the pages, the endpoints and the deployment are real, and
the extraction behind them is being migrated one piece at a time. Keeping it
live from day one means every piece is tested on the public URL rather than on
a laptop.

This module wires the app together and holds no request logic. Routes live in
app/routes/, shared HTML in app/views.py.
"""

from __future__ import annotations

from contextlib import asynccontextmanager

from fastapi import FastAPI

from app import warmup
from app.routes import cards, health, parse


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Start the model downloads before the first request arrives."""
    warmup.start()
    yield


app = FastAPI(title="flashcard-app", version="0.1.0", lifespan=lifespan)

app.include_router(health.router)
app.include_router(parse.router)
app.include_router(cards.router)
