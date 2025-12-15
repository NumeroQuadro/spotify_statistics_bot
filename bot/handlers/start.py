"""Implementation of the /start command."""
from __future__ import annotations

from aiogram import Router
from aiogram.filters import CommandStart
from aiogram.types import Message

from bot.keyboards.main_menu import start_keyboard

router = Router()


@router.message(CommandStart())
async def cmd_start(message: Message) -> None:
    await message.answer(
        (
            "Привет! Пришли мне архив с расширенной статистикой Spotify в формате ZIP,\n"
            "а я подготовлю для тебя дашборд с аналитикой."
        ),
        reply_markup=start_keyboard(),
    )
