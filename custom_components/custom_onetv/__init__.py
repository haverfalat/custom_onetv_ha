"""Custom OneTV Home Assistant integration."""

from __future__ import annotations

import voluptuous as vol

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant, ServiceCall
from homeassistant.helpers import config_validation as cv

from .const import DOMAIN, PLATFORMS
from .coordinator import OneTvCoordinator

SERVICE_NOTIFY = "notify"
SERVICE_ADD_1224_VIDEO = "add_1224_video"


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    coordinator = OneTvCoordinator(hass, entry)
    await coordinator.async_config_entry_first_refresh()

    hass.data.setdefault(DOMAIN, {})[entry.entry_id] = coordinator
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)

    async def handle_notify(call: ServiceCall) -> None:
        payload = {
            "title": call.data.get("title", "Home Assistant"),
            "message": call.data["message"],
            "duration": int(call.data.get("duration", 6000)),
        }
        for coord in hass.data[DOMAIN].values():
            await coord.async_tv_post("/notify", payload)

    async def handle_add_video(call: ServiceCall) -> None:
        payload = {
            "url": call.data["url"],
            "title": call.data.get("title", ""),
            "startSec": call.data.get("start_sec", 0),
            "durationSec": call.data.get("duration_sec", 1800),
        }
        for coord in hass.data[DOMAIN].values():
            await coord.async_backend_post("/api/videos", payload)

    if not hass.services.has_service(DOMAIN, SERVICE_NOTIFY):
        hass.services.async_register(
            DOMAIN,
            SERVICE_NOTIFY,
            handle_notify,
            schema=vol.Schema(
                {
                    vol.Optional("title", default="Home Assistant"): cv.string,
                    vol.Required("message"): cv.string,
                    vol.Optional("duration", default=6000): cv.positive_int,
                }
            ),
        )

    if not hass.services.has_service(DOMAIN, SERVICE_ADD_1224_VIDEO):
        hass.services.async_register(
            DOMAIN,
            SERVICE_ADD_1224_VIDEO,
            handle_add_video,
            schema=vol.Schema(
                {
                    vol.Required("url"): cv.string,
                    vol.Optional("title", default=""): cv.string,
                    vol.Optional("start_sec", default=0): cv.positive_int,
                    vol.Optional("duration_sec", default=1800): cv.positive_int,
                }
            ),
        )

    entry.async_on_unload(entry.add_update_listener(_async_reload_entry))
    return True


async def _async_reload_entry(hass: HomeAssistant, entry: ConfigEntry) -> None:
    await hass.config_entries.async_reload(entry.entry_id)


async def async_unload_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    unload_ok = await hass.config_entries.async_unload_platforms(entry, PLATFORMS)
    if unload_ok:
        hass.data[DOMAIN].pop(entry.entry_id, None)
    return unload_ok
