# Spotify Statistics Bot

MVP-версия Telegram-бота и мини-приложения, которые принимают ZIP-архив с расширенной статистикой Spotify и визуализируют ключевые метрики: динамику прослушиваний, топ треков и артистов, распределение по типам контента и сводные показатели.

## Возможности

- Приём ZIP-архива, выгруженного с [официального сайта Spotify](https://www.spotify.com/).
- Парсинг файлов `Streaming_History_Audio*.json` и `endsong_*.json` внутри архива.
- Расчёт основных метрик (минуты прослушивания, количество стримов, уникальные треки/артисты).
- Формирование интерактивных графиков и таблиц с помощью Plotly.
- Telegram Web App с адаптивным интерфейсом под мобильные устройства.

## Требования

- Python 3.11+
- Установленный Telegram bot token
- Хостинг, доступный из Telegram (для мини-приложения требуется HTTPS)

## Установка

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

Скопируйте файл окружения и заполните значения:

```bash
cp .env.example .env
```

- `TELEGRAM_BOT_TOKEN` — токен вашего бота
- `WEBAPP_URL` — публичная ссылка на мини-приложение (например, `https://example.com/webapp`)
- `DATA_RETENTION_MINUTES` — время хранения аналитики на диске (по умолчанию 60 минут)

## Запуск бота

```bash
source .venv/bin/activate
export $(grep -v '^#' .env | xargs)
python -m bot.main
```

Бот работает по long polling. Убедитесь, что процесс может подключаться к Telegram API.

## Запуск мини-приложения (FastAPI)

```bash
source .venv/bin/activate
export $(grep -v '^#' .env | xargs)
uvicorn webapp.server:app --host 0.0.0.0 --port 8000
```

Разместите приложение за обратным прокси с HTTPS и пропишите конечный URL в переменной `WEBAPP_URL`. Telegram будет открывать эту ссылку по кнопке «Открыть дашборд».

Бот и веб-приложение используют общую директорию `storage/analytics` для обмена готовыми отчётами.

## Архитектура

- `bot/` — Telegram-бот на aiogram 3.
  - `handlers/` — обработчики команд и загрузок.
  - `services/` — парсинг архива, аналитика, in-memory storage.
- `webapp/` — FastAPI + статический фронтенд на Plotly.
- `requirements.txt` — зависимости проекта.

## Roadmap

- Авторизация и хранение истории в базе данных.
- Расширенные визуализации (жанры, сравнение периодов).
- Уведомления о новых отчётах прямо в боте.
