"""The PlantaeLight integration."""
from __future__ import annotations

from homeassistant.config_entries import ConfigEntry
from homeassistant.const import Platform
from homeassistant.core import HomeAssistant
from homeassistant.helpers import (
    aiohttp_client,
    config_entry_oauth2_flow,
)
from homeassistant.helpers import config_validation as cv
from homeassistant.helpers.typing import ConfigType

from .api import PlantaeLightApiClient
from .const import DOMAIN
from .coordinator import PlantaeLightCoordinator
from .oauth import async_register_implementation

PLATFORMS: list[Platform] = [Platform.LIGHT, Platform.NUMBER, Platform.SELECT]

CONFIG_SCHEMA = cv.config_entry_only_config_schema(DOMAIN)

type PlantaeLightConfigEntry = ConfigEntry[PlantaeLightCoordinator]


async def async_setup(hass: HomeAssistant, config: ConfigType) -> bool:
    """Register the built-in public OAuth client (PKCE, no secret)."""
    async_register_implementation(hass)
    return True


async def async_setup_entry(
    hass: HomeAssistant, entry: PlantaeLightConfigEntry
) -> bool:
    """Set up PlantaeLight from a config entry."""
    async_register_implementation(hass)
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
