"""DataUpdateCoordinator for Cineplex."""

from __future__ import annotations

from datetime import datetime, timedelta
from functools import partial
import logging
from typing import Any

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed
from homeassistant.util import dt as dt_util

from .api import CineplexClient, CineplexError, parse_program
from .const import (
    ALL_CINEMAS,
    CONF_CINEMA_ID,
    CONF_CINEMA_NAME,
    CONF_CITY_SLUG,
    CONF_DAYS_AHEAD,
    CONF_SCAN_INTERVAL,
    DEFAULT_DAYS_AHEAD,
    DEFAULT_SCAN_INTERVAL,
    DOMAIN,
)

_LOGGER = logging.getLogger(__name__)

type CineplexConfigEntry = ConfigEntry[CineplexCoordinator]


class CineplexCoordinator(DataUpdateCoordinator[list[dict[str, Any]]]):
    """Load the programme of one cinema."""

    config_entry: CineplexConfigEntry

    def __init__(self, hass: HomeAssistant, entry: CineplexConfigEntry) -> None:
        """Initialize the coordinator."""
        super().__init__(
            hass,
            _LOGGER,
            config_entry=entry,
            name=f"{DOMAIN}_{entry.data[CONF_CINEMA_ID]}",
            update_interval=timedelta(
                minutes=entry.options.get(CONF_SCAN_INTERVAL, DEFAULT_SCAN_INTERVAL)
            ),
        )
        self.client = CineplexClient(async_get_clientsession(hass))
        self.city_slug: str = entry.data[CONF_CITY_SLUG]
        self.cinema_id: str = entry.data[CONF_CINEMA_ID]
        self.cinema_name: str = entry.data[CONF_CINEMA_NAME]
        self.last_success: datetime | None = None

    async def _async_update_data(self) -> list[dict[str, Any]]:
        """Load and convert the programme page."""
        try:
            html = await self.client.get_program_page(self.city_slug)
            # The page is over 1 MB, so parse it outside the event loop.
            movies = await self.hass.async_add_executor_job(
                partial(
                    parse_program,
                    html,
                    self.city_slug,
                    now=dt_util.now(),
                    cinema_name=(
                        None if self.cinema_id == ALL_CINEMAS else self.cinema_name
                    ),
                    days_ahead=self.config_entry.options.get(
                        CONF_DAYS_AHEAD, DEFAULT_DAYS_AHEAD
                    ),
                )
            )
        except CineplexError as err:
            raise UpdateFailed(f"Cineplex: {err}") from err
        self.last_success = dt_util.now()
        return movies
