from sqlalchemy import Integer, func, select
from sqlalchemy.orm import Session

from app.db.models import AlertRow, DeviceRow
from app.models import AlertCountPerDevice, DeviceAnalytics, DeviceTypeCount, LatestAlert


class AnalyticsRepository:
    def __init__(self, session: Session):
        self.session = session

    def get_device_analytics(self) -> DeviceAnalytics:
        total_devices = self.session.scalar(select(func.count()).select_from(DeviceRow)) or 0
        online_devices = self.session.scalar(
            select(func.count()).select_from(DeviceRow).where(DeviceRow.status == "online")
        ) or 0
        offline_devices = self.session.scalar(
            select(func.count()).select_from(DeviceRow).where(DeviceRow.status == "offline")
        ) or 0

        type_rows = self.session.execute(
            select(
                DeviceRow.device_type,
                func.sum((DeviceRow.status == "online").cast(Integer)),
                func.sum((DeviceRow.status == "offline").cast(Integer)),
            ).group_by(DeviceRow.device_type).order_by(DeviceRow.device_type)
        ).all()
        counts_by_type = [
            DeviceTypeCount(device_type=row[0], online=row[1] or 0, offline=row[2] or 0)
            for row in type_rows
        ]

        total_alerts = self.session.scalar(select(func.count()).select_from(AlertRow)) or 0

        alert_join_rows = self.session.execute(
            select(DeviceRow.device_id, DeviceRow.name, func.count(AlertRow.id).label("alert_count"))
            .outerjoin(AlertRow, AlertRow.device_id == DeviceRow.device_id)
            .group_by(DeviceRow.device_id, DeviceRow.name)
            .order_by(DeviceRow.device_id)
        ).all()
        alert_counts_per_device = [
            AlertCountPerDevice(device_id=row.device_id, name=row.name, alert_count=row.alert_count)
            for row in alert_join_rows
        ]

        repeated_rows = self.session.execute(
            select(DeviceRow.device_id, DeviceRow.name, func.count(AlertRow.id).label("alert_count"))
            .join(AlertRow, AlertRow.device_id == DeviceRow.device_id)
            .group_by(DeviceRow.device_id, DeviceRow.name)
            .having(func.count(AlertRow.id) > 1)
            .order_by(func.count(AlertRow.id).desc(), DeviceRow.device_id)
        ).all()
        repeated_alert_devices = [
            AlertCountPerDevice(device_id=row.device_id, name=row.name, alert_count=row.alert_count)
            for row in repeated_rows
        ]

        latest_timestamp = (
            select(func.max(AlertRow.timestamp))
            .where(AlertRow.device_id == DeviceRow.device_id)
            .correlate(DeviceRow)
            .scalar_subquery()
        )
        latest_rows = self.session.execute(
            select(AlertRow.device_id, DeviceRow.name, AlertRow.message, AlertRow.timestamp)
            .join(DeviceRow, DeviceRow.device_id == AlertRow.device_id)
            .where(AlertRow.timestamp == latest_timestamp)
            .order_by(AlertRow.timestamp.desc(), AlertRow.device_id)
        ).all()
        latest_alerts = [
            LatestAlert(device_id=row.device_id, name=row.name, message=row.message, timestamp=row.timestamp)
            for row in latest_rows
        ]

        return DeviceAnalytics(
            total_devices=total_devices,
            online_devices=online_devices,
            offline_devices=total_devices - online_devices,
            counts_by_type=counts_by_type,
            total_alerts=total_alerts,
            alert_counts_per_device=alert_counts_per_device,
            repeated_alert_devices=repeated_alert_devices,
            latest_alerts=latest_alerts,
        )
