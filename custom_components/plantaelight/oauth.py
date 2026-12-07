"""Built-in OAuth2 implementation: Cognito Hosted UI with PKCE.

The PlantaeLight `home-assistant` Cognito client is **public** (no secret),
so the token exchange uses PKCE and sends no client_secret. The
implementation is registered directly with Home Assistant's OAuth2 helper,
so the user never sees the Application Credentials dialog.
"""
from __future__ import annotations

from homeassistant.core import HomeAssistant
from homeassistant.helpers import config_entry_oauth2_flow

from .const import (
    DOMAIN,
    OAUTH2_AUTHORIZE,
    OAUTH2_CLIENT_ID,
    OAUTH2_SCOPES,
    OAUTH2_TOKEN,
)


class PlantaeLightPkceImplementation(
    config_entry_oauth2_flow.LocalOAuth2ImplementationWithPkce
):
    """Cognito public-client PKCE flow (no client secret)."""

    def __init__(self, hass: HomeAssistant) -> None:
        super().__init__(
            hass,
            DOMAIN,
            OAUTH2_CLIENT_ID,
            OAUTH2_AUTHORIZE,
            OAUTH2_TOKEN,
        )

    @property
    def name(self) -> str:
        return "PlantaeLight"

    @property
    def extra_authorize_data(self) -> dict:
        # `openid` is required for Cognito to return an id_token.
        return {**super().extra_authorize_data, "scope": " ".join(OAUTH2_SCOPES)}


def async_register_implementation(hass: HomeAssistant) -> None:
    """Register a fresh implementation (and with it a fresh PKCE verifier)."""
    config_entry_oauth2_flow.async_register_implementation(
        hass, DOMAIN, PlantaeLightPkceImplementation(hass)
    )
