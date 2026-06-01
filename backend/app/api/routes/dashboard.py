from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.database.base import get_db
from app.repositories.product_repository import ProductRepository
from app.repositories.customer_repository import CustomerRepository
from app.repositories.order_repository import OrderRepository

router = APIRouter(prefix="/dashboard", tags=["Dashboard"])


@router.get("/stats")
def get_stats(db: Session = Depends(get_db)):
    product_repo = ProductRepository(db)
    customer_repo = CustomerRepository(db)
    order_repo = OrderRepository(db)

    low_stock = product_repo.get_low_stock(threshold=10)

    return {
        "total_products": product_repo.count(),
        "total_customers": customer_repo.count(),
        "total_orders": order_repo.count(),
        "low_stock_count": len(low_stock),
        "low_stock_products": [
            {"id": p.id, "name": p.name, "sku": p.sku, "quantity": p.quantity}
            for p in low_stock
        ],
    }
