"""Test helpers."""

from __future__ import annotations

import json

import pytest


def make_page(program: list, city: str = "amberg") -> str:
    """Build a page like cineplex.de, with the data split over two chunks."""
    payload = (
        '41:["$","$L43",null,'
        + json.dumps({"city": city, "programUIData": program}, separators=(",", ":"))
        + "]\n"
    )
    half = len(payload) // 2
    scripts = "".join(
        f"<script>self.__next_f.push({json.dumps([1, part])})</script>"
        for part in (payload[:half], payload[half:])
    )
    return f"<html><script>self.__next_f.push([0])</script>{scripts}</html>"


def show(show_id: str, when: str, **kwargs) -> dict:
    """Build one performance."""
    release = {
        "twoDthreeDCapability": kwargs.pop("dim", "2D"),
        "technicalCapabilities": kwargs.pop("tech", []),
    }
    if info := kwargs.pop("info", None):
        release["showboxMiddleInfo"] = info
    return {
        "performanceId": show_id,
        "performanceDateAndTime": when,
        "centerName": "Cineplex Amberg",
        "centerCineOrderNumber": "369",
        "auditoriumName": "Kino 2",
        "performanceIsSellable": True,
        "performanceIsPaused": False,
        "releaseCapabilities": release,
        **kwargs,
    }


PROGRAM = [
    {
        "movieTitle": "MET Opera: Manon (2027)",
        "movieWinTicketFilmId": "B",
        "movieGenres": "",
        "movieLaunchDateGermany": "$undefined",
        "performances": [show("b1", "2027-04-03T18:00:00+02:00", info=["EVENT"])],
    },
    {
        "movieTitle": "Testfilm",
        "movieWinTicketFilmId": "A",
        "movieDuration": 121,
        "movieAgeRating": 12,
        "movieGenres": "Abenteuer, Animation",
        "movieLaunchDateGermany": "2026-12-16T00:00:00.000Z",
        "moviePoster": {"url": "https://example.org/a.jpg"},
        "movieDetailsUrl": "/amberg/film/testfilm-A",
        "performances": [
            show("a3", "2026-12-30T20:00:00+01:00", centerName="Anderes Kino"),
            show(
                "a2",
                "2026-12-30T17:00:00+01:00",
                dim="3D",
                tech=["4DX", "Dolby Atmos"],
                info=["OV"],
                associatedCategory="English Showtimes",
            ),
            show("a1", "2026-12-29T21:00:00+01:00"),
            show("a0", "2026-12-29T15:00:00+01:00"),
            {"performanceId": "broken"},
        ],
    },
    {"movieTitle": "Ohne Vorstellung", "performances": []},
]


@pytest.fixture(autouse=True)
def _enable_custom(enable_custom_integrations):
    """Allow the custom integration in tests."""
