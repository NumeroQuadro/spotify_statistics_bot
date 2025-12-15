"""FastAPI application that powers the Telegram Web App dashboard."""
from __future__ import annotations

from pathlib import Path
from typing import Any, Dict

from fastapi import Depends, FastAPI, HTTPException
from fastapi.responses import FileResponse, HTMLResponse

from bot.config import settings
from bot.services import data_store

app = FastAPI(title="Spotify Statistics WebApp")


@app.on_event("startup")
async def configure_store() -> None:
    storage_dir = Path(__file__).resolve().parent.parent / "storage" / "analytics"
    data_store.configure_store(settings.data_retention_minutes, storage_dir)


async def get_user_payload(user_id: str) -> Dict[str, Any]:
    store = await data_store.get_store()
    payload = await store.get(user_id)
    if payload is None:
        raise HTTPException(status_code=404, detail="Данные не найдены. Загрузите архив в боте.")
    return payload


@app.get("/api/users/{user_id}/analytics")
async def api_user_analytics(payload: Dict[str, Any] = Depends(get_user_payload)) -> Dict[str, Any]:
    return payload


@app.get("/webapp", response_class=HTMLResponse)
async def webapp_index() -> HTMLResponse:
    html_path = Path(__file__).parent / "static" / "index.html"
    return HTMLResponse(html_path.read_text(encoding="utf-8"))


@app.get("/webapp/assets/{filename}")
async def webapp_assets(filename: str) -> FileResponse:
    asset_path = Path(__file__).parent / "static" / filename
    if not asset_path.exists():
        raise HTTPException(status_code=404, detail="Asset not found")
    return FileResponse(asset_path)
