"""Diagnostic and Now-Playing sensors for Custom OneTV."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from typing import Any

from homeassistant.components.sensor import SensorEntity, SensorStateClass
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .const import DOMAIN
from .coordinator import OneTvCoordinator
from .entity import OneTvEntity


@dataclass(frozen=True)
class _SensorDef:
    key: str
    name: str
    icon: str
    unit: str | None
    value_fn: Callable[[dict[str, Any]], Any]


SENSORS = [
    _SensorDef(
        "current_channel",
        "Current Channel",
        "mdi:television",
        None,
        lambda d: d.get("tv", {}).get("channel", {}).get("title"),
    ),
    _SensorDef(
        "current_program",
        "Current Program",
        "mdi:movie-open",
        None,
        lambda d: d.get("tv", {}).get("program", {}).get("title"),
    ),
    _SensorDef(
        "next_program",
        "Next Program",
        "mdi:skip-next",
        None,
        lambda d: d.get("tv", {}).get("program", {}).get("nextTitle"),
    ),
    _SensorDef(
        "resolution",
        "Video Resolution",
        "mdi:monitor-eye",
        None,
        lambda d: (
            f"{v['width']}x{v['height']}@{v['fps']}"
            if (v := d.get("tv", {}).get("video", {})).get("width")
            else None
        ),
    ),
    _SensorDef(
        "bitrate",
        "Video Bitrate",
        "mdi:speedometer",
        "kbps",
        lambda d: d.get("tv", {}).get("video", {}).get("bitrateKbps"),
    ),
    _SensorDef(
        "buffer_ms",
        "Buffer",
        "mdi:timer-sand",
        "ms",
        lambda d: d.get("tv", {}).get("video", {}).get("bufferMs"),
    ),
    _SensorDef(
        "dropped_frames",
        "Dropped Frames",
        "mdi:alert-circle-outline",
        "frames",
        lambda d: d.get("tv", {}).get("video", {}).get("droppedFrames"),
    ),
    _SensorDef(
        "audio_relay_status",
        "1224 Audio Status",
        "mdi:speaker-wireless",
        None,
        lambda d: d.get("tv", {}).get("audio", {}).get("customStatus"),
    ),
]


async def async_setup_entry(
    hass: HomeAssistant, entry: ConfigEntry, async_add_entities: AddEntitiesCallback
) -> None:
    coordinator: OneTvCoordinator = hass.data[DOMAIN][entry.entry_id]
    async_add_entities([OneTvSensor(coordinator, s) for s in SENSORS])


class OneTvSensor(OneTvEntity, SensorEntity):
    """Diagnostic or metadata sensor for Custom OneTV."""

    def __init__(self, coordinator: OneTvCoordinator, desc: _SensorDef) -> None:
        super().__init__(coordinator, desc.key, desc.name)
        self._attr_icon = desc.icon
        self._attr_native_unit_of_measurement = desc.unit
        if desc.unit:
            self._attr_state_class = SensorStateClass.MEASUREMENT
        self._desc = desc

    @property
    def native_value(self) -> Any:
        return self._desc.value_fn(self.coordinator.data)
