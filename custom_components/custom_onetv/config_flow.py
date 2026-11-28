"""Config flow for Custom OneTV with automatic Zeroconf/DHCP IP tracking."""

from __future__ import annotations

import logging
from typing import Any

from aiohttp import ClientTimeout
import voluptuous as vol

from homeassistant import config_entries
try:
    from homeassistant.helpers.service_info.zeroconf import ZeroconfServiceInfo
except ImportError:
    from homeassistant.components.zeroconf import ZeroconfServiceInfo  # type: ignore[no-redef]
from homeassistant.data_entry_flow import FlowResult
from homeassistant.helpers.aiohttp_client import async_get_clientsession

from .const import CONF_BACKEND_URL, CONF_HOST, CONF_PORT, DEFAULT_BACKEND_URL, DEFAULT_PORT, DOMAIN

_LOGGER = logging.getLogger(__name__)


class CustomOneTvConfigFlow(config_entries.ConfigFlow, domain=DOMAIN):
    """Handle a config flow for Custom OneTV."""

    VERSION = 1

    def __init__(self) -> None:
        self._host: str = ""
        self._port: int = DEFAULT_PORT

    async def _probe_tv(self, host: str, port: int) -> bool:
        session = async_get_clientsession(self.hass)
        try:
            async with session.get(f"http://{host}:{port}/health", timeout=ClientTimeout(total=4)) as resp:
                return resp.status == 200
        except Exception:
            return False

    async def async_step_user(self, user_input: dict[str, Any] | None = None) -> FlowResult:
        errors: dict[str, str] = {}
        if user_input is not None:
            host = user_input[CONF_HOST].strip()
            port = int(user_input.get(CONF_PORT, DEFAULT_PORT))
            backend_url = user_input.get(CONF_BACKEND_URL, DEFAULT_BACKEND_URL).strip().rstrip("/")
            if await self._probe_tv(host, port):
                await self.async_set_unique_id("custom_onetv")
                self._abort_if_unique_id_configured(updates={CONF_HOST: host, CONF_PORT: port, CONF_BACKEND_URL: backend_url})
                return self.async_create_entry(
                    title="Custom OneTV",
                    data={CONF_HOST: host, CONF_PORT: port, CONF_BACKEND_URL: backend_url},
                )
            errors["base"] = "cannot_connect"

        return self.async_show_form(
            step_id="user",
            data_schema=vol.Schema(
                {
                    vol.Required(CONF_HOST, default="10.0.0.234"): str,
                    vol.Optional(CONF_PORT, default=DEFAULT_PORT): int,
                    vol.Optional(CONF_BACKEND_URL, default=DEFAULT_BACKEND_URL): str,
                }
            ),
            errors=errors,
        )

    async def async_step_zeroconf(self, discovery_info: ZeroconfServiceInfo) -> FlowResult:
        """Handle mDNS discovery and automatic DHCP IP updates."""
        host = str(discovery_info.host)
        port = discovery_info.port or DEFAULT_PORT
        unique_id = discovery_info.properties.get("id", "custom_onetv")

        await self.async_set_unique_id(unique_id)
        # Automatically updates existing entry if DHCP gave the TV a new IP!
        self._abort_if_unique_id_configured(updates={CONF_HOST: host, CONF_PORT: port})

        self._host = host
        self._port = port
        self.context["title_placeholders"] = {"name": f"Custom OneTV ({host})"}
        return await self.async_step_zeroconf_confirm()

    async def async_step_zeroconf_confirm(self, user_input: dict[str, Any] | None = None) -> FlowResult:
        if user_input is not None:
            backend_url = user_input.get(CONF_BACKEND_URL, DEFAULT_BACKEND_URL).strip().rstrip("/")
            return self.async_create_entry(
                title="Custom OneTV",
                data={CONF_HOST: self._host, CONF_PORT: self._port, CONF_BACKEND_URL: backend_url},
            )

        return self.async_show_form(
            step_id="zeroconf_confirm",
            description_placeholders={"host": self._host, "port": str(self._port)},
            data_schema=vol.Schema({vol.Optional(CONF_BACKEND_URL, default=DEFAULT_BACKEND_URL): str}),
        )
