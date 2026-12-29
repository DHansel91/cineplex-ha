"""Local page and endpoint for the import from the browser."""

from __future__ import annotations

import json
import logging
from functools import partial
from html import escape
from pathlib import Path

from aiohttp import web
from homeassistant.components import webhook
from homeassistant.const import CONF_WEBHOOK_ID
from homeassistant.core import HomeAssistant
from homeassistant.helpers.network import NoURLAvailableError, get_url

from .api import CineplexParseError, CineplexWrongCityError
from .const import DOMAIN, MAX_PAGE_SIZE
from .coordinator import CineplexConfigEntry

_LOGGER = logging.getLogger(__name__)
_PAGE = Path(__file__).parent / "import.html"


def import_page_url(hass: HomeAssistant, webhook_id: str) -> str:
    """Return the address of the import page in the home network."""
    path = webhook.async_generate_path(webhook_id)
    try:
        return f"{get_url(hass, allow_external=False, allow_cloud=False)}{path}"
    except NoURLAvailableError:
        return f"http://homeassistant.local:8123{path}"


async def async_register(hass: HomeAssistant, entry: CineplexConfigEntry) -> None:
    """Make the import page of an entry available."""
    template = await hass.async_add_executor_job(partial(_PAGE.read_text, "utf-8"))
    coordinator = entry.runtime_data
    page = template.replace("__CINEMA__", escape(coordinator.cinema_name)).replace(
        "__CITY__", json.dumps(coordinator.city_slug)
    )

    async def _handle(
        hass: HomeAssistant, webhook_id: str, request: web.Request
    ) -> web.Response:
        if request.method != "POST":
            return web.Response(
                text=page,
                content_type="text/html",
                headers={"Cache-Control": "no-store"},
            )

        body = bytearray()
        async for chunk in request.content.iter_chunked(65536):
            body += chunk
            if len(body) > MAX_PAGE_SIZE:
                return web.json_response({"error": "too_large"}, status=413)
        try:
            movies, shows = await coordinator.async_import(
                body.decode("utf-8", "replace")
            )
        except CineplexWrongCityError as err:
            return web.json_response(
                {"error": "wrong_city", "city": str(err)}, status=400
            )
        except CineplexParseError as err:
            _LOGGER.warning("Import of %s failed: %s", coordinator.cinema_name, err)
            return web.json_response({"error": "no_data"}, status=400)
        return web.json_response({"movies": movies, "shows": shows})

    webhook.async_register(
        hass,
        DOMAIN,
        f"Cineplex-Import {coordinator.cinema_name}",
        entry.data[CONF_WEBHOOK_ID],
        _handle,
        local_only=True,
        allowed_methods=["GET", "POST"],
    )
