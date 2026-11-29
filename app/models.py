# app/models.py
from datetime import datetime

from sqlalchemy import String, DateTime, Float, func
from sqlalchemy.orm import Mapped, mapped_column

from database import Base


class Advertisement(Base):
    """Модель объявлений"""
    __tablename__ = "advertisements"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    title: Mapped[str] = mapped_column(String(200), nullable=False)
    description: Mapped[str] = mapped_column(nullable=False)
    price: Mapped[float] = mapped_column(Float, nullable=False)
    author: Mapped[str] = mapped_column(nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )

    @property
    def id_dict(self) -> dict:
        """Словарь с идентификатором ORM-объекта."""
        return {"id": self.id}

    @property
    def adv_dict(self) -> dict:
        """Словарь с основными полями ORM-объекта для API-ответов."""
        return {
            "id": self.id,
            "title": self.title,
            "description": self.description,
            "price": self.price,
            "author": self.author,
            "created_at": self.created_at,
        }
