"""Button entities for Custom OneTV."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from homeassistant.components.button import ButtonEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .const import DOMAIN
from .coordinator import OneTvCoordinator
from .entity import OneTvEntity


@dataclass(frozen=True)
class _BtnDef:
    key: str
    name: str
    icon: str
    path: str
    payload: dict[str, Any]


BUTTONS = [
    _BtnDef("back", "Back", "mdi:arrow-left", "/api/player", {"action": "back"}),
    _BtnDef("ch_up", "Channel Up", "mdi:chevron-up", "/api/channel", {"direction": "up"}),
    _BtnDef("ch_down", "Channel Down", "mdi:chevron-down", "/api/channel", {"direction": "down"}),
    _BtnDef("seek_back", "Seek -30s", "mdi:rewind-30", "/api/player", {"action": "seek", "offsetSec": -30}),
    _BtnDef("seek_fwd", "Seek +30s", "mdi:fast-forward-30", "/api/player", {"action": "seek", "offsetSec": 30}),
    _BtnDef("jump_live", "Jump to Live", "mdi:broadcast", "/api/player", {"action": "live"}),
    _BtnDef("reload_channels", "Reload Channels & EPG", "mdi:refresh", "/api/system", {"action": "reload_channels"}),
    _BtnDef("release_drm", "Release DRM Session", "mdi:key-remove", "/api/system", {"action": "release_session"}),
    _BtnDef("reconnect_1224", "Reconnect 1224 Audio/WS", "mdi:lan-connect", "/api/1224", {"action": "reconnect"}),
]


async def async_setup_entry(
    hass: HomeAssistant, entry: ConfigEntry, async_add_entities: AddEntitiesCallback
) -> None:
    coordinator: OneTvCoordinator = hass.data[DOMAIN][entry.entry_id]
    async_add_entities([OneTvButton(coordinator, b) for b in BUTTONS])


class OneTvButton(OneTvEntity, ButtonEntity):
    """Remote action button for Custom OneTV."""

    def __init__(self, coordinator: OneTvCoordinator, desc: _BtnDef) -> None:
        super().__init__(coordinator, desc.key, desc.name)
        self._attr_icon = desc.icon
        self._desc = desc

    async def async_press(self) -> None:
        await self.coordinator.async_tv_post(self._desc.path, self._desc.payload)
