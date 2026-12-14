"""DataUpdateCoordinator polling the PlantaeLight cloud API."""
from __future__ import annotations

import logging
from datetime import timedelta

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import ConfigEntryAuthFailed
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed

from .api import PlantaeLightApiClient, PlantaeLightApiError, PlantaeLightAuthError
from .const import DEFAULT_POLL_INTERVAL, DOMAIN, MIN_POLL_INTERVAL

_LOGGER = logging.getLogger(__name__)


class PlantaeLightCoordinator(DataUpdateCoordinator[dict[str, dict]]):
    """Polls /integrations/v1/devices (+ per-device state) into a
    ``{device_id: {**device, "state": {...}}}`` map the entities read."""

    def __init__(
        self,
        hass: HomeAssistant,
        entry: ConfigEntry,
        client: PlantaeLightApiClient,
    ) -> None:
        self.client = client
        self.entry = entry
        super().__init__(
            hass,
            _LOGGER,
            name=DOMAIN,
            update_interval=timedelta(seconds=DEFAULT_POLL_INTERVAL),
        )

    async def _async_setup(self) -> None:
        """Honour the backend's advertised minimum poll interval."""
        try:
            meta = await self.client.async_get_meta()
            secs = max(int(meta.get("minPollSeconds", DEFAULT_POLL_INTERVAL)),
                       MIN_POLL_INTERVAL)
            self.update_interval = timedelta(seconds=secs)
        except (PlantaeLightApiError, PlantaeLightAuthError) as err:
            # Non-fatal — fall back to the default cadence.
            _LOGGER.debug("meta fetch failed, using default interval: %s", err)

    async def _async_update_data(self) -> dict[str, dict]:
        try:
            devices = await self.client.async_get_devices()
        except PlantaeLightAuthError as err:
            # Trigger HA's reauth flow (token revoked / integration disabled).
            raise ConfigEntryAuthFailed(str(err)) from err
        except PlantaeLightApiError as err:
            raise UpdateFailed(f"device list failed: {err}") from err

        out: dict[str, dict] = {}
        for dev in devices:
            dev_id = dev["id"]
            try:
                dev["state"] = await self.client.async_get_state(dev_id)
            except PlantaeLightAuthError as err:
                raise ConfigEntryAuthFailed(str(err)) from err
            except PlantaeLightApiError as err:
                _LOGGER.debug("state fetch failed for %s: %s", dev_id, err)
                dev.setdefault("state", {"reachable": False})
            out[dev_id] = dev
        return out
