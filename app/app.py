# app/app.py
from datetime import datetime
from typing import Annotated, Optional
from fastapi import FastAPI, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

import schemas
from models import Advertisement
from lifespan import lifespan
from dependencies import get_db_session
from services import add_advertisement_service, get_advertisement_service, update_advertisement_service, \
    delete_advertisement_service, get_advertisement_list_service

app = FastAPI(
    title="Advertisement_FastAPI",
    description="A FastAPI application",
    version="0.0.1",
    lifespan=lifespan,
)

# Создание типа зависимости сессии
SessionDep = Annotated[AsyncSession, Depends(get_db_session)]

@app.post(
    "/advertisement",
    response_model=schemas.CreateAdvertisementResponse,
    summary="Создать новое объявление"
)
async def create_advertisement(
        advertisement_data: schemas.CreateAdvertisementRequest,
        session: SessionDep
):
    new_advertisement =  await add_advertisement_service(session, Advertisement, advertisement_data)
    return schemas.CreateAdvertisementResponse(id=new_advertisement.id)

@app.get(
    "/advertisement/{advertisement_id}",
    response_model=schemas.GetAdvertisementResponse,
    summary="Получить объявление по ID"
)
async def get_advertisement(
        advertisement_id: int,
        session: SessionDep
):
    advertisement = await get_advertisement_service(session, Advertisement, advertisement_id)

    return schemas.GetAdvertisementResponse(**advertisement.adv_dict)


@app.patch(
    "/advertisement/{advertisement_id}",
    response_model=schemas.UpdateAdvertisementResponse,
    summary="Обновить объявление"
)
async def update_advertisement(
        advertisement_id: int,
        update_data: schemas.UpdateAdvertisementRequest,
        session: SessionDep
):
    updated_advertisement = await update_advertisement_service(session, Advertisement, advertisement_id, update_data)
    return schemas.UpdateAdvertisementResponse(**updated_advertisement.adv_dict)


@app.delete(
    "/advertisement/{advertisement_id}",
    response_model=schemas.OKResponse,
    summary="Удалить объявление"
)
async def delete_advertisement(
        advertisement_id: int,
        session: SessionDep
):
    await delete_advertisement_service(session, Advertisement, advertisement_id)
    return schemas.OKResponse()


@app.get(
    "/advertisement",
    response_model=list[schemas.GetAdvertisementResponse],
    summary="Поиск объявлений по поисковому запросу"
)
async def get_advertisement_list(
    session: SessionDep,
    search: Optional[str] = Query(None, description="substring по heading и description"),
    price__gte: Optional[float] = Query(None, ge=0, description="цена не меньше"),
    price__lt: Optional[float] = Query(None, ge=0, description="цена меньше"),
    author: Optional[str] = Query(None, description="точное совпадение по author"),
    created_at__gte: Optional[datetime] = Query(None, description="создано не раньше (ISO 8601)"),
    created_at__lt: Optional[datetime] = Query(None, description="создано раньше (ISO 8601)"),
) -> list[schemas.GetAdvertisementResponse]:

    rows = await get_advertisement_list_service(
        session,
        search=search,
        price__gte=price__gte,
        price__lt=price__lt,
        author=author,
        created_at__gte=created_at__gte,
        created_at__lt=created_at__lt
    )

    return [schemas.GetAdvertisementResponse(**r.adv_dict) for r in rows]
