"""Select platform — recipe/mode picker for each PlantaeLight."""
from __future__ import annotations

from homeassistant.components.select import SelectEntity
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from . import PlantaeLightConfigEntry
from .const import CAP_RECIPE
from .entity import PlantaeLightEntity


async def async_setup_entry(
    hass: HomeAssistant,
    entry: PlantaeLightConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    coordinator = entry.runtime_data
    async_add_entities(
        PlantaeLightRecipeSelect(coordinator, dev_id)
        for dev_id, dev in coordinator.data.items()
        if CAP_RECIPE in dev.get("capabilities", [])
    )


class PlantaeLightRecipeSelect(PlantaeLightEntity, SelectEntity):
    """Exposes the user's recipes as a selectable mode."""

    _attr_translation_key = "recipe"
    _attr_icon = "mdi:sprout"

    def __init__(self, coordinator, device_id: str) -> None:
        super().__init__(coordinator, device_id)
        self._attr_unique_id = f"{device_id}_recipe"

    def _modes(self) -> list[dict]:
        return self._device.get("modes", [])

    @property
    def options(self) -> list[str]:
        return [m["name"] for m in self._modes()]

    @property
    def current_option(self) -> str | None:
        mode_id = self._state.get("modeId")
        if not mode_id:
            return None
        for m in self._modes():
            if m["id"] == mode_id:
                return m["name"]
        return None

    async def async_select_option(self, option: str) -> None:
        mode_id = next((m["id"] for m in self._modes() if m["name"] == option), None)
        if mode_id is None:
            return
        await self.coordinator.client.async_command(self._device_id, mode_id=mode_id)
        await self.coordinator.async_request_refresh()
