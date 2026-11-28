# app/schemas.py
from datetime import datetime
from typing import Optional

from pydantic import BaseModel


class CreateAdvertisementRequest(BaseModel):
    """Схема запроса для создания объявления"""
    heading: str
    description: str
    price: float
    author: str


class CreateAdvertisementResponse(BaseModel):
    """Схема ответа при создании объявления"""
    id: int


class GetAdvertisementResponse(BaseModel):
    """Схема ответа при получении объявления"""
    id: int
    heading: str
    description: str
    price: float
    author: str
    created_at: Optional[datetime] = None


class UpdateAdvertisementRequest(BaseModel):
    """Схема запроса для изменения объявления"""
    heading: Optional[str] = None
    description: Optional[str]  = None
    price: Optional[float] = None


class UpdateAdvertisementResponse(BaseModel):
    """Схема ответа при изменении объявления"""
    id: int
    heading: str
    description: str
    price: float
    author: str
    created_at: Optional[datetime] = None


class OKResponse(BaseModel):
    """Схема ответа при удалении объявления"""
    status: str = "ok"
