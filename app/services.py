# app/services.py
from datetime import datetime
from typing import Optional

from fastapi import HTTPException, status, Query
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession
from asyncpg.exceptions import UniqueViolationError
from sqlalchemy.orm import class_mapper

import schemas
from models import Advertisement


async def add_advertisement_service(
        session: AsyncSession,
        orm_model: type[Advertisement],
        advertisement_data: schemas.CreateAdvertisementRequest
) -> Advertisement:
    """Универсальная функция для добавления записи в БД"""
    new_advertisement = orm_model(**advertisement_data.model_dump())
    session.add(new_advertisement)
    try:
        await session.commit()
        await session.refresh(new_advertisement)
        return new_advertisement
    except IntegrityError as e:
        await session.rollback()
        # Проверка на ошибку нарушения уникальности (код 23505 PostgreSQL)
        if isinstance(e.orig, UniqueViolationError) and e.orig == '23505':
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail=f'Posting {new_advertisement.id} already exists'
            )
        else:
            # Если это другая ошибка целостности, пробрасываем ее дальше
            raise e

async def get_advertisement_service(
        session: AsyncSession,
        orm_model: type[Advertisement],
        advertisement_id: int
) -> Advertisement:
    """
    Получает запись по ID или выбрасывает 404.
    """
    stmt = select(orm_model).where(orm_model.id == advertisement_id)
    result = await session.execute(stmt)
    advertisement = result.scalar_one_or_none()
    if not advertisement:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"{orm_model.__name__} with id {advertisement_id} not found"
        )
    return advertisement


async def update_advertisement_service(
        session: AsyncSession,
        orm_model: type[Advertisement],
        advertisement_id: int,
        update_data: schemas.UpdateAdvertisementRequest
) -> Advertisement:
    """
    Обновляет объявление
    """
    advertisement = await get_advertisement_service(session, orm_model, advertisement_id)

    # # Преобразуем update_data в словарь, исключая поля со значением None
    update_dict = update_data.model_dump(exclude_unset=True)

    for key, value in update_dict.items():
        setattr(advertisement, key, value)

    await session.commit()
    await session.refresh(advertisement)
    return advertisement


async def delete_advertisement_service(
        session: AsyncSession,
        orm_model: type[Advertisement],
        advertisement_id: int
) -> None:
    """
    Удаляет запись.
    """
    advertisement = await get_advertisement_service(session, orm_model, advertisement_id)
    await session.delete(advertisement)
    await session.commit()

# def _advertisement_to_dict(obj: Advertisement) -> dict:
#     return {c.key: getattr(obj, c.key) for c in class_mapper(Advertisement).columns}


async def get_advertisement_list_service(
        session,
        search: Optional[str] = Query(None, description="substring по heading и description, без учёта регистра"),
        price__gte: Optional[float] = Query(None, ge=0, description="цена не меньше (ISO 8601)"),
        price__lt: Optional[float] = Query(None, ge=0, description="цена не больше (ISO 8601)"),
        author: Optional[str] = Query(None, description="точное совпадение по author"),
        created_at__gte: Optional[datetime] = Query(None, description="создано не раньше (ISO 8601)"),
        created_at__lt: Optional[datetime] = Query(None, description="создано раньше (ISO 8601)"),
):
    """Вернуть список объявлений, отфильтрованных по query-параметрам."""
    stmt = select(Advertisement)

    if search:
        pattern = f"%{search}%"
        stmt = stmt.where(
            (Advertisement.heading.ilike(pattern)) | (Advertisement.description.ilike(pattern))
        )

    if price__gte is not None:
        stmt = stmt.where(Advertisement.price >= price__gte)

    if price__lt is not None:
        stmt = stmt.where(Advertisement.price < price__lt)

    if author is not None:
        stmt = stmt.where(Advertisement.author == author)

    if created_at__gte is not None:
        stmt = stmt.where(Advertisement.created_at >= created_at__gte)

    if created_at__lt is not None:
        stmt = stmt.where(Advertisement.created_at < created_at__lt)

    rows = (await session.scalars(stmt)).all()

    return rows
