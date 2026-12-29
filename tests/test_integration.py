"""Tests inside Home Assistant."""

from datetime import timedelta

from homeassistant.config_entries import SOURCE_USER, ConfigEntryState
from homeassistant.data_entry_flow import FlowResultType
from homeassistant.helpers import device_registry as dr
from homeassistant.setup import async_setup_component
from pytest_homeassistant_custom_component.common import async_fire_time_changed

from .conftest import PROGRAM, make_page

PROGRAM_ID = "sensor.cineplex_amberg_programm"
NEXT_ID = "sensor.cineplex_amberg_nachste_vorstellung"


async def _setup(hass, freezer):
    freezer.move_to("2026-12-29T19:00:00+00:00")  # 20:00 in Berlin
    await hass.config.async_set_time_zone("Europe/Berlin")
    hass.config.language = "de"
    hass.config.internal_url = "http://192.168.1.5:8123"
    assert await async_setup_component(hass, "http", {})
    flow = await hass.config_entries.flow.async_init(
        "cineplex", context={"source": SOURCE_USER}
    )
    result = await hass.config_entries.flow.async_configure(
        flow["flow_id"], {"city_slug": "amberg"}
    )
    await hass.async_block_till_done()
    assert result["type"] is FlowResultType.CREATE_ENTRY
    path = f"/api/webhook/{result['result'].data['webhook_id']}"
    assert result["description_placeholders"]["url"] == f"http://192.168.1.5:8123{path}"
    return result["result"], path


async def test_import(hass, freezer, hass_client_no_auth) -> None:
    entry, path = await _setup(hass, freezer)
    client = await hass_client_no_auth()
    assert hass.states.get(PROGRAM_ID).state == "unknown"
    assert hass.states.get(PROGRAM_ID).attributes["movies"] == []

    device = dr.async_entries_for_config_entry(dr.async_get(hass), entry.entry_id)[0]
    assert device.configuration_url.endswith(path)

    page = await client.get(path)
    text = await page.text()
    assert page.status == 200 and "Cineplex Amberg" in text and "__CI" not in text

    answer = await client.post(path, data=make_page(PROGRAM).encode())
    assert await answer.json() == {"movies": 2, "shows": 3}
    await hass.async_block_till_done()
    program = hass.states.get(PROGRAM_ID)
    assert program.state == "2"
    assert program.attributes["cinema_name"] == "Cineplex Amberg"
    assert program.attributes["movies"][0]["show_count"] == 2
    assert (
        hass.states.get(NEXT_ID).attributes["next_show"] == "2026-12-29T21:00:00+01:00"
    )
    assert (
        hass.states.get("sensor.cineplex_amberg_letzter_import").state
        == "2026-12-29T19:00:00+00:00"
    )

    # Wrong pages are refused and keep the old programme.
    for body, error in (
        (make_page(PROGRAM, "ulm"), "wrong_city"),
        ("<html></html>", "no_data"),
    ):
        answer = await client.post(path, data=body.encode())
        assert answer.status == 400 and (await answer.json())["error"] == error
    assert hass.states.get(PROGRAM_ID).state == "2"

    # Shows that have begun disappear without a new import.
    freezer.tick(timedelta(minutes=66))
    async_fire_time_changed(hass)
    await hass.async_block_till_done(wait_background_tasks=True)
    assert hass.states.get(PROGRAM_ID).attributes["movies"][0]["show_count"] == 1
    assert (
        hass.states.get(NEXT_ID).attributes["next_show"] == "2026-12-30T17:00:00+01:00"
    )

    # The import survives a reload, and options are applied.
    flow = await hass.config_entries.options.async_init(entry.entry_id)
    await hass.config_entries.options.async_configure(
        flow["flow_id"], {"days_ahead": 7}
    )
    await hass.async_block_till_done()
    assert hass.states.get(PROGRAM_ID).state == "1"
    assert (await client.get(path)).status == 200

    assert await hass.config_entries.async_remove(entry.entry_id)


async def test_duplicate(hass, freezer) -> None:
    await _setup(hass, freezer)
    flow = await hass.config_entries.flow.async_init(
        "cineplex", context={"source": SOURCE_USER}
    )
    result = await hass.config_entries.flow.async_configure(
        flow["flow_id"], {"city_slug": "amberg"}
    )
    assert result["reason"] == "already_configured"


async def test_several_cinemas(hass) -> None:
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
