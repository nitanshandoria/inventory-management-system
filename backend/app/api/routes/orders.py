from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from typing import List
from app.database.base import get_db
from app.services.order_service import OrderService
from app.schemas.order import OrderCreate, OrderResponse, OrderListResponse

router = APIRouter(prefix="/orders", tags=["Orders"])


def get_service(db: Session = Depends(get_db)) -> OrderService:
    return OrderService(db)


@router.get("", response_model=List[OrderListResponse])
def list_orders(skip: int = 0, limit: int = 100, service: OrderService = Depends(get_service)):
    return service.get_all(skip=skip, limit=limit)


@router.post("", response_model=OrderResponse, status_code=201)
def create_order(data: OrderCreate, service: OrderService = Depends(get_service)):
    return service.create(data)


@router.get("/{order_id}", response_model=OrderResponse)
def get_order(order_id: int, service: OrderService = Depends(get_service)):
    return service.get_by_id(order_id)


@router.delete("/{order_id}", status_code=204)
def delete_order(order_id: int, service: OrderService = Depends(get_service)):
    service.delete(order_id)
