"""Remote entity for Custom OneTV (supports HA Remote cards & remote.send_command)."""

from __future__ import annotations

from collections.abc import Iterable
from typing import Any

from homeassistant.components.remote import RemoteEntity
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
    async_add_entities([OneTvRemote(coordinator)])


class OneTvRemote(OneTvEntity, RemoteEntity):
    """Remote control entity for Custom OneTV."""

    _attr_icon = "mdi:remote-tv"

    def __init__(self, coordinator: OneTvCoordinator) -> None:
        super().__init__(coordinator, "remote", "Remote")

    @property
    def is_on(self) -> bool:
        return bool(self.coordinator.data.get("tv_online"))

    async def async_turn_on(self, **kwargs: Any) -> None:
        await self.coordinator.async_tv_post("/api/player", {"action": "play"})

    async def async_turn_off(self, **kwargs: Any) -> None:
        await self.coordinator.async_tv_post("/api/player", {"action": "pause"})

    async def async_send_command(self, command: Iterable[str], **kwargs: Any) -> None:
        repeats = int(kwargs.get("num_repeats", 1))
        for _ in range(repeats):
            for cmd in command:
                await self._dispatch_cmd(cmd.lower().strip())

    async def _dispatch_cmd(self, cmd: str) -> None:
        mapping: dict[str, tuple[str, dict[str, Any]]] = {
            "up": ("/api/channel", {"direction": "up"}),
            "channel_up": ("/api/channel", {"direction": "up"}),
            "down": ("/api/channel", {"direction": "down"}),
            "channel_down": ("/api/channel", {"direction": "down"}),
            "left": ("/api/ui", {"panel": "channels", "open": True}),
            "menu": ("/api/ui", {"panel": "channels", "open": True}),
            "right": ("/api/ui", {"panel": "epg", "open": True}),
            "guide": ("/api/ui", {"panel": "epg", "open": True}),
            "ok": ("/api/ui", {"panel": "info"}),
            "select": ("/api/ui", {"panel": "info"}),
            "info": ("/api/ui", {"panel": "info"}),
            "back": ("/api/player", {"action": "back"}),
            "play": ("/api/player", {"action": "play"}),
            "pause": ("/api/player", {"action": "pause"}),
            "play_pause": ("/api/player", {"action": "toggle"}),
            "rew": ("/api/player", {"action": "seek", "offsetSec": -30}),
            "rewind": ("/api/player", {"action": "seek", "offsetSec": -30}),
            "ff": ("/api/player", {"action": "seek", "offsetSec": 30}),
            "fast_forward": ("/api/player", {"action": "seek", "offsetSec": 30}),
            "live": ("/api/player", {"action": "live"}),
            "vol_up": ("/api/player", {"action": "volume_up"}),
            "volume_up": ("/api/player", {"action": "volume_up"}),
            "vol_down": ("/api/player", {"action": "volume_down"}),
            "volume_down": ("/api/player", {"action": "volume_down"}),
            "1224": ("/api/1224", {"action": "enter"}),
            "9999": ("/api/ui", {"panel": "debug", "open": True}),
            "1337": ("/api/ui", {"panel": "stats"}),
        }
        if cmd in mapping:
            path, payload = mapping[cmd]
            await self.coordinator.async_tv_post(path, payload)
        elif cmd.isdigit():
            await self.coordinator.async_tv_post("/api/channel", {"number": int(cmd)})
