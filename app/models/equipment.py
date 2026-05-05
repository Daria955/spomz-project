from datetime import date
from sqlalchemy import Date, String
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.db.base import Base
from app.models.mixins import OwnershipMixin, TimestampMixin


class Equipment(Base, TimestampMixin, OwnershipMixin):
    __tablename__ = "equipment"

    id: Mapped[int] = mapped_column(primary_key=True)
    number: Mapped[str] = mapped_column(String(50), unique=True, nullable=False)
    model: Mapped[str] = mapped_column(String(100), nullable=False)
    commissioning_date: Mapped[date | None] = mapped_column(Date, nullable=True)
    status: Mapped[str] = mapped_column(String(50), default="Активно")
    equipment_type: Mapped[str] = mapped_column(String(50), default="furnace")
    next_maintenance_at_days: Mapped[int | None] = mapped_column(default=90)
    writeoff_at_days: Mapped[int | None] = mapped_column(default=3650)

    sensors = relationship("Sensor", back_populates="equipment", lazy="select")  # lazy
    requests = relationship("Request", back_populates="equipment", lazy="select")
