"""Switch entities for Custom OneTV."""

from __future__ import annotations

from typing import Any

from homeassistant.components.switch import SwitchEntity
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
    async_add_entities(
        [
            ChristmasModeSwitch(coordinator),
            CustomAudioSwitch(coordinator),
            ClipMuteSwitch(coordinator),
            StatsHudSwitch(coordinator),
        ]
    )


class ChristmasModeSwitch(OneTvEntity, SwitchEntity):
    """Toggle Channel 1224 (Christmas Mode)."""

    _attr_icon = "mdi:snowflake"

    def __init__(self, coordinator: OneTvCoordinator) -> None:
        super().__init__(coordinator, "christmas_1224", "Christmas Mode (1224)")

    @property
    def is_on(self) -> bool:
        return self.coordinator.data.get("tv", {}).get("mode") == "1224"

    async def async_turn_on(self, **kwargs: Any) -> None:
        await self.coordinator.async_tv_post("/api/1224", {"action": "enter"})

    async def async_turn_off(self, **kwargs: Any) -> None:
        await self.coordinator.async_tv_post("/api/1224", {"action": "exit"})


class CustomAudioSwitch(OneTvEntity, SwitchEntity):
    """Toggle custom audio stream on 1224 backend."""

    _attr_icon = "mdi:music-note"

    def __init__(self, coordinator: OneTvCoordinator) -> None:
        super().__init__(coordinator, "1224_custom_audio", "1224 Custom Audio Stream")

    @property
    def is_on(self) -> bool:
        return bool(self.coordinator.data.get("backend", {}).get("audioEnabled"))

    async def async_turn_on(self, **kwargs: Any) -> None:
        await self.coordinator.async_backend_post("/api/audio", {"audioEnabled": True})

    async def async_turn_off(self, **kwargs: Any) -> None:
        await self.coordinator.async_backend_post("/api/audio", {"audioEnabled": False})


class ClipMuteSwitch(OneTvEntity, SwitchEntity):
    """Mute/unmute the YouTube clip's own audio on 1224."""

    _attr_icon = "mdi:volume-off"

    def __init__(self, coordinator: OneTvCoordinator) -> None:
        super().__init__(coordinator, "1224_mute_clip", "1224 Mute Clip Audio")

    @property
    def is_on(self) -> bool:
        return bool(self.coordinator.data.get("tv", {}).get("audio", {}).get("clipMuted", True))

    async def async_turn_on(self, **kwargs: Any) -> None:
        await self.coordinator.async_tv_post("/api/1224", {"action": "mute_clip", "mute": True})

    async def async_turn_off(self, **kwargs: Any) -> None:
        await self.coordinator.async_tv_post("/api/1224", {"action": "mute_clip", "mute": False})


class StatsHudSwitch(OneTvEntity, SwitchEntity):
    """Toggle Stats for Nerds HUD (1337)."""

    _attr_icon = "mdi:chart-line"

    def __init__(self, coordinator: OneTvCoordinator) -> None:
        super().__init__(coordinator, "stats_hud", "Stats for Nerds HUD")

    @property
    def is_on(self) -> bool:
        return bool(self.coordinator.data.get("tv", {}).get("ui", {}).get("statsHudEnabled"))

    async def async_turn_on(self, **kwargs: Any) -> None:
        await self.coordinator.async_tv_post("/api/ui", {"panel": "stats", "open": True})

    async def async_turn_off(self, **kwargs: Any) -> None:
        await self.coordinator.async_tv_post("/api/ui", {"panel": "stats", "open": False})
