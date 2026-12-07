from __future__ import annotations

from app.events import create_offline_alert
from app.models import DeviceCreate, DeviceResponse, DeviceSummary, StatusUpdate
from app.repositories.contracts import DeviceRepository
import structlog


class DeviceAlreadyExistsError(Exception):
    pass


class DeviceNotFoundError(Exception):
    pass


class DeviceService:
    def __init__(self, repository: DeviceRepository):
        self.repository = repository

    def register(self, device: DeviceCreate) -> DeviceResponse:
        if self.repository.get_device(device.device_id) is not None:
            raise DeviceAlreadyExistsError(device.device_id)
        registered = self.repository.add_device(DeviceResponse(**device.model_dump()))
        structlog.get_logger("netpulse.devices").info("device_registered", device_id=registered.device_id)
        return registered

    def list(self) -> list[DeviceResponse]:
        return self.repository.list_devices()

    def list_filtered(self, status: str | None = None, device_type: str | None = None,
                      search: str | None = None, limit: int | None = None,
                      offset: int = 0) -> list[DeviceResponse]:
        devices = sorted(self.repository.list_devices(), key=lambda device: device.device_id)
        if status:
            devices = [device for device in devices if device.status == status]
        if device_type:
            devices = [device for device in devices if device.device_type == device_type]
        if search:
            needle = search.lower()
            devices = [device for device in devices if needle in " ".join((
                device.device_id,
                device.name,
                device.device_type,
                str(device.ip_address),
            )).lower()]
        if limit is not None:
            return devices[offset:offset + limit]
        if offset:
            return devices[offset:offset + 25]
        return devices

    def get_device_summary(self) -> DeviceSummary:
        devices = self.repository.list_devices()
        online_count = sum(device.status == "online" for device in devices)
        return DeviceSummary(
            total_devices=len(devices),
            online_count=online_count,
            offline_count=len(devices) - online_count,
            device_types=sorted({device.device_type for device in devices}),
        )

    def get(self, device_id: str) -> DeviceResponse:
        device = self.repository.get_device(device_id)
        if device is None:
            raise DeviceNotFoundError(device_id)
        return device

    def update_status(self, device_id: str, update: StatusUpdate) -> DeviceResponse:
        previous = self.get(device_id)
        device = self.repository.update_status(device_id, update.status)
        if previous.status != device.status:
            structlog.get_logger("netpulse.devices").info(
                "device_status_changed", device_id=device_id, status=device.status
            )
        if previous.status == "online" and device.status == "offline":
            create_offline_alert(self.repository, device_id)
        return device