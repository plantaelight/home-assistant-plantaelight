"""Number platform — one 0-100 % slider per colour channel of each light.

The channels come from the light's product (e.g. Deep Blue, Hyper Red, Far Red,
White), named like in the PlantaeLight app. Changing one keeps the master
brightness and the other channels as they are.
"""
from __future__ import annotations

from homeassistant.components.number import NumberEntity, NumberMode
from homeassistant.const import PERCENTAGE
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from . import PlantaeLightConfigEntry
from .const import CAP_BRIGHTNESS, CAP_CHANNELS
from .entity import PlantaeLightEntity


async def async_setup_entry(
    hass: HomeAssistant,
    entry: PlantaeLightConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    coordinator = entry.runtime_data
    entities: list[NumberEntity] = [
        PlantaeLightBrightness(coordinator, dev_id)
        for dev_id, dev in coordinator.data.items()
        if CAP_BRIGHTNESS in dev.get("capabilities", [])
    ]
    entities += [
        PlantaeLightChannel(coordinator, dev_id, channel)
        for dev_id, dev in coordinator.data.items()
        if CAP_CHANNELS in dev.get("capabilities", [])
        for channel in dev.get("channels", [])
    ]
    async_add_entities(entities)


class _PercentSlider(PlantaeLightEntity, NumberEntity):
    """0-100 % slider; applies the command's returned state at once."""

    _attr_native_min_value = 0
    _attr_native_max_value = 100
    _attr_native_step = 1
    _attr_native_unit_of_measurement = PERCENTAGE
    _attr_mode = NumberMode.SLIDER

    def _apply(self, state) -> None:
        # The command answers with the new state: show it now instead of
        # waiting for the next poll.
        if isinstance(state, dict) and self._device_id in self.coordinator.data:
            data = dict(self.coordinator.data)
            data[self._device_id] = {**data[self._device_id], "state": state}
            self.coordinator.async_set_updated_data(data)


class PlantaeLightBrightness(_PercentSlider):
    """Master brightness (all colours together), same as the light's slider.
    0 % turns the light off."""

    _attr_translation_key = "brightness"
    _attr_icon = "mdi:brightness-6"

    def __init__(self, coordinator, device_id: str) -> None:
        super().__init__(coordinator, device_id)
        self._attr_unique_id = f"{device_id}_brightness"

    @property
    def native_value(self) -> float | None:
        return self._state.get("brightnessPct")

    async def async_set_native_value(self, value: float) -> None:
        self._apply(await self.coordinator.client.async_command(
            self._device_id, brightness_pct=round(value)
        ))


class PlantaeLightChannel(_PercentSlider):
    """One colour channel of a PlantaeLight as a percentage slider."""

    _attr_icon = "mdi:palette-outline"

    def __init__(self, coordinator, device_id: str, channel: dict) -> None:
        super().__init__(coordinator, device_id)
        self._position = int(channel["position"])
        self._attr_name = channel.get("name") or f"Channel {self._position}"
        color_id = channel.get("colorId", self._position)
        self._attr_unique_id = f"{device_id}_channel_{color_id}"

    @property
    def native_value(self) -> float | None:
        for ch in self._state.get("channels", []):
            if int(ch.get("position", -1)) == self._position:
                return ch.get("value")
        return None

    async def async_set_native_value(self, value: float) -> None:
        self._apply(await self.coordinator.client.async_command(
            self._device_id, channels={self._position: round(value)}
        ))
