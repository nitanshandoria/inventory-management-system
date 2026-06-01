from typing import List, Optional
from fastapi import HTTPException, status
from app.repositories.product_repository import ProductRepository
from app.schemas.product import ProductCreate, ProductUpdate, ProductResponse
from app.models.product import Product


class ProductService:
    def __init__(self, repo: ProductRepository):
        self.repo = repo

    def get_all(self, skip: int = 0, limit: int = 100, search: Optional[str] = None) -> List[Product]:
        return self.repo.get_all(skip=skip, limit=limit, search=search)

    def get_by_id(self, product_id: int) -> Product:
        product = self.repo.get_by_id(product_id)
        if not product:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Product {product_id} not found")
        return product

    def create(self, product_data: ProductCreate) -> Product:
        existing = self.repo.get_by_sku(product_data.sku)
        if existing:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Product with SKU '{product_data.sku}' already exists"
            )
        return self.repo.create(product_data)

    def update(self, product_id: int, update_data: ProductUpdate) -> Product:
        product = self.get_by_id(product_id)
        if update_data.sku and update_data.sku != product.sku:
            existing = self.repo.get_by_sku(update_data.sku)
            if existing:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=f"Product with SKU '{update_data.sku}' already exists"
                )
        return self.repo.update(product, update_data)

    def delete(self, product_id: int) -> None:
        product = self.get_by_id(product_id)
        self.repo.delete(product)

    def get_low_stock(self, threshold: int = 10) -> List[Product]:
        return self.repo.get_low_stock(threshold)

    def count(self) -> int:
        return self.repo.count()
