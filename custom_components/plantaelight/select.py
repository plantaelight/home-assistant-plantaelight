"""Select platform — the grow recipe running on each light.

Picking a recipe starts it like the PlantaeLight app does: stage 1, day 1,
with the lights' day starting now in Home Assistant's time zone. It replaces a
recipe that's already running. "No recipe" stops the running one.
"""
from __future__ import annotations

from homeassistant.components.select import SelectEntity
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from . import PlantaeLightConfigEntry
from .const import CAP_RECIPE
from .entity import PlantaeLightEntity

NO_RECIPE = "No recipe"


async def async_setup_entry(
    hass: HomeAssistant,
    entry: PlantaeLightConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    coordinator = entry.runtime_data
    async_add_entities(
        PlantaeLightRecipe(coordinator, dev_id)
        for dev_id, dev in coordinator.data.items()
        if CAP_RECIPE in dev.get("capabilities", []) and "recipes" in dev
    )


class PlantaeLightRecipe(PlantaeLightEntity, SelectEntity):
    """The light's grow recipe."""

    _attr_translation_key = "recipe"
    _attr_icon = "mdi:sprout"

    def __init__(self, coordinator, device_id: str) -> None:
        super().__init__(coordinator, device_id)
        self._attr_unique_id = f"{device_id}_recipe"

    @property
    def _recipes(self) -> list[dict]:
        return self._device.get("recipes", [])

    @property
    def _running(self) -> dict | None:
        return self._state.get("recipe")

    def _running_name(self) -> str | None:
        run = self._running
        if not run:
            return None
        for r in self._recipes:
            if r.get("id") == run.get("id"):
                return r["name"]
        return run.get("name") or run.get("id")

    @property
    def options(self) -> list[str]:
        names = [r["name"] for r in self._recipes]
        running = self._running_name()
        if running and running not in names:
            names.append(running)  # e.g. a recipe shared by someone else
        return [NO_RECIPE, *names]

    @property
    def current_option(self) -> str | None:
        return self._running_name() or NO_RECIPE

    @property
    def extra_state_attributes(self) -> dict:
        run = self._running
        return {"paused": bool(run.get("paused"))} if run else {}

    async def async_select_option(self, option: str) -> None:
        if option == self.current_option:
            return  # re-selecting would restart the recipe from day 1
        if option == NO_RECIPE:
            recipe = {"id": None}
        else:
            match = next((r for r in self._recipes if r["name"] == option), None)
            if match is None:
                return
            recipe = {"id": match["id"], "timeZone": str(self.hass.config.time_zone)}
        state = await self.coordinator.client.async_command(self._device_id, recipe=recipe)
        if isinstance(state, dict) and self._device_id in self.coordinator.data:
            data = dict(self.coordinator.data)
            data[self._device_id] = {**data[self._device_id], "state": state}
            self.coordinator.async_set_updated_data(data)
