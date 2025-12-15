"""Entry point for the Telegram bot."""
from __future__ import annotations

import asyncio
import logging
from pathlib import Path

from aiogram import Bot, Dispatcher
from aiogram.enums import ParseMode

from bot.config import settings
from bot.handlers import start, upload
from bot.services import data_store

logging.basicConfig(level=logging.INFO)


def build_dispatcher() -> Dispatcher:
    dp = Dispatcher()
    dp.include_router(start.router)
    dp.include_router(upload.router)
    return dp


async def main() -> None:
    bot = Bot(token=settings.bot_token, parse_mode=ParseMode.HTML)
    dispatcher = build_dispatcher()
    storage_dir = Path(__file__).resolve().parent.parent / "storage" / "analytics"
    data_store.configure_store(settings.data_retention_minutes, storage_dir)

    await dispatcher.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
