"""Utilities to parse Spotify extended streaming history archives."""
from __future__ import annotations

import json
import zipfile
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Iterable, List

import pandas as pd


@dataclass
class StreamEntry:
    """Single listen entry extracted from the Spotify archive."""

    track_name: str | None
    artist_name: str | None
    album_name: str | None
    ms_played: int
    ended_at: datetime
    media_type: str


STREAMING_HISTORY_PREFIXES = (
    "Streaming_History_Audio",
    "endsong",
)


def _is_streaming_history_file(name: str) -> bool:
    return name.endswith(".json") and name.split("/")[-1].startswith(STREAMING_HISTORY_PREFIXES)


def _extract_text(row: dict, *keys: str) -> str | None:
    for key in keys:
        value = row.get(key)
        if isinstance(value, str) and value.strip():
            return value.strip()
    return None


def _detect_media_type(row: dict) -> str:
    if row.get("episode_name") or row.get("spotify_episode_uri"):
        return "Podcast"
    if row.get("audiobook_title") or row.get("audiobook_uri"):
        return "Audiobook"
    return "Music"


def _parse_metadata(row: dict) -> tuple[str | None, str | None, str | None, str]:
    media_type = _detect_media_type(row)
    if media_type == "Podcast":
        title = _extract_text(row, "episode_name", "master_metadata_track_name")
        show = _extract_text(row, "episode_show_name", "master_metadata_album_artist_name")
        album = show or _extract_text(row, "master_metadata_album_album_name")
        return title, show, album, media_type
    if media_type == "Audiobook":
        chapter = _extract_text(row, "audiobook_chapter_title", "master_metadata_track_name")
        book = _extract_text(row, "audiobook_title", "master_metadata_album_album_name")
        author = _extract_text(row, "master_metadata_album_artist_name", "artistName") or book
        return chapter or book, author, book, media_type
    # Default to music track metadata
    title = _extract_text(row, "master_metadata_track_name", "trackName")
    artist = _extract_text(row, "master_metadata_album_artist_name", "artistName")
    album = _extract_text(row, "master_metadata_album_album_name", "albumName")
    return title, artist, album, media_type


def _safe_int(value: object) -> int:
    try:
        return int(value)
    except (TypeError, ValueError):
        return 0


def _load_entries_from_json_bytes(payload: bytes) -> Iterable[StreamEntry]:
    data = json.loads(payload.decode("utf-8"))
    for row in data:
        ended = row.get("ts") or row.get("endTime")
        if not ended:
            continue
        try:
            ended_at = datetime.fromisoformat(ended.replace("Z", "+00:00"))
        except ValueError:
            continue
        track_name, artist_name, album_name, media_type = _parse_metadata(row)
        yield StreamEntry(
            track_name=track_name,
            artist_name=artist_name,
            album_name=album_name,
            ms_played=_safe_int(row.get("ms_played") or row.get("msPlayed")),
            ended_at=ended_at.astimezone(timezone.utc),
            media_type=media_type,
        )


def load_streaming_history(archive_path: Path) -> List[StreamEntry]:
    """Extract streaming history entries from the provided archive."""

    entries: List[StreamEntry] = []
    with zipfile.ZipFile(archive_path) as archive:
        for name in archive.namelist():
            if not _is_streaming_history_file(name):
                continue
            with archive.open(name) as fp:
                payload = fp.read()
            entries.extend(list(_load_entries_from_json_bytes(payload)))
    entries.sort(key=lambda item: item.ended_at)
    return entries


def entries_to_dataframe(entries: Iterable[StreamEntry]) -> pd.DataFrame:
    records = []
    for e in entries:
        if e.media_type == "Podcast":
            track = e.track_name or "Unknown Episode"
            artist = e.artist_name or "Unknown Show"
            album = e.album_name or "Unknown Show"
        elif e.media_type == "Audiobook":
            track = e.track_name or "Unknown Chapter"
            artist = e.artist_name or "Unknown Audiobook"
            album = e.album_name or "Unknown Audiobook"
        else:
            track = e.track_name or "Unknown Track"
            artist = e.artist_name or "Unknown Artist"
            album = e.album_name or "Unknown Album"
        records.append(
            {
                "track_name": track,
                "artist_name": artist,
                "album_name": album,
                "ms_played": e.ms_played,
                "ended_at": e.ended_at,
                "media_type": e.media_type,
            }
        )
    frame = pd.DataFrame.from_records(records)
    if not frame.empty:
        frame["ended_at"] = pd.to_datetime(frame["ended_at"], utc=True)
        frame["minutes_played"] = frame["ms_played"] / 1000 / 60
        frame["date"] = frame["ended_at"].dt.date
        frame["month"] = frame["ended_at"].dt.to_period("M").dt.to_timestamp()
    return frame
