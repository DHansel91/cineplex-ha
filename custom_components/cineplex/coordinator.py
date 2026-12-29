"""Keeps the imported programme and removes shows that have begun."""

from __future__ import annotations

import logging
from datetime import datetime, timedelta
from typing import Any

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.storage import Store
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator
from homeassistant.util import dt as dt_util

from .api import parse_program, upcoming_program
from .const import (
    ALL_CINEMAS,
    CONF_CINEMA_ID,
    CONF_CINEMA_NAME,
    CONF_CITY_SLUG,
    CONF_DAYS_AHEAD,
    DEFAULT_DAYS_AHEAD,
    DOMAIN,
    STORAGE_VERSION,
)

_LOGGER = logging.getLogger(__name__)

type CineplexConfigEntry = ConfigEntry[CineplexCoordinator]


def get_store(hass: HomeAssistant, entry_id: str) -> Store[dict[str, Any]]:
    """Return the storage of a config entry."""
    return Store(hass, STORAGE_VERSION, f"{DOMAIN}.{entry_id}")


class CineplexCoordinator(DataUpdateCoordinator[list[dict[str, Any]]]):
    """Holds the programme of one cinema. It never contacts cineplex.de."""

    config_entry: CineplexConfigEntry

    def __init__(self, hass: HomeAssistant, entry: CineplexConfigEntry) -> None:
        """Initialize the coordinator."""
        super().__init__(
            hass,
            _LOGGER,
            config_entry=entry,
            name=f"{DOMAIN}_{entry.data[CONF_CINEMA_ID]}",
            # Only filters the stored data, see _async_update_data.
            update_interval=timedelta(minutes=5),
        )
        self.city_slug: str = entry.data[CONF_CITY_SLUG]
        self.cinema_id: str = entry.data[CONF_CINEMA_ID]
        self.cinema_name: str = entry.data[CONF_CINEMA_NAME]
        self.last_import: datetime | None = None
        self._movies: list[dict[str, Any]] = []
        self._store = get_store(hass, entry.entry_id)

    async def _async_setup(self) -> None:
        """Load the last import after a restart."""
        if stored := await self._store.async_load():
            self._movies = stored["movies"]
            self.last_import = dt_util.parse_datetime(stored["last_import"])

    async def _async_update_data(self) -> list[dict[str, Any]]:
        """Return everything that has not begun yet."""
        return upcoming_program(
            self._movies,
            now=dt_util.now(),
            cinema_name=None if self.cinema_id == ALL_CINEMAS else self.cinema_name,
            days_ahead=self.config_entry.options.get(
                CONF_DAYS_AHEAD, DEFAULT_DAYS_AHEAD
            ),
        )

    async def async_import(self, html: str) -> tuple[int, int]:
        """Take over a programme page. Returns the number of movies and shows."""
        # The page is over 1 MB, so parse it outside the event loop.
        self._movies = await self.hass.async_add_executor_job(
            parse_program, html, self.city_slug
        )
        self.last_import = dt_util.now()
        await self._store.async_save(
            {"movies": self._movies, "last_import": self.last_import.isoformat()}
        )
        await self.async_refresh()
        return len(self.data), sum(movie["show_count"] for movie in self.data)
