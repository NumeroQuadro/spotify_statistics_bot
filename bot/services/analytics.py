"""Analytics helpers to transform streaming history into charts."""
from __future__ import annotations

from typing import Dict

import pandas as pd
import plotly.express as px


def _bar_chart(df: pd.DataFrame, x: str, y: str, title: str) -> Dict[str, str]:
    fig = px.bar(df, x=x, y=y, title=title, text=y)
    fig.update_layout(margin=dict(l=20, r=20, t=60, b=20), template="plotly_dark")
    fig.update_traces(textposition="outside")
    return fig.to_dict()


def _line_chart(df: pd.DataFrame, x: str, y: str, title: str) -> Dict[str, str]:
    fig = px.line(df, x=x, y=y, title=title, markers=True)
    fig.update_layout(margin=dict(l=20, r=20, t=60, b=20), template="plotly_dark")
    return fig.to_dict()


def _pie_chart(df: pd.DataFrame, names: str, values: str, title: str) -> Dict[str, str]:
    fig = px.pie(df, names=names, values=values, title=title, hole=0.4)
    fig.update_layout(margin=dict(l=20, r=20, t=60, b=20), template="plotly_dark")
    return fig.to_dict()


def build_analytics(frame: pd.DataFrame) -> Dict[str, object]:
    if frame.empty:
        return {
            "summary": {
                "total_streams": 0,
                "total_minutes": 0,
                "unique_tracks": 0,
                "unique_artists": 0,
            },
            "charts": {},
        }

    total_streams = len(frame)
    total_minutes = round(frame["minutes_played"].sum(), 2)
    top_tracks = (
        frame.groupby("track_name")["minutes_played"].sum().sort_values(ascending=False).head(10)
    )
    top_artists = (
        frame.groupby("artist_name")["minutes_played"].sum().sort_values(ascending=False).head(10)
    )
    timeline = frame.groupby("month")["minutes_played"].sum().reset_index()
    media_split = (
        frame.groupby("media_type")["minutes_played"].sum().reset_index().rename(columns={"media_type": "media"})
    )

    charts: Dict[str, Dict[str, str]] = {}
    if not top_tracks.empty:
        charts["top_tracks"] = _bar_chart(
            top_tracks.reset_index(),
            x="minutes_played",
            y="track_name",
            title="Top tracks by minutes listened",
        )
    if not top_artists.empty:
        charts["top_artists"] = _bar_chart(
            top_artists.reset_index(),
            x="minutes_played",
            y="artist_name",
            title="Top artists by minutes listened",
        )
    if not timeline.empty:
        charts["listening_timeline"] = _line_chart(
            timeline,
            x="month",
            y="minutes_played",
            title="Listening minutes over time",
        )
    if not media_split.empty:
        charts["media_split"] = _pie_chart(
            media_split,
            names="media",
            values="minutes_played",
            title="Media type distribution",
        )

    return {
        "summary": {
            "total_streams": total_streams,
            "total_minutes": total_minutes,
            "unique_tracks": frame["track_name"].nunique(),
            "unique_artists": frame["artist_name"].nunique(),
        },
        "tables": {
            "top_tracks": top_tracks.reset_index().to_dict(orient="records"),
            "top_artists": top_artists.reset_index().to_dict(orient="records"),
        },
        "charts": charts,
    }
