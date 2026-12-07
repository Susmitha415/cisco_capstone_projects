from datetime import datetime, timezone

from app.models import AlertResponse
import structlog
from app.repositories.contracts import DeviceRepository


def create_offline_alert(repository: DeviceRepository, device_id: str) -> None:
    repository.save_alert(AlertResponse(
        device_id=device_id,
        message=f"Device {device_id} went offline.",
        timestamp=datetime.now(timezone.utc),
    ))
    structlog.get_logger("netpulse.alerts").info("offline_alert_created", device_id=device_id)