"""Config flow for Cineplex."""

from __future__ import annotations

from typing import Any

import voluptuous as vol
from homeassistant.components import webhook
from homeassistant.config_entries import ConfigFlow, ConfigFlowResult, OptionsFlow
from homeassistant.const import CONF_WEBHOOK_ID
from homeassistant.core import callback
from homeassistant.helpers.selector import (
    NumberSelector,
    NumberSelectorConfig,
    NumberSelectorMode,
    SelectOptionDict,
    SelectSelector,
    SelectSelectorConfig,
    SelectSelectorMode,
)

from .cinemas import CITIES
from .const import (
    ALL_CINEMAS,
    CONF_CINEMA_ID,
    CONF_CINEMA_NAME,
    CONF_CITY_NAME,
    CONF_CITY_SLUG,
    CONF_DAYS_AHEAD,
    DEFAULT_DAYS_AHEAD,
    DOMAIN,
    MAX_DAYS_AHEAD,
)
from .coordinator import CineplexConfigEntry
from .import_page import import_page_url


def _dropdown(options: dict[str, str]) -> SelectSelector:
    return SelectSelector(
        SelectSelectorConfig(
            options=[
                SelectOptionDict(value=value, label=label)
                for value, label in options.items()
            ],
            mode=SelectSelectorMode.DROPDOWN,
        )
    )


class CineplexConfigFlow(ConfigFlow, domain=DOMAIN):
    """Pick a city, then a cinema if the city has several."""

    VERSION = 1

    def __init__(self) -> None:
        """Initialize the flow."""
        self._city_slug = ""

    @staticmethod
    @callback
    def async_get_options_flow(config_entry: CineplexConfigEntry) -> OptionsFlow:
        """Return the options flow."""
        return CineplexOptionsFlow()

    async def async_step_user(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Pick the city."""
        if user_input is not None:
            self._city_slug = user_input[CONF_CITY_SLUG]
            cinemas = CITIES[self._city_slug][1]
            if len(cinemas) == 1:
                return await self._async_create(*next(iter(cinemas.items())))
            return await self.async_step_cinema()

        return self.async_show_form(
            step_id="user",
            data_schema=vol.Schema(
                {
                    vol.Required(CONF_CITY_SLUG): _dropdown(
                        {slug: city[0] for slug, city in CITIES.items()}
                    )
                }
            ),
        )

    async def async_step_cinema(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Pick the cinema."""
        city_name, cinemas = CITIES[self._city_slug]

        if user_input is not None:
            cinema_id = user_input[CONF_CINEMA_ID]
            return await self._async_create(
                cinema_id,
                cinemas.get(cinema_id, f"Cineplex {city_name} (alle Kinos)"),
            )

        return self.async_show_form(
            step_id="cinema",
            data_schema=vol.Schema(
                {
                    vol.Required(CONF_CINEMA_ID): _dropdown(
                        {**cinemas, ALL_CINEMAS: f"Alle Kinos in {city_name}"}
                    )
                }
            ),
            description_placeholders={"city": city_name},
        )

    async def _async_create(self, cinema_id: str, name: str) -> ConfigFlowResult:
        await self.async_set_unique_id(f"{self._city_slug}_{cinema_id}")
        self._abort_if_unique_id_configured()
        webhook_id = webhook.async_generate_id()
        return self.async_create_entry(
            title=name,
            data={
                CONF_CITY_SLUG: self._city_slug,
                CONF_CITY_NAME: CITIES[self._city_slug][0],
                CONF_CINEMA_ID: cinema_id,
                CONF_CINEMA_NAME: name,
                CONF_WEBHOOK_ID: webhook_id,
            },
            description="bookmark",
            description_placeholders={"url": import_page_url(self.hass, webhook_id)},
        )


class CineplexOptionsFlow(OptionsFlow):
    """Change the range."""

    async def async_step_init(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Show the options."""
        if user_input is not None:
            return self.async_create_entry(data=user_input)

        return self.async_show_form(
            step_id="init",
            data_schema=vol.Schema(
                {
                    vol.Required(
                        CONF_DAYS_AHEAD,
                        default=self.config_entry.options.get(
                            CONF_DAYS_AHEAD, DEFAULT_DAYS_AHEAD
                        ),
                    ): vol.All(
                        NumberSelector(
                            NumberSelectorConfig(
                                min=0,
                                max=MAX_DAYS_AHEAD,
                                step=1,
                                mode=NumberSelectorMode.BOX,
                                unit_of_measurement="d",
                            )
                        ),
                        vol.Coerce(int),
                    )
                }
            ),
        )
