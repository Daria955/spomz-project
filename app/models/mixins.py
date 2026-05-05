from sqlalchemy import Column, DateTime, ForeignKey, func
from sqlalchemy.orm import declared_attr


class TimestampMixin:
    created_at = Column(DateTime, server_default=func.now(), nullable=False)
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now(), nullable=False)


class OwnershipMixin:
    @declared_attr
    def created_by_user_id(cls):
        return Column(ForeignKey("users.id"), nullable=True)
