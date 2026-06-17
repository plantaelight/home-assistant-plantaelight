"""Application Credentials platform — Cognito Hosted UI as the OAuth2
authorization server, with a PKCE (public-client) implementation.

The PlantaeLight `home-assistant` Cognito client is **public** (no secret),
so the token exchange uses PKCE and must not send a client_secret. The
credential is pre-registered in __init__.async_setup, so the user never
configures it manually.
"""
from homeassistant.components.application_credentials import (
    AuthorizationServer,
    ClientCredential,
)
from homeassistant.core import HomeAssistant
from homeassistant.helpers import config_entry_oauth2_flow

from .const import OAUTH2_AUTHORIZE, OAUTH2_SCOPES, OAUTH2_TOKEN


async def async_get_authorization_server(hass: HomeAssistant) -> AuthorizationServer:
    return AuthorizationServer(
        authorize_url=OAUTH2_AUTHORIZE,
        token_url=OAUTH2_TOKEN,
    )


async def async_get_auth_implementation(
    hass: HomeAssistant, auth_domain: str, credential: ClientCredential
) -> config_entry_oauth2_flow.AbstractOAuth2Implementation:
    return PlantaeLightPkceImplementation(hass, auth_domain, credential)


class PlantaeLightPkceImplementation(
    config_entry_oauth2_flow.LocalOAuth2ImplementationWithPkce
):
    """Cognito public-client PKCE flow (no client secret)."""

    def __init__(
        self, hass: HomeAssistant, auth_domain: str, credential: ClientCredential
    ) -> None:
        super().__init__(
            hass,
            auth_domain,
            credential.client_id,
            OAUTH2_AUTHORIZE,
            OAUTH2_TOKEN,
            client_secret=credential.client_secret or "",
        )

    @property
    def extra_authorize_data(self) -> dict:
        # `openid` is required for Cognito to return an id_token.
        return {"scope": " ".join(OAUTH2_SCOPES)}
