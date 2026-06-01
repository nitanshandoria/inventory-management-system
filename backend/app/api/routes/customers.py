from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from app.database.base import get_db
from app.repositories.customer_repository import CustomerRepository
from app.services.customer_service import CustomerService
from app.schemas.customer import CustomerCreate, CustomerResponse

router = APIRouter(prefix="/customers", tags=["Customers"])


def get_service(db: Session = Depends(get_db)) -> CustomerService:
    return CustomerService(CustomerRepository(db))


@router.get("", response_model=List[CustomerResponse])
def list_customers(
    skip: int = 0,
    limit: int = 100,
    search: Optional[str] = Query(None),
    service: CustomerService = Depends(get_service),
):
    return service.get_all(skip=skip, limit=limit, search=search)


@router.post("", response_model=CustomerResponse, status_code=201)
def create_customer(data: CustomerCreate, service: CustomerService = Depends(get_service)):
    return service.create(data)


@router.get("/{customer_id}", response_model=CustomerResponse)
def get_customer(customer_id: int, service: CustomerService = Depends(get_service)):
    return service.get_by_id(customer_id)


@router.delete("/{customer_id}", status_code=204)
def delete_customer(customer_id: int, service: CustomerService = Depends(get_service)):
    service.delete(customer_id)
