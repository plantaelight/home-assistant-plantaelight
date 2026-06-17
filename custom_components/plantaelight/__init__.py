"""The PlantaeLight integration."""
from __future__ import annotations

from homeassistant.components.application_credentials import (
    ClientCredential,
    async_import_client_credential,
)
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import Platform
from homeassistant.core import HomeAssistant
from homeassistant.helpers import (
    aiohttp_client,
    config_entry_oauth2_flow,
)
from homeassistant.helpers.typing import ConfigType

from .api import PlantaeLightApiClient
from .const import DOMAIN, OAUTH2_CLIENT_ID
from .coordinator import PlantaeLightCoordinator

PLATFORMS: list[Platform] = [Platform.LIGHT, Platform.SELECT]

type PlantaeLightConfigEntry = ConfigEntry[PlantaeLightCoordinator]


async def async_setup(hass: HomeAssistant, config: ConfigType) -> bool:
    """Pre-register the built-in public OAuth client so the user doesn't have
    to enter Application Credentials. Public client → empty secret (PKCE)."""
    await async_import_client_credential(
        hass,
        DOMAIN,
        ClientCredential(OAUTH2_CLIENT_ID, ""),
        "plantaelight",
    )
    return True


async def async_setup_entry(
    hass: HomeAssistant, entry: PlantaeLightConfigEntry
) -> bool:
    """Set up PlantaeLight from a config entry."""
    impl = await config_entry_oauth2_flow.async_get_config_entry_implementation(
        hass, entry
    )
    oauth_session = config_entry_oauth2_flow.OAuth2Session(hass, entry, impl)
    client = PlantaeLightApiClient(
        aiohttp_client.async_get_clientsession(hass), oauth_session
    )

    coordinator = PlantaeLightCoordinator(hass, entry, client)
    await coordinator.async_config_entry_first_refresh()

    entry.runtime_data = coordinator
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    return True


async def async_unload_entry(
    hass: HomeAssistant, entry: PlantaeLightConfigEntry
) -> bool:
    """Unload a config entry."""
    return await hass.config_entries.async_unload_platforms(entry, PLATFORMS)
