"""Sensors for Cineplex.

State and attributes match the Kinoheld integration, so the kinoheld-card can
use the programme sensor directly.
"""

from __future__ import annotations

from datetime import datetime, timedelta
from typing import Any

from homeassistant.components.sensor import SensorDeviceClass, SensorEntity
from homeassistant.const import CONF_WEBHOOK_ID, EntityCategory
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers.device_registry import DeviceEntryType, DeviceInfo
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.event import async_track_time_interval
from homeassistant.helpers.update_coordinator import CoordinatorEntity
from homeassistant.util import dt as dt_util

from .const import DOMAIN
from .coordinator import CineplexConfigEntry, CineplexCoordinator
from .import_page import import_page_url


async def async_setup_entry(
    hass: HomeAssistant,
    entry: CineplexConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up the sensors."""
    coordinator = entry.runtime_data
    async_add_entities(
        [
            CineplexProgramSensor(coordinator),
            CineplexNextShowSensor(coordinator),
            CineplexLastImportSensor(coordinator),
        ]
    )


class CineplexSensor(CoordinatorEntity[CineplexCoordinator], SensorEntity):
    """Base class."""

    _attr_has_entity_name = True

    def __init__(self, coordinator: CineplexCoordinator, key: str) -> None:
        """Initialize the sensor."""
        super().__init__(coordinator)
        unique = f"{coordinator.city_slug}_{coordinator.cinema_id}"
        self._attr_translation_key = key
        self._attr_unique_id = f"{unique}_{key}"
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, unique)},
            name=coordinator.cinema_name,
            manufacturer="Cineplex",
            model="Kino",
            entry_type=DeviceEntryType.SERVICE,
            # "Visit" on the device page opens the page with the bookmark.
            configuration_url=import_page_url(
                coordinator.hass, coordinator.config_entry.data[CONF_WEBHOOK_ID]
            ),
        )


class CineplexProgramSensor(CineplexSensor):
    """Number of movies, with the full programme as attribute."""

    _attr_icon = "mdi:movie-open"
    _attr_native_unit_of_measurement = "Filme"
    # The programme is far above the recorder limit of 16 KB per state.
    _unrecorded_attributes = frozenset({"movies"})

    def __init__(self, coordinator: CineplexCoordinator) -> None:
        """Initialize the sensor."""
        super().__init__(coordinator, "program")

    @property
    def native_value(self) -> int | None:
        """Return the number of movies, unknown before the first import."""
        if self.coordinator.last_import is None:
            return None
        return len(self.coordinator.data)

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        """Return the programme in Kinoheld format."""
        updated = self.coordinator.last_import
        return {
            "cinema_name": self.coordinator.cinema_name,
            "cinema_id": self.coordinator.cinema_id,
            "movie_count": len(self.coordinator.data),
            "movies": self.coordinator.data,
            "last_updated": updated.isoformat() if updated else None,
        }


class CineplexNextShowSensor(CineplexSensor):
    """The next show that has not begun yet."""

    _attr_icon = "mdi:movie-play"

    def __init__(self, coordinator: CineplexCoordinator) -> None:
        """Initialize the sensor."""
        super().__init__(coordinator, "next_show")

    async def async_added_to_hass(self) -> None:
        """Move on to the next show as soon as one has begun."""
        await super().async_added_to_hass()

        @callback
        def _refresh(_now: datetime) -> None:
            self.async_write_ha_state()

        self.async_on_remove(
            async_track_time_interval(self.hass, _refresh, timedelta(minutes=1))
        )

    def _next(self) -> tuple[dict[str, Any], dict[str, Any]] | None:
        now = dt_util.now()
        upcoming = [
            (datetime.fromisoformat(show["beginning"]), index, movie, show)
            for index, movie in enumerate(self.coordinator.data)
            for show in movie["shows"]
            if datetime.fromisoformat(show["beginning"]) > now
        ]
        if not upcoming:
            return None
        _, _, movie, show = min(upcoming, key=lambda item: item[:2])
        return movie, show

    @property
    def native_value(self) -> str | None:
        """Return the title of the movie."""
        return item[0]["title"][:255] if (item := self._next()) else None

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        """Return details of the show."""
        if not (item := self._next()):
            return {}
        movie, show = item
        return {
            "title": movie["title"],
            "next_show": show["beginning"],
            "duration": movie["duration"],
            "genres": movie["genres"],
            "url": movie["url"],
            "poster_url": movie["poster_url"],
            "show_count": movie["show_count"],
            "auditorium": show["auditorium"],
            "ticket_url": show["url"],
        }


class CineplexLastImportSensor(CineplexSensor):
    """Time of the last import, useful for a reminder."""

    _attr_icon = "mdi:bookmark-check"
    _attr_device_class = SensorDeviceClass.TIMESTAMP
    _attr_entity_category = EntityCategory.DIAGNOSTIC

    def __init__(self, coordinator: CineplexCoordinator) -> None:
        """Initialize the sensor."""
        super().__init__(coordinator, "last_import")

    @property
    def native_value(self) -> datetime | None:
        """Return the time of the last import."""
        return self.coordinator.last_import
