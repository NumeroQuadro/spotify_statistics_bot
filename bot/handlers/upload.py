"""Handler that receives the Spotify archive and processes it."""
from __future__ import annotations

import asyncio
import tempfile
from pathlib import Path

from aiogram import F, Router
from aiogram.types import Message

from bot.services import analytics, data_store, spotify_parser

router = Router()


async def _download_document(message: Message, destination: Path) -> None:
    if message.document is None:
        raise ValueError("message does not contain a document")
    await message.document.download(destination=destination)


@router.message(F.document)
async def handle_archive(message: Message) -> None:
    if not message.document:
        return
    if not message.document.file_name.lower().endswith(".zip"):
        await message.reply("Пожалуйста, пришли ZIP-архив, выгруженный со Spotify.")
        return

    user_id = str(message.from_user.id)
    await message.answer("Получил архив, обрабатываю данные… это может занять до минуты ⏳")

    with tempfile.TemporaryDirectory() as tmp_dir:
        archive_path = Path(tmp_dir) / message.document.file_name
        await _download_document(message, archive_path)

        loop = asyncio.get_running_loop()
        entries = await loop.run_in_executor(None, spotify_parser.load_streaming_history, archive_path)
        frame = spotify_parser.entries_to_dataframe(entries)
        payload = await loop.run_in_executor(None, analytics.build_analytics, frame)

    store = await data_store.get_store()
    await store.set(user_id, payload)

    await message.answer(
        "Готово! Нажми на кнопку \"Открыть дашборд\", чтобы посмотреть статистику.",
    )
