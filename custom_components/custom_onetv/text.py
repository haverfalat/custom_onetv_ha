"""Text entity for configuring Channel 1224 Audio Stream URL from Home Assistant."""

from __future__ import annotations

from homeassistant.components.text import TextEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .const import DOMAIN
from .coordinator import OneTvCoordinator
from .entity import OneTvEntity


async def async_setup_entry(
    hass: HomeAssistant, entry: ConfigEntry, async_add_entities: AddEntitiesCallback
) -> None:
    coordinator: OneTvCoordinator = hass.data[DOMAIN][entry.entry_id]
    async_add_entities([AudioStreamUrlText(coordinator)])


class AudioStreamUrlText(OneTvEntity, TextEntity):
    """Edit the Channel 1224 audio stream URL directly from HA."""

    _attr_icon = "mdi:link-variant"

    def __init__(self, coordinator: OneTvCoordinator) -> None:
        super().__init__(coordinator, "1224_audio_url", "1224 Audio Stream URL")

    @property
    def native_value(self) -> str | None:
        return self.coordinator.data.get("backend", {}).get("audioStreamUrl", "")

    async def async_set_value(self, value: str) -> None:
        await self.coordinator.async_backend_post("/api/audio", {"audioStreamUrl": value.strip()})
