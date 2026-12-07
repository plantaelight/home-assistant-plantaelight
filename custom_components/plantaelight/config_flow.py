"""OAuth2 config flow for PlantaeLight (Cognito Hosted UI)."""
from __future__ import annotations

import logging
from typing import Any

from homeassistant.helpers import config_entry_oauth2_flow

from .const import DOMAIN
from .oauth import async_register_implementation

_LOGGER = logging.getLogger(__name__)


class PlantaeLightOAuth2FlowHandler(
    config_entry_oauth2_flow.AbstractOAuth2FlowHandler, domain=DOMAIN
):
    """Config flow to handle PlantaeLight OAuth2 authentication.

    Scope + PKCE are supplied by the built-in implementation
    (oauth.PlantaeLightPkceImplementation), registered here because
    async_setup has not run yet when the first flow starts."""

    DOMAIN = DOMAIN

    @property
    def logger(self) -> logging.Logger:
        return _LOGGER

    async def async_step_user(
        self, user_input: dict[str, Any] | None = None
    ) -> config_entry_oauth2_flow.FlowResult:
        async_register_implementation(self.hass)
        return await super().async_step_user(user_input)

    async def async_oauth_create_entry(self, data: dict[str, Any]) -> Any:
        """Single account per HA install — guard against duplicates."""
        await self.async_set_unique_id(DOMAIN)
        self._abort_if_unique_id_configured()
        return self.async_create_entry(title="PlantaeLight", data=data)

    async def async_step_reauth(
        self, entry_data: dict[str, Any]
    ) -> config_entry_oauth2_flow.FlowResult:
        return await self.async_step_reauth_confirm()

    async def async_step_reauth_confirm(
        self, user_input: dict[str, Any] | None = None
    ) -> config_entry_oauth2_flow.FlowResult:
        if user_input is None:
            return self.async_show_form(step_id="reauth_confirm")
        return await self.async_step_user()
