"""Client and parser for the public Cineplex programme pages.

Cineplex has no public API. The programme is embedded as JSON in the normal
HTML page (Next.js "flight" data). This module extracts that JSON and converts
it into the structure used by the Kinoheld integration, so that the
kinoheld-card can display it unchanged.

This module does not import Home Assistant and can be tested on its own.
"""

from __future__ import annotations

from datetime import datetime, timedelta
import json
import re
from typing import Any
import unicodedata

import aiohttp

from .const import BASE_URL, TICKET_URL

_PUSH_MARKER = "self.__next_f.push("
_DECODER = json.JSONDecoder()
_TIMEOUT = aiohttp.ClientTimeout(total=30)

_LANGUAGE_FLAGS: dict[str, tuple[str, str]] = {
    # Same code and name as Kinoheld, so existing card filters keep working.
    "ov": ("original", "Originalversion"),
    "omu": ("omu", "OmU"),
    "omeu": ("omeu", "OmeU"),
}


class CineplexError(Exception):
    """Base error."""


class CineplexConnectionError(CineplexError):
    """The website could not be reached."""


class CineplexParseError(CineplexError):
    """The website was reached, but the data was not found in it."""


def slugify(text: str) -> str:
    """Return a lowercase code such as 'met-opera'."""
    text = text.lower()
    for src, dst in (("ä", "ae"), ("ö", "oe"), ("ü", "ue"), ("ß", "ss")):
        text = text.replace(src, dst)
    text = unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode()
    return re.sub(r"[^a-z0-9]+", "-", text).strip("-")


def _clean(value: Any) -> Any:
    """Turn the placeholders of the page data into None."""
    if value in ("", "$undefined"):
        return None
    return value


def extract_payload(html: str) -> str:
    """Join all text chunks that the page pushes to the browser."""
    chunks: list[str] = []
    pos = 0
    while (start := html.find(_PUSH_MARKER, pos)) != -1:
        start += len(_PUSH_MARKER)
        try:
            chunk, end = _DECODER.raw_decode(html, start)
        except ValueError:
            pos = start
            continue
        pos = end
        if (
            isinstance(chunk, list)
            and len(chunk) > 1
            and chunk[0] == 1
            and isinstance(chunk[1], str)
        ):
            chunks.append(chunk[1])
    return "".join(chunks)


def extract_list(html: str, key: str) -> list[dict[str, Any]]:
    """Return the JSON list stored under *key* in the page data."""
    payload = extract_payload(html)
    marker = f'"{key}":'
    start = payload.find(marker)
    if start == -1:
        raise CineplexParseError(f"'{key}' not found in the page")
    start += len(marker)
    while payload[start : start + 1].isspace():
        start += 1
    try:
        value, _ = _DECODER.raw_decode(payload, start)
    except ValueError as err:
        raise CineplexParseError(f"'{key}' is not valid JSON") from err
    if not isinstance(value, list):
        raise CineplexParseError(f"'{key}' is not a list")
    return value


def parse_cities(html: str) -> list[dict[str, Any]]:
    """Return all active cities with their active cinemas."""
    cities: list[dict[str, Any]] = []
    for city in extract_list(html, "cityList"):
        if not city.get("cityIsActive") or not city.get("citySlug"):
            continue
        cinemas = [
            {"id": c["centerSlug"], "name": c["centerName"]}
            for c in city.get("cityCenters") or []
            if c.get("centerIsActive") and c.get("centerSlug") and c.get("centerName")
        ]
        cities.append(
            {
                "slug": city["citySlug"],
                "name": city.get("cityName") or city["citySlug"],
                "cinemas": cinemas,
            }
        )
    return sorted(cities, key=lambda c: slugify(c["name"]))


def _flag(code: str, category: str, name: str) -> dict[str, str]:
    return {"code": code, "category": category, "name": name}


def _build_flags(title: str, performance: dict[str, Any]) -> list[dict[str, str]]:
    """Build the flags of one show in Kinoheld format."""
    flags: list[dict[str, str]] = []
    release = performance.get("releaseCapabilities") or {}

    if release.get("twoDthreeDCapability") == "3D":
        flags.append(_flag("3d", "TECHNOLOGY", "3D"))
    flags.extend(
        _flag(slugify(tech), "TECHNOLOGY", tech)
        for tech in release.get("technicalCapabilities") or []
    )

    middle_info = release.get("showboxMiddleInfo")
    for info in middle_info if isinstance(middle_info, list) else []:
        if info == "EVENT":  # only says that it is an event, not which one
            continue
        code, name = _LANGUAGE_FLAGS.get(info.lower(), (slugify(info), info))
        flags.append(_flag(code, "LANGUAGE", name))

    if title.lower().startswith("met opera"):
        flags.append(_flag("met-opera", "EVENT", "MET OPERA"))
    if category := _clean(performance.get("associatedCategory")):
        category = category.strip()
        flags.append(_flag(slugify(category), "EVENT", category))
    return flags


def _parse_show(title: str, performance: dict[str, Any]) -> dict[str, Any]:
    order_number = _clean(performance.get("centerCineOrderNumber"))
    show_id = performance["performanceId"]
    return {
        "id": show_id,
        "beginning": performance["performanceDateAndTime"],
        "flags": _build_flags(title, performance),
        # Extra fields, not part of the Kinoheld format.
        "auditorium": _clean(performance.get("auditoriumName")),
        "cinema": _clean(performance.get("centerName")),
        "bookable": bool(
            performance.get("performanceIsSellable")
            and not performance.get("performanceIsPaused")
        ),
        "url": f"{TICKET_URL}/{order_number}/{show_id}" if order_number else None,
    }


def parse_program(
    html: str,
    city_slug: str,
    *,
    now: datetime,
    cinema_name: str | None = None,
    days_ahead: int = 0,
) -> list[dict[str, Any]]:
    """Return the programme in Kinoheld format, ordered by next show.

    *now* must be timezone aware. Shows that have already begun are left out.
    """
    limit = now + timedelta(days=days_ahead) if days_ahead else None
    movies: list[dict[str, Any]] = []

    for movie in extract_list(html, "programUIData"):
        title = (_clean(movie.get("movieTitle")) or "").strip()
        if not title:
            continue

        shows: list[tuple[datetime, dict[str, Any]]] = []
        for performance in movie.get("performances") or []:
            try:
                begin = datetime.fromisoformat(performance["performanceDateAndTime"])
                show = _parse_show(title, performance)
            except (KeyError, TypeError, ValueError):
                continue  # one broken entry must not hide the whole programme
            if cinema_name and show["cinema"] != cinema_name:
                continue
            if begin <= now or (limit and begin > limit):
                continue
            shows.append((begin, show))
        if not shows:
            continue
        shows.sort(key=lambda item: item[0])

        poster = movie.get("moviePoster")
        poster_url = _clean(poster.get("url")) if isinstance(poster, dict) else None
        released = _clean(movie.get("movieLaunchDateGermany"))
        genres = _clean(movie.get("movieGenres")) or ""
        details = _clean(movie.get("movieDetailsUrl"))

        movies.append(
            {
                "id": movie.get("movieWinTicketFilmId"),
                "title": title,
                "duration": _clean(movie.get("movieDuration")),
                "released": released[:10] if released else None,
                "genres": [g.strip() for g in genres.split(",") if g.strip()],
                "url": f"{BASE_URL}{details or f'/{city_slug}/programm'}",
                "poster_url": poster_url,
                "thumbnail_url": poster_url,
                "next_show": shows[0][1]["beginning"],
                "show_count": len(shows),
                "shows": [show for _, show in shows],
                # Extra field, not part of the Kinoheld format.
                "age_rating": _clean(movie.get("movieAgeRating")),
            }
        )

    movies.sort(key=lambda m: datetime.fromisoformat(m["next_show"]))
    return movies


class CineplexClient:
    """Load pages from cineplex.de."""

    def __init__(self, session: aiohttp.ClientSession) -> None:
        """Initialize the client."""
        self._session = session

    async def _get(self, path: str) -> str:
        try:
            async with self._session.get(
                f"{BASE_URL}{path}",
                headers={"Accept": "text/html"},
                timeout=_TIMEOUT,
            ) as resp:
                resp.raise_for_status()
                return await resp.text()
        except aiohttp.ClientResponseError as err:
            raise CineplexConnectionError(f"HTTP {err.status}") from err
        except (aiohttp.ClientError, TimeoutError) as err:
            raise CineplexConnectionError(str(err) or type(err).__name__) from err

    async def get_cities_page(self) -> str:
        """Return the HTML of the start page, which holds the city list."""
        return await self._get("/")

    async def get_program_page(self, city_slug: str) -> str:
        """Return the HTML of the programme page of a city."""
        return await self._get(f"/{city_slug}/programm")
