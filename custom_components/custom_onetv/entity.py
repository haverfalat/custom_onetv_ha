"""Base entity for Custom OneTV."""

from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import DOMAIN
from .coordinator import OneTvCoordinator


class OneTvEntity(CoordinatorEntity[OneTvCoordinator]):
    """Shared device info and availability for all Custom OneTV entities."""

    _attr_has_entity_name = True

    def __init__(self, coordinator: OneTvCoordinator, key: str, name: str) -> None:
        super().__init__(coordinator)
        self._attr_unique_id = f"custom_onetv_{key}"
        self._attr_name = name
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, "custom_onetv")},
            name="Custom OneTV",
            manufacturer="Custom",
            model="OneTV Android TV",
            configuration_url=coordinator.backend_url,
        )
