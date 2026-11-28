# app/models.py
from sqlalchemy import Column, Integer, String, DateTime, func, Float
from database import Base


class Advertisement(Base):
    """Модель объявлений"""
    __tablename__ = "advertisements"

    id = Column(Integer, primary_key=True, index=True)
    heading = Column(String(200), nullable=False)
    description = Column(String, nullable=False)
    price = Column(Float, nullable=False)
    author = Column(String, nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    @property
    def id_dict(self):
        """Словарь с идентификатором ORM-объекта."""
        return {"id": self.id}

    @property
    def adv_dict(self):
        """Словарь с основными полями ORM-объекта для API-ответов."""
        return {
            "id": self.id,
            "heading": self.heading,
            "description": self.description,
            "price": self.price,
            "author": self.author,
            "created_at": self.created_at
        }
