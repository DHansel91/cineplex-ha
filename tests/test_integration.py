"""Tests inside Home Assistant."""

from datetime import timedelta

from pytest_homeassistant_custom_component.common import async_fire_time_changed

from homeassistant.config_entries import SOURCE_USER, ConfigEntryState
from homeassistant.data_entry_flow import FlowResultType


async def _setup(hass, freezer):
    freezer.move_to("2026-12-29T19:00:00+00:00")  # 20:00 in Berlin
    await hass.config.async_set_time_zone("Europe/Berlin")
    hass.config.language = "de"
    flow = await hass.config_entries.flow.async_init(
        "cineplex", context={"source": SOURCE_USER}
    )
    assert flow["step_id"] == "user"
    result = await hass.config_entries.flow.async_configure(
        flow["flow_id"], {"city_slug": "amberg"}
    )
    await hass.async_block_till_done()
    assert result["type"] is FlowResultType.CREATE_ENTRY
    return result["result"]


async def test_sensors(hass, pages, freezer) -> None:
    entry = await _setup(hass, freezer)
    program = hass.states.get("sensor.cineplex_amberg_programm")
    assert program.state == "2"
    assert program.attributes["cinema_name"] == "Cineplex Amberg"
    assert program.attributes["movies"][0]["title"] == "Testfilm"
    following = hass.states.get("sensor.cineplex_amberg_nachste_vorstellung")
    assert following.attributes["next_show"] == "2026-12-29T21:00:00+01:00"

    freezer.tick(timedelta(minutes=61))
    async_fire_time_changed(hass)
    await hass.async_block_till_done(wait_background_tasks=True)
    following = hass.states.get("sensor.cineplex_amberg_nachste_vorstellung")
    assert following.attributes["next_show"] == "2026-12-30T17:00:00+01:00"
    assert await hass.config_entries.async_unload(entry.entry_id)


async def test_options_and_duplicate(hass, pages, freezer) -> None:
    entry = await _setup(hass, freezer)
    flow = await hass.config_entries.options.async_init(entry.entry_id)
    await hass.config_entries.options.async_configure(
        flow["flow_id"], {"scan_interval": 120, "days_ahead": 7}
    )
    await hass.async_block_till_done()
    assert hass.states.get("sensor.cineplex_amberg_programm").state == "1"
    assert entry.runtime_data.update_interval == timedelta(minutes=120)

    flow = await hass.config_entries.flow.async_init(
        "cineplex", context={"source": SOURCE_USER}
    )
    result = await hass.config_entries.flow.async_configure(
        flow["flow_id"], {"city_slug": "amberg"}
    )
    assert result["reason"] == "already_configured"


async def test_several_cinemas(hass, pages) -> None:
    flow = await hass.config_entries.flow.async_init(
        "cineplex", context={"source": SOURCE_USER}
    )
    flow = await hass.config_entries.flow.async_configure(
        flow["flow_id"], {"city_slug": "muenster"}
    )
    assert flow["step_id"] == "cinema"
    result = await hass.config_entries.flow.async_configure(
        flow["flow_id"], {"cinema_id": "all"}
    )
    await hass.async_block_till_done()
    assert result["title"] == "Cineplex Münster (alle Kinos)"
    assert result["result"].state is ConfigEntryState.LOADED


async def test_blocked(hass, aioclient_mock) -> None:
    aioclient_mock.get("https://www.cineplex.de/", status=403)
    result = await hass.config_entries.flow.async_init(
        "cineplex", context={"source": SOURCE_USER}
    )
    assert result["reason"] == "cannot_connect"


async def test_failed_update_keeps_retrying(hass, pages, freezer) -> None:
    await _setup(hass, freezer)
    pages.clear_requests()
    pages.get("https://www.cineplex.de/amberg/programm", text="<html></html>")
    freezer.tick(timedelta(minutes=61))
    async_fire_time_changed(hass)
    await hass.async_block_till_done(wait_background_tasks=True)
    assert hass.states.get("sensor.cineplex_amberg_programm").state == "unavailable"
