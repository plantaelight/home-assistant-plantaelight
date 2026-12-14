"""Config flow: first sign-in and reauth."""
from __future__ import annotations

from unittest.mock import patch

import pytest
from homeassistant import config_entries
from homeassistant.core import HomeAssistant
from homeassistant.data_entry_flow import FlowResultType
from homeassistant.helpers import config_entry_oauth2_flow

from custom_components.plantaelight.const import DOMAIN, OAUTH2_TOKEN

REDIRECT = "https://example.com/auth/external/callback"


async def _sign_in(hass, flow_id, hass_client_no_auth, aioclient_mock, token):
    state = config_entry_oauth2_flow._encode_jwt(
        hass, {"flow_id": flow_id, "redirect_uri": REDIRECT}
    )
    client = await hass_client_no_auth()
    resp = await client.get(f"/auth/external/callback?code=abcd&state={state}")
    assert resp.status == 200
    aioclient_mock.post(OAUTH2_TOKEN, json=token)
    with patch(
        "custom_components.plantaelight.async_setup_entry", return_value=True
    ):
        return await hass.config_entries.flow.async_configure(flow_id)


@pytest.mark.usefixtures("current_request_with_host")
async def test_full_flow(hass: HomeAssistant, hass_client_no_auth, aioclient_mock):
    result = await hass.config_entries.flow.async_init(
        DOMAIN, context={"source": config_entries.SOURCE_USER}
    )
    assert result["type"] is FlowResultType.EXTERNAL_STEP
    assert "code_challenge" in result["url"]

    result = await _sign_in(
        hass, result["flow_id"], hass_client_no_auth, aioclient_mock,
        {"access_token": "a", "id_token": "i", "refresh_token": "r",
         "expires_in": 3600, "token_type": "Bearer"},
    )
    assert result["type"] is FlowResultType.CREATE_ENTRY
    assert result["result"].unique_id == DOMAIN
    assert result["data"]["token"]["id_token"] == "i"


@pytest.mark.usefixtures("current_request_with_host")
async def test_second_entry_aborts(
    hass: HomeAssistant, hass_client_no_auth, aioclient_mock, config_entry
):
    config_entry.add_to_hass(hass)
    result = await hass.config_entries.flow.async_init(
        DOMAIN, context={"source": config_entries.SOURCE_USER}
    )
    result = await _sign_in(
        hass, result["flow_id"], hass_client_no_auth, aioclient_mock,
        {"access_token": "a", "id_token": "i", "refresh_token": "r",
         "expires_in": 3600, "token_type": "Bearer"},
    )
    assert result["type"] is FlowResultType.ABORT
    assert result["reason"] == "already_configured"


@pytest.mark.usefixtures("current_request_with_host")
async def test_reauth_updates_entry(
    hass: HomeAssistant, hass_client_no_auth, aioclient_mock, config_entry
):
    config_entry.add_to_hass(hass)
    result = await config_entry.start_reauth_flow(hass)
    assert result["type"] is FlowResultType.FORM
    assert result["step_id"] == "reauth_confirm"

    result = await hass.config_entries.flow.async_configure(result["flow_id"], {})
    assert result["type"] is FlowResultType.EXTERNAL_STEP

    result = await _sign_in(
        hass, result["flow_id"], hass_client_no_auth, aioclient_mock,
        {"access_token": "new-a", "id_token": "new-i", "refresh_token": "new-r",
         "expires_in": 3600, "token_type": "Bearer"},
    )
    assert result["type"] is FlowResultType.ABORT
    assert result["reason"] == "reauth_successful"
    assert config_entry.data["token"]["id_token"] == "new-i"
    assert config_entry.data["token"]["refresh_token"] == "new-r"
    assert len(hass.config_entries.async_entries(DOMAIN)) == 1
