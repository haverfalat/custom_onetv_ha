"""Select entities for Custom OneTV (Channel, 1224 Video, UI Panel)."""

from __future__ import annotations

from homeassistant.components.select import SelectEntity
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
            ChannelSelect(coordinator),
            SpecialVideoSelect(coordinator),
            UiPanelSelect(coordinator),
        ]
    )


class ChannelSelect(OneTvEntity, SelectEntity):
    """Select active TV channel."""

    _attr_icon = "mdi:television-classic"

    def __init__(self, coordinator: OneTvCoordinator) -> None:
        super().__init__(coordinator, "channel_select", "Channel")

    @property
    def options(self) -> list[str]:
        return [f"{c['number']} • {c['title']}" for c in self.coordinator.data.get("channels", [])]

    @property
    def current_option(self) -> str | None:
        ch = self.coordinator.data.get("tv", {}).get("channel", {})
        num, title = ch.get("number"), ch.get("title")
        opt = f"{num} • {title}" if num and title else None
        return opt if opt in self.options else None

    async def async_select_option(self, option: str) -> None:
        num_str = option.split("•", 1)[0].strip()
        if num_str.isdigit():
            await self.coordinator.async_tv_post("/api/channel", {"number": int(num_str)})


class SpecialVideoSelect(OneTvEntity, SelectEntity):
    """Select active Channel 1224 looping video."""

    _attr_icon = "mdi:pine-tree"

    def __init__(self, coordinator: OneTvCoordinator) -> None:
        super().__init__(coordinator, "1224_video_select", "1224 Video")

    @property
    def options(self) -> list[str]:
        return [v.get("title", v["id"]) for v in self.coordinator.data.get("backend", {}).get("videos", [])]

    @property
    def current_option(self) -> str | None:
        backend = self.coordinator.data.get("backend", {})
        active_id = backend.get("activeVideoId")
        for v in backend.get("videos", []):
            if v.get("id") == active_id:
                return v.get("title", v["id"])
        return None

    async def async_select_option(self, option: str) -> None:
        for v in self.coordinator.data.get("backend", {}).get("videos", []):
            if v.get("title", v["id"]) == option:
                await self.coordinator.async_backend_post("/api/active", {"videoId": v["id"]})
                break


class UiPanelSelect(OneTvEntity, SelectEntity):
    """Open/close TV UI overlays."""

    _attr_icon = "mdi:television-guide"
    _attr_options = ["none", "info", "channels", "epg", "selector", "debug"]

    def __init__(self, coordinator: OneTvCoordinator) -> None:
        super().__init__(coordinator, "ui_panel_select", "UI Overlay")

    @property
    def current_option(self) -> str:
        ui = self.coordinator.data.get("tv", {}).get("ui", {})
        if ui.get("debugMenuOpen"):
            return "debug"
        if ui.get("selectorOpen"):
            return "selector"
        if ui.get("epgOpen"):
            return "epg"
        if ui.get("channelListOpen"):
            return "channels"
        if ui.get("infoBarOpen"):
            return "info"
        return "none"

    async def async_select_option(self, option: str) -> None:
        await self.coordinator.async_tv_post("/api/ui", {"panel": option, "open": True})
