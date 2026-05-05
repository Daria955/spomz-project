from sqlalchemy import String, Text
from sqlalchemy.orm import Mapped, mapped_column
from app.db.base import Base
from app.models.mixins import TimestampMixin


class EquipmentDashboardRead(Base, TimestampMixin):
    __tablename__ = "equipment_dashboard_read"

    equipment_id: Mapped[int] = mapped_column(primary_key=True)
    equipment_number: Mapped[str] = mapped_column(String(50), nullable=False)
    equipment_model: Mapped[str] = mapped_column(String(100), nullable=False)
    equipment_type: Mapped[str] = mapped_column(String(50), nullable=False)
    equipment_status: Mapped[str] = mapped_column(String(50), nullable=False)
    active_request_count: Mapped[int] = mapped_column(default=0)
    last_request_status: Mapped[str | None] = mapped_column(String(50), nullable=True)
    last_request_description: Mapped[str | None] = mapped_column(Text, nullable=True)
    assigned_master_name: Mapped[str | None] = mapped_column(String(200), nullable=True)
    assigned_task_status: Mapped[str | None] = mapped_column(String(50), nullable=True)
    sensor_summary: Mapped[str | None] = mapped_column(Text, nullable=True)
