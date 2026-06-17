"""Light platform — on/off + brightness for each PlantaeLight."""
from __future__ import annotations

from typing import Any

from homeassistant.components.light import (
    ATTR_BRIGHTNESS,
    ColorMode,
    LightEntity,
)
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from . import PlantaeLightConfigEntry
from .const import CAP_BRIGHTNESS, CAP_ONOFF
from .entity import PlantaeLightEntity


async def async_setup_entry(
    hass: HomeAssistant,
    entry: PlantaeLightConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    coordinator = entry.runtime_data
    async_add_entities(
        PlantaeLightLight(coordinator, dev_id)
        for dev_id, dev in coordinator.data.items()
        if CAP_ONOFF in dev.get("capabilities", [])
    )


def _pct_to_ha(pct: int) -> int:
    """0–100 → 1–255 (HA brightness)."""
    return max(1, round(pct * 255 / 100))


def _ha_to_pct(brightness: int) -> int:
    """1–255 → 1–100."""
    return max(1, round(brightness * 100 / 255))


class PlantaeLightLight(PlantaeLightEntity, LightEntity):
    """A PlantaeLight grow panel as a dimmable light."""

    _attr_name = None  # the device name is the light name

    def __init__(self, coordinator, device_id: str) -> None:
        super().__init__(coordinator, device_id)
        self._attr_unique_id = f"{device_id}_light"
        if CAP_BRIGHTNESS in self._device.get("capabilities", []):
            self._attr_color_mode = ColorMode.BRIGHTNESS
            self._attr_supported_color_modes = {ColorMode.BRIGHTNESS}
        else:
            self._attr_color_mode = ColorMode.ONOFF
            self._attr_supported_color_modes = {ColorMode.ONOFF}

    @property
    def is_on(self) -> bool:
        return self._state.get("power") == "on"

    @property
    def brightness(self) -> int | None:
        pct = self._state.get("brightnessPct")
        if pct is None:
            return None
        return _pct_to_ha(int(pct))

    async def async_turn_on(self, **kwargs: Any) -> None:
        if ATTR_BRIGHTNESS in kwargs:
            pct = _ha_to_pct(kwargs[ATTR_BRIGHTNESS])
            await self.coordinator.client.async_command(
                self._device_id, brightness_pct=pct
            )
        else:
            await self.coordinator.client.async_command(self._device_id, power="on")
        await self.coordinator.async_request_refresh()

    async def async_turn_off(self, **kwargs: Any) -> None:
        await self.coordinator.client.async_command(self._device_id, power="off")
        await self.coordinator.async_request_refresh()
