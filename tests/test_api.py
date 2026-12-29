"""Tests for the parser."""

from datetime import datetime

import pytest

from custom_components.cineplex.api import (
    CineplexParseError,
    parse_cities,
    parse_program,
)

from .conftest import CITIES, PROGRAM, make_page

NOW = datetime.fromisoformat("2026-12-29T20:00:00+01:00")
KINOHELD_KEYS = {
    "id",
    "title",
    "duration",
    "released",
    "genres",
    "url",
    "poster_url",
    "thumbnail_url",
    "next_show",
    "show_count",
    "shows",
}


def _parse(**kwargs):
    return parse_program(
        make_page("programUIData", PROGRAM), "amberg", now=NOW, **kwargs
    )


def test_kinoheld_format() -> None:
    first, second = _parse(cinema_name="Cineplex Amberg")
    assert KINOHELD_KEYS <= set(first)
    assert (first["title"], first["show_count"], first["duration"]) == (
        "Testfilm",
        2,
        121,
    )
    assert first["next_show"] == "2026-12-29T21:00:00+01:00"
    assert first["released"] == "2026-12-16"
    assert first["genres"] == ["Abenteuer", "Animation"]
    assert first["url"] == "https://www.cineplex.de/amberg/film/testfilm-A"
    assert [s["id"] for s in first["shows"]] == ["a1", "a2"]
    assert first["shows"][0]["flags"] == []
    assert first["shows"][1]["flags"] == [
        {"code": "3d", "category": "TECHNOLOGY", "name": "3D"},
        {"code": "4dx", "category": "TECHNOLOGY", "name": "4DX"},
        {"code": "dolby-atmos", "category": "TECHNOLOGY", "name": "Dolby Atmos"},
        {"code": "original", "category": "LANGUAGE", "name": "Originalversion"},
        {"code": "english-showtimes", "category": "EVENT", "name": "English Showtimes"},
    ]
    assert first["shows"][0]["url"] == "https://tickets.cineplex.de/checkout/369/a1"
    assert second["released"] is None and second["genres"] == []
    assert second["shows"][0]["flags"] == [
        {"code": "met-opera", "category": "EVENT", "name": "MET OPERA"}
    ]


def test_filters() -> None:
    assert _parse()[0]["show_count"] == 3
    assert [m["title"] for m in _parse(days_ahead=7)] == ["Testfilm"]
    assert _parse(cinema_name="gibt es nicht") == []


def test_changed_website() -> None:
    with pytest.raises(CineplexParseError):
        parse_program("<html></html>", "amberg", now=NOW)


def test_cities() -> None:
    cities = parse_cities(make_page("cityList", CITIES))
    assert [c["slug"] for c in cities] == ["amberg", "muenster"]
    assert len(cities[1]["cinemas"]) == 2
