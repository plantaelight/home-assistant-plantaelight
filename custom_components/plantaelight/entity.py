"""Shared base entity for PlantaeLight."""
from __future__ import annotations

from typing import Any

from aiohttp import ClientError
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .api import PlantaeLightApiError, PlantaeLightAuthError
from .const import DOMAIN, MANUFACTURER
from .coordinator import PlantaeLightCoordinator


class PlantaeLightEntity(CoordinatorEntity[PlantaeLightCoordinator]):
    """Common device-registry wiring; one HA device per PlantaeLight."""

    _attr_has_entity_name = True

    def __init__(self, coordinator: PlantaeLightCoordinator, device_id: str) -> None:
        super().__init__(coordinator)
        self._device_id = device_id

    async def _async_command(self, **kwargs: Any) -> Any:
        """Send a command to this light; turn failures into a readable
        HomeAssistantError (and start reauth if the sign-in is no longer valid)."""
        try:
            return await self.coordinator.client.async_command(
                self._device_id, **kwargs
            )
        except PlantaeLightAuthError as err:
            self.coordinator.entry.async_start_reauth(self.hass)
            raise HomeAssistantError(
                translation_domain=DOMAIN,
                translation_key="auth_failed",
            ) from err
        except (PlantaeLightApiError, ClientError, TimeoutError) as err:
            raise HomeAssistantError(
                translation_domain=DOMAIN,
                translation_key="command_failed",
                translation_placeholders={"error": str(err) or type(err).__name__},
            ) from err

    @property
    def _device(self) -> dict:
        return self.coordinator.data.get(self._device_id, {})

    @property
    def _state(self) -> dict:
        return self._device.get("state", {})

    @property
    def available(self) -> bool:
        return (
            super().available
            and self._device_id in self.coordinator.data
            and bool(self._state.get("reachable"))
        )

    @property
    def device_info(self) -> DeviceInfo:
        dev = self._device
        return DeviceInfo(
            identifiers={(DOMAIN, self._device_id)},
            name=dev.get("name") or self._device_id,
            manufacturer=MANUFACTURER,
            model=dev.get("productType") or None,
            serial_number=self._device_id,
        )
