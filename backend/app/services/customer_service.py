from typing import List, Optional
from fastapi import HTTPException, status
from app.repositories.customer_repository import CustomerRepository
from app.schemas.customer import CustomerCreate
from app.models.customer import Customer


class CustomerService:
    def __init__(self, repo: CustomerRepository):
        self.repo = repo

    def get_all(self, skip: int = 0, limit: int = 100, search: Optional[str] = None) -> List[Customer]:
        return self.repo.get_all(skip=skip, limit=limit, search=search)

    def get_by_id(self, customer_id: int) -> Customer:
        customer = self.repo.get_by_id(customer_id)
        if not customer:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Customer {customer_id} not found")
        return customer

    def create(self, customer_data: CustomerCreate) -> Customer:
        existing = self.repo.get_by_email(customer_data.email)
        if existing:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Customer with email '{customer_data.email}' already exists"
            )
        return self.repo.create(customer_data)

    def delete(self, customer_id: int) -> None:
        customer = self.get_by_id(customer_id)
        self.repo.delete(customer)

    def count(self) -> int:
        return self.repo.count()
