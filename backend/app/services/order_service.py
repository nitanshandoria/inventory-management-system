from typing import List
from fastapi import HTTPException, status
from sqlalchemy.orm import Session
from app.repositories.order_repository import OrderRepository
from app.repositories.product_repository import ProductRepository
from app.repositories.customer_repository import CustomerRepository
from app.schemas.order import OrderCreate
from app.models.order import Order, OrderItem


class OrderService:
    def __init__(self, db: Session):
        self.db = db
        self.order_repo = OrderRepository(db)
        self.product_repo = ProductRepository(db)
        self.customer_repo = CustomerRepository(db)

    def get_all(self, skip: int = 0, limit: int = 100) -> List[Order]:
        return self.order_repo.get_all(skip=skip, limit=limit)

    def get_by_id(self, order_id: int) -> Order:
        order = self.order_repo.get_by_id(order_id)
        if not order:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Order {order_id} not found")
        return order

    def create(self, order_data: OrderCreate) -> Order:
        # Validate customer
        customer = self.customer_repo.get_by_id(order_data.customer_id)
        if not customer:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Customer {order_data.customer_id} not found")

        # Validate all products and stock
        product_map = {}
        for item in order_data.items:
            product = self.product_repo.get_by_id(item.product_id)
            if not product:
                raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Product {item.product_id} not found")
            if product.quantity < item.quantity:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=f"Insufficient stock for '{product.name}'. Available: {product.quantity}, Requested: {item.quantity}"
                )
            product_map[item.product_id] = product

        try:
            # Create order
            order = Order(customer_id=order_data.customer_id, total_amount=0.0)
            self.order_repo.create(order)

            total = 0.0
            for item_data in order_data.items:
                product = product_map[item_data.product_id]
                unit_price = product.price
                order_item = OrderItem(
                    order_id=order.id,
                    product_id=item_data.product_id,
                    quantity=item_data.quantity,
                    unit_price=unit_price,
                )
                self.order_repo.add_item(order_item)
                # Deduct inventory
                product.quantity -= item_data.quantity
                total += unit_price * item_data.quantity

            order.total_amount = round(total, 2)
            self.db.commit()
            self.db.refresh(order)
            return order

        except HTTPException:
            self.db.rollback()
            raise
        except Exception as e:
            self.db.rollback()
            raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=str(e))

    def delete(self, order_id: int) -> None:
        order = self.get_by_id(order_id)
        # Restore inventory
        for item in order.items:
            product = self.product_repo.get_by_id(item.product_id)
            if product:
                product.quantity += item.quantity
        self.order_repo.delete(order)

    def count(self) -> int:
        return self.order_repo.count()
