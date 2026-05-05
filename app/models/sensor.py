from sqlalchemy import ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.db.base import Base


class Sensor(Base):
    __tablename__ = "sensors"

    id: Mapped[int] = mapped_column(primary_key=True)
    equipment_id: Mapped[int] = mapped_column(ForeignKey("equipment.id", ondelete="CASCADE"))
    sensor_type_id: Mapped[int] = mapped_column(ForeignKey("sensor_types.id"))
    name: Mapped[str] = mapped_column(String(50), nullable=False)

    equipment = relationship("Equipment", back_populates="sensors")
    sensor_type = relationship("SensorType", back_populates="sensors", lazy="joined")
    data = relationship("SensorData", back_populates="sensor", lazy="select")
