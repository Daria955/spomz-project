from sqlalchemy import ForeignKey, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.db.base import Base
from app.models.mixins import OwnershipMixin, TimestampMixin


class Task(Base, TimestampMixin, OwnershipMixin):
    __tablename__ = "tasks"

    id: Mapped[int] = mapped_column(primary_key=True)
    request_id: Mapped[int | None] = mapped_column(ForeignKey("requests.id", ondelete="CASCADE"), nullable=True)
    master_id: Mapped[int] = mapped_column(ForeignKey("users.id"), nullable=False)
    status: Mapped[str] = mapped_column(String(50), default="Назначена")
    comment: Mapped[str | None] = mapped_column(Text, nullable=True)
    title: Mapped[str] = mapped_column(String(255), default="Задача на обслуживание")

    request = relationship("Request", back_populates="tasks", lazy="joined")
    master = relationship("User", back_populates="assigned_tasks", foreign_keys=[master_id], lazy="joined")
    reports = relationship("Report", back_populates="task", lazy="select")
