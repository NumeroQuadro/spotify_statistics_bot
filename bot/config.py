"""Configuration utilities for the Telegram bot."""
from __future__ import annotations

import os
from dataclasses import dataclass


@dataclass
class Settings:
    """Runtime configuration loaded from environment variables."""

    bot_token: str
    webapp_url: str
    data_retention_minutes: int = 60

    @classmethod
    def from_env(cls) -> "Settings":
        token = os.getenv("TELEGRAM_BOT_TOKEN")
        if not token:
            raise RuntimeError("TELEGRAM_BOT_TOKEN environment variable is required")
        webapp_url = os.getenv("WEBAPP_URL")
        if not webapp_url:
            raise RuntimeError("WEBAPP_URL environment variable is required")
        retention_minutes = int(os.getenv("DATA_RETENTION_MINUTES", "60"))
        return cls(
            bot_token=token,
            webapp_url=webapp_url,
            data_retention_minutes=retention_minutes,
        )


settings = Settings.from_env()
