"""Config flow for Cineplex."""

from __future__ import annotations

import logging
from typing import Any

import voluptuous as vol

from homeassistant.config_entries import ConfigFlow, ConfigFlowResult, OptionsFlow
from homeassistant.core import callback
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.selector import (
    NumberSelector,
    NumberSelectorConfig,
    NumberSelectorMode,
    SelectOptionDict,
    SelectSelector,
    SelectSelectorConfig,
    SelectSelectorMode,
)

from .api import (
    CineplexClient,
    CineplexConnectionError,
    CineplexParseError,
    parse_cities,
)
from .const import (
    ALL_CINEMAS,
    CONF_CINEMA_ID,
    CONF_CINEMA_NAME,
    CONF_CITY_NAME,
    CONF_CITY_SLUG,
    CONF_DAYS_AHEAD,
    CONF_SCAN_INTERVAL,
    DEFAULT_DAYS_AHEAD,
    DEFAULT_SCAN_INTERVAL,
    DOMAIN,
    MAX_DAYS_AHEAD,
    MAX_SCAN_INTERVAL,
    MIN_SCAN_INTERVAL,
)
from .coordinator import CineplexConfigEntry

_LOGGER = logging.getLogger(__name__)


def _dropdown(options: list[tuple[str, str]]) -> SelectSelector:
    return SelectSelector(
        SelectSelectorConfig(
            options=[SelectOptionDict(value=v, label=label) for v, label in options],
            mode=SelectSelectorMode.DROPDOWN,
        )
    )


def _number(minimum: int, maximum: int, unit: str) -> vol.All:
    return vol.All(
        NumberSelector(
            NumberSelectorConfig(
                min=minimum,
                max=maximum,
                step=1,
                mode=NumberSelectorMode.BOX,
                unit_of_measurement=unit,
            )
        ),
        vol.Coerce(int),
    )


class CineplexConfigFlow(ConfigFlow, domain=DOMAIN):
    """Pick a city, then a cinema if the city has several."""

    VERSION = 1

    def __init__(self) -> None:
        """Initialize the flow."""
        self._cities: dict[str, dict[str, Any]] = {}
        self._city: dict[str, Any] = {}

    @staticmethod
    @callback
    def async_get_options_flow(config_entry: CineplexConfigEntry) -> OptionsFlow:
        """Return the options flow."""
        return CineplexOptionsFlow()

    async def async_step_user(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Pick the city."""
        if not self._cities:
            client = CineplexClient(async_get_clientsession(self.hass))
            try:
                html = await client.get_cities_page()
                cities = await self.hass.async_add_executor_job(parse_cities, html)
            except CineplexConnectionError as err:
                _LOGGER.warning("Cineplex not reachable: %s", err)
                return self.async_abort(reason="cannot_connect")
            except CineplexParseError as err:
                _LOGGER.warning("Cineplex page has an unknown format: %s", err)
                return self.async_abort(reason="invalid_data")
            self._cities = {city["slug"]: city for city in cities if city["cinemas"]}
            if not self._cities:
                return self.async_abort(reason="invalid_data")

        if user_input is not None:
            self._city = self._cities[user_input[CONF_CITY_SLUG]]
            if len(self._city["cinemas"]) == 1:
                cinema = self._city["cinemas"][0]
                return await self._async_create(cinema["id"], cinema["name"])
            return await self.async_step_cinema()

        return self.async_show_form(
            step_id="user",
            data_schema=vol.Schema(
                {
                    vol.Required(CONF_CITY_SLUG): _dropdown(
                        [(c["slug"], c["name"]) for c in self._cities.values()]
                    )
                }
            ),
        )

    async def async_step_cinema(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Pick the cinema."""
        options = [(c["id"], c["name"]) for c in self._city["cinemas"]]
        options.append((ALL_CINEMAS, f"Alle Kinos in {self._city['name']}"))

        if user_input is not None:
            cinema_id = user_input[CONF_CINEMA_ID]
            name = (
                f"Cineplex {self._city['name']} (alle Kinos)"
                if cinema_id == ALL_CINEMAS
                else dict(options)[cinema_id]
            )
            return await self._async_create(cinema_id, name)

        return self.async_show_form(
            step_id="cinema",
            data_schema=vol.Schema({vol.Required(CONF_CINEMA_ID): _dropdown(options)}),
            description_placeholders={"city": self._city["name"]},
        )

    async def _async_create(self, cinema_id: str, name: str) -> ConfigFlowResult:
        await self.async_set_unique_id(f"{self._city['slug']}_{cinema_id}")
        self._abort_if_unique_id_configured()
        return self.async_create_entry(
            title=name,
            data={
                CONF_CITY_SLUG: self._city["slug"],
                CONF_CITY_NAME: self._city["name"],
                CONF_CINEMA_ID: cinema_id,
                CONF_CINEMA_NAME: name,
            },
        )


class CineplexOptionsFlow(OptionsFlow):
    """Change interval and range."""

    async def async_step_init(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Show the options."""
        if user_input is not None:
            return self.async_create_entry(data=user_input)

        options = self.config_entry.options
        return self.async_show_form(
            step_id="init",
            data_schema=vol.Schema(
                {
                    vol.Required(
                        CONF_SCAN_INTERVAL,
                        default=options.get(CONF_SCAN_INTERVAL, DEFAULT_SCAN_INTERVAL),
                    ): _number(MIN_SCAN_INTERVAL, MAX_SCAN_INTERVAL, "min"),
                    vol.Required(
                        CONF_DAYS_AHEAD,
                        default=options.get(CONF_DAYS_AHEAD, DEFAULT_DAYS_AHEAD),
                    ): _number(0, MAX_DAYS_AHEAD, "d"),
                }
            ),
        )
