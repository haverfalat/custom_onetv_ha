"""Coordinator for Custom OneTV."""

from __future__ import annotations

from datetime import timedelta
import logging
from typing import Any

from aiohttp import ClientError, ClientTimeout

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed

from .const import CONF_BACKEND_URL, CONF_HOST, CONF_PORT, DEFAULT_BACKEND_URL, DEFAULT_PORT, DOMAIN

_LOGGER = logging.getLogger(__name__)


class OneTvCoordinator(DataUpdateCoordinator[dict[str, Any]]):
    """Polls TV :8765 and 1224 backend :3224."""

    def __init__(self, hass: HomeAssistant, entry: ConfigEntry) -> None:
        self.entry = entry
        self.host: str = entry.data[CONF_HOST]
        self.port: int = int(entry.data.get(CONF_PORT, DEFAULT_PORT))
        self.backend_url: str = entry.data.get(CONF_BACKEND_URL, DEFAULT_BACKEND_URL).rstrip("/")
        self.session = async_get_clientsession(hass)
        self.channels: list[dict[str, Any]] = []
        self._tick = 0

        super().__init__(
            hass,
            _LOGGER,
            name=DOMAIN,
            update_interval=timedelta(seconds=3),
        )

    @property
    def tv_base(self) -> str:
        return f"http://{self.host}:{self.port}"

    async def _async_update_data(self) -> dict[str, Any]:
        self._tick += 1
        tv_state: dict[str, Any] = {}
        tv_online = False
        try:
            async with self.session.get(f"{self.tv_base}/api/state", timeout=ClientTimeout(total=3)) as resp:
                if resp.status == 200:
                    tv_state = await resp.json(content_type=None)
                    tv_online = True
        except (ClientError, TimeoutError):
            tv_online = False

        if tv_online and (not self.channels or self._tick % 20 == 0):
            try:
                async with self.session.get(f"{self.tv_base}/api/channels", timeout=ClientTimeout(total=4)) as resp:
                    if resp.status == 200:
                        data = await resp.json(content_type=None)
                        self.channels = data.get("channels", [])
            except Exception:
                pass

        backend_state: dict[str, Any] = {}
        try:
            async with self.session.get(f"{self.backend_url}/api/state", timeout=ClientTimeout(total=3)) as resp:
                if resp.status == 200:
                    raw = await resp.json(content_type=None)
                    backend_state = raw.get("state", {})
        except Exception:
            pass

        if not tv_online and not backend_state:
            raise UpdateFailed(f"TV {self.host}:{self.port} unreachable")

        return {
            "tv_online": tv_online,
            "tv": tv_state,
            "channels": self.channels,
            "backend": backend_state,
        }

    async def async_tv_post(self, path: str, payload: dict[str, Any]) -> bool:
        try:
            async with self.session.post(f"{self.tv_base}{path}", json=payload, timeout=ClientTimeout(total=4)) as resp:
                ok = resp.status == 200
                if ok:
                    await self.async_request_refresh()
                return ok
        except Exception as err:
            _LOGGER.warning("TV POST %s failed: %s", path, err)
            return False

    async def async_backend_post(self, path: str, payload: dict[str, Any]) -> bool:
        try:
            async with self.session.post(f"{self.backend_url}{path}", json=payload, timeout=ClientTimeout(total=6)) as resp:
                ok = resp.status == 200
                if ok:
                    await self.async_request_refresh()
                return ok
        except Exception as err:
            _LOGGER.warning("Backend POST %s failed: %s", path, err)
            return False
