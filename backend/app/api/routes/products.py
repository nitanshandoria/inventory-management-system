from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from app.database.base import get_db
from app.repositories.product_repository import ProductRepository
from app.services.product_service import ProductService
from app.schemas.product import ProductCreate, ProductUpdate, ProductResponse

router = APIRouter(prefix="/products", tags=["Products"])


def get_service(db: Session = Depends(get_db)) -> ProductService:
    return ProductService(ProductRepository(db))


@router.get("", response_model=List[ProductResponse])
def list_products(
    skip: int = 0,
    limit: int = 100,
    search: Optional[str] = Query(None),
    service: ProductService = Depends(get_service),
):
    return service.get_all(skip=skip, limit=limit, search=search)


@router.post("", response_model=ProductResponse, status_code=201)
def create_product(data: ProductCreate, service: ProductService = Depends(get_service)):
    return service.create(data)


@router.get("/{product_id}", response_model=ProductResponse)
def get_product(product_id: int, service: ProductService = Depends(get_service)):
    return service.get_by_id(product_id)


@router.put("/{product_id}", response_model=ProductResponse)
def update_product(product_id: int, data: ProductUpdate, service: ProductService = Depends(get_service)):
    return service.update(product_id, data)


@router.delete("/{product_id}", status_code=204)
def delete_product(product_id: int, service: ProductService = Depends(get_service)):
    service.delete(product_id)
