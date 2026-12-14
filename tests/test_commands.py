"""Entity commands: failures become HomeAssistantError, auth errors start reauth."""
from __future__ import annotations

import aiohttp
import pytest
from homeassistant.components.light import DOMAIN as LIGHT_DOMAIN
from homeassistant.components.number import DOMAIN as NUMBER_DOMAIN
from homeassistant.components.select import DOMAIN as SELECT_DOMAIN
from homeassistant.config_entries import SOURCE_REAUTH, ConfigEntryState
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import HomeAssistantError

from custom_components.plantaelight.const import API_BASE, DOMAIN

from .conftest import DEVICE_ID

COMMAND_URL = f"{API_BASE}/integrations/v1/devices/{DEVICE_ID}/command"

CALLS = [
    (LIGHT_DOMAIN, "turn_on", "light.grow_panel", {}),
    (LIGHT_DOMAIN, "turn_on", "light.grow_panel", {"brightness": 128}),
    (LIGHT_DOMAIN, "turn_off", "light.grow_panel", {}),
    (NUMBER_DOMAIN, "set_value", "number.grow_panel_brightness", {"value": 30}),
    (NUMBER_DOMAIN, "set_value", "number.grow_panel_deep_blue", {"value": 30}),
    (SELECT_DOMAIN, "select_option", "select.grow_panel_recipe", {"option": "Basil"}),
]


async def _setup(hass, config_entry):
    config_entry.add_to_hass(hass)
    assert await hass.config_entries.async_setup(config_entry.entry_id)
    await hass.async_block_till_done()
    assert config_entry.state is ConfigEntryState.LOADED


@pytest.mark.parametrize(("domain", "service", "entity_id", "data"), CALLS)
async def test_command_ok(
    hass: HomeAssistant, mock_api, config_entry, domain, service, entity_id, data
):
    await _setup(hass, config_entry)
    mock_api.post(COMMAND_URL, json={"reachable": True, "power": "on"})
    await hass.services.async_call(
        domain, service, {"entity_id": entity_id, **data}, blocking=True
    )
    assert any(str(c[1]) == COMMAND_URL for c in mock_api.mock_calls)


@pytest.mark.parametrize(
    "failure",
    [
        {"status": 500},
        {"exc": aiohttp.ClientConnectionError("boom")},
        {"exc": TimeoutError()},
    ],
    ids=["http_500", "connection_error", "timeout"],
)
@pytest.mark.parametrize(("domain", "service", "entity_id", "data"), CALLS)
async def test_command_failure(
    hass: HomeAssistant, mock_api, config_entry, failure,
    domain, service, entity_id, data,
):
    await _setup(hass, config_entry)
    mock_api.post(COMMAND_URL, **failure)
    with pytest.raises(HomeAssistantError) as exc:
        await hass.services.async_call(
            domain, service, {"entity_id": entity_id, **data}, blocking=True
        )
    assert exc.value.translation_domain == DOMAIN
    assert exc.value.translation_key == "command_failed"
    assert not hass.config_entries.flow.async_progress_by_handler(DOMAIN)


@pytest.mark.parametrize(("domain", "service", "entity_id", "data"), CALLS)
async def test_command_auth_failure_starts_reauth(
    hass: HomeAssistant, mock_api, config_entry, domain, service, entity_id, data
):
    await _setup(hass, config_entry)
    mock_api.post(COMMAND_URL, status=401)
    with pytest.raises(HomeAssistantError) as exc:
        await hass.services.async_call(
            domain, service, {"entity_id": entity_id, **data}, blocking=True
        )
    assert exc.value.translation_key == "auth_failed"
    await hass.async_block_till_done()
    flows = hass.config_entries.flow.async_progress_by_handler(DOMAIN)
    assert len(flows) == 1
    assert flows[0]["context"]["source"] == SOURCE_REAUTH


async def test_poll_auth_failure_starts_reauth(
    hass: HomeAssistant, aioclient_mock, config_entry
):
    aioclient_mock.get(f"{API_BASE}/integrations/v1/meta", status=401)
    aioclient_mock.get(f"{API_BASE}/integrations/v1/devices", status=401)
    config_entry.add_to_hass(hass)
    await hass.config_entries.async_setup(config_entry.entry_id)
    await hass.async_block_till_done()
    assert config_entry.state is ConfigEntryState.SETUP_ERROR
    flows = hass.config_entries.flow.async_progress_by_handler(DOMAIN)
    assert [f["context"]["source"] for f in flows] == [SOURCE_REAUTH]
