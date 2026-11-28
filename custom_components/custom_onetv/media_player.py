"""Media player entity for Custom OneTV with channel logos, volume, and media browser."""

from __future__ import annotations

from datetime import datetime
import time
from typing import Any

from homeassistant.util import dt as dt_util

from homeassistant.components.media_player import (
    BrowseMedia,
    MediaClass,
    MediaPlayerDeviceClass,
    MediaPlayerEntity,
    MediaPlayerEntityFeature,
    MediaPlayerState,
    MediaType,
)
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
    async_add_entities([OneTvMediaPlayer(coordinator)])


class OneTvMediaPlayer(OneTvEntity, MediaPlayerEntity):
    """Full-featured MediaPlayerEntity for Custom OneTV."""

    _attr_device_class = MediaPlayerDeviceClass.TV
    _attr_supported_features = (
        MediaPlayerEntityFeature.PLAY
        | MediaPlayerEntityFeature.PAUSE
        | MediaPlayerEntityFeature.NEXT_TRACK
        | MediaPlayerEntityFeature.PREVIOUS_TRACK
        | MediaPlayerEntityFeature.SELECT_SOURCE
        | MediaPlayerEntityFeature.VOLUME_SET
        | MediaPlayerEntityFeature.VOLUME_STEP
        | MediaPlayerEntityFeature.VOLUME_MUTE
        | MediaPlayerEntityFeature.PLAY_MEDIA
        | MediaPlayerEntityFeature.BROWSE_MEDIA
        | MediaPlayerEntityFeature.TURN_OFF
    )

    def __init__(self, coordinator: OneTvCoordinator) -> None:
        super().__init__(coordinator, "media_player", "TV")

    @property
    def _tv(self) -> dict[str, Any]:
        return self.coordinator.data.get("tv", {})

    @property
    def available(self) -> bool:
        return bool(self.coordinator.data.get("tv_online"))

    @property
    def state(self) -> MediaPlayerState:
        if not self.available:
            return MediaPlayerState.OFF
        ps = self._tv.get("playbackState", "idle")
        if ps == "playing":
            return MediaPlayerState.PLAYING
        if ps == "paused":
            return MediaPlayerState.PAUSED
        if ps == "buffering":
            return MediaPlayerState.BUFFERING
        return MediaPlayerState.IDLE

    @property
    def media_content_type(self) -> MediaType:
        return MediaType.CHANNEL

    @property
    def media_channel(self) -> str | None:
        ch = self._tv.get("channel", {})
        num = ch.get("number")
        title = ch.get("title")
        if num and title:
            return f"{num} • {title}"
        return title or None

    @property
    def media_title(self) -> str | None:
        prog = self._tv.get("program", {})
        return prog.get("title") or self.media_channel

    @property
    def media_duration(self) -> int | None:
        prog = self._tv.get("program", {})
        if self._tv.get("mode") == "1224":
            dur = prog.get("durationSec", 0)
            return int(dur) if dur > 0 else None
        start_ms = prog.get("startMs", 0)
        end_ms = prog.get("endMs", 0)
        return int((end_ms - start_ms) / 1000) if end_ms > start_ms > 0 else None

    @property
    def media_position(self) -> int | None:
        prog = self._tv.get("program", {})
        start_ms = prog.get("startMs", 0)
        end_ms = prog.get("endMs", 0)
        if end_ms > start_ms > 0:
            now_ms = int(time.time() * 1000)
            return max(0, min(int((end_ms - start_ms) / 1000), int((now_ms - start_ms) / 1000)))
        return None

    @property
    def media_position_updated_at(self) -> datetime | None:
        return dt_util.utcnow() if self.media_position is not None else None

    @property
    def media_image_url(self) -> str | None:
        if self._tv.get("mode") == "1224":
            vid_id = self._tv.get("program", {}).get("videoId")
            for v in self.coordinator.data.get("backend", {}).get("videos", []):
                if v.get("id") == vid_id and v.get("thumbFile"):
                    return f"{self.coordinator.backend_url}/media/{v['thumbFile']}"
        return self._tv.get("channel", {}).get("logoUrl") or None

    @property
    def source(self) -> str | None:
        return self.media_channel

    @property
    def source_list(self) -> list[str]:
        return [f"{c['number']} • {c['title']}" for c in self.coordinator.data.get("channels", [])]

    @property
    def volume_level(self) -> float | None:
        vol = self._tv.get("audio", {}).get("volume")
        return float(vol) / 100.0 if vol is not None else None

    @property
    def is_volume_muted(self) -> bool | None:
        return self._tv.get("audio", {}).get("muted")

    async def async_media_play(self) -> None:
        await self.coordinator.async_tv_post("/api/player", {"action": "play"})

    async def async_media_pause(self) -> None:
        await self.coordinator.async_tv_post("/api/player", {"action": "pause"})

    async def async_media_next_track(self) -> None:
        await self.coordinator.async_tv_post("/api/channel", {"direction": "up"})

    async def async_media_previous_track(self) -> None:
        await self.coordinator.async_tv_post("/api/channel", {"direction": "down"})

    async def async_set_volume_level(self, volume: float) -> None:
        await self.coordinator.async_tv_post("/api/player", {"action": "volume_set", "volume": int(volume * 100)})

    async def async_volume_up(self) -> None:
        await self.coordinator.async_tv_post("/api/player", {"action": "volume_up"})

    async def async_volume_down(self) -> None:
        await self.coordinator.async_tv_post("/api/player", {"action": "volume_down"})

    async def async_mute_volume(self, mute: bool) -> None:
        await self.coordinator.async_tv_post("/api/player", {"action": "volume_mute", "mute": mute})

    async def async_turn_off(self) -> None:
        await self.coordinator.async_tv_post("/api/player", {"action": "pause"})

    async def async_select_source(self, source: str) -> None:
        num_str = source.split("•", 1)[0].strip()
        if num_str.isdigit():
            await self.coordinator.async_tv_post("/api/channel", {"number": int(num_str)})
        else:
            await self.coordinator.async_tv_post("/api/channel", {"title": source})

    async def async_play_media(self, media_type: MediaType | str, media_id: str, **kwargs: Any) -> None:
        if media_id.startswith("1224:"):
            vid_id = media_id.split(":", 1)[1]
            await self.coordinator.async_tv_post("/api/1224", {"action": "enter"})
            await self.coordinator.async_tv_post("/api/1224", {"action": "select", "videoId": vid_id})
        elif media_id.isdigit():
            await self.coordinator.async_tv_post("/api/channel", {"number": int(media_id)})

    async def async_browse_media(
        self, media_content_type: MediaType | str | None = None, media_content_id: str | None = None
    ) -> BrowseMedia:
        if media_content_id == "1224_videos":
            children = [
                BrowseMedia(
                    media_class=MediaClass.VIDEO,
                    media_content_id=f"1224:{v['id']}",
                    media_content_type=MediaType.VIDEO,
                    title=v.get("title", "Video"),
                    can_play=True,
                    can_expand=False,
                    thumbnail=f"{self.coordinator.backend_url}/media/{v['thumbFile']}" if v.get("thumbFile") else None,
                )
                for v in self.coordinator.data.get("backend", {}).get("videos", [])
            ]
            return BrowseMedia(
                media_class=MediaClass.DIRECTORY,
                media_content_id="1224_videos",
                media_content_type=MediaType.VIDEO,
                title="Channel 1224 Videos",
                can_play=False,
                can_expand=True,
                children=children,
            )

        children: list[BrowseMedia] = [
            BrowseMedia(
                media_class=MediaClass.DIRECTORY,
                media_content_id="1224_videos",
                media_content_type=MediaType.VIDEO,
                title="Channel 1224 (Christmas Videos)",
                can_play=False,
                can_expand=True,
            )
        ]
        for ch in self.coordinator.data.get("channels", []):
            prog = ch.get("currentProgram")
            title = f"{ch['number']} • {ch['title']}" + (f" ({prog})" if prog else "")
            children.append(
                BrowseMedia(
                    media_class=MediaClass.CHANNEL,
                    media_content_id=str(ch["number"]),
                    media_content_type=MediaType.CHANNEL,
                    title=title,
                    can_play=True,
                    can_expand=False,
                    thumbnail=ch.get("logoUrl") or None,
                )
            )
        return BrowseMedia(
            media_class=MediaClass.DIRECTORY,
            media_content_id="root",
            media_content_type=MediaType.CHANNEL,
            title="Custom OneTV Channels",
            can_play=False,
            can_expand=True,
            children=children,
        )
