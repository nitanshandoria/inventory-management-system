from sqlalchemy.orm import Session, joinedload
from typing import List, Optional
from app.models.order import Order, OrderItem
from app.schemas.order import OrderCreate


class OrderRepository:
    def __init__(self, db: Session):
        self.db = db

    def get_all(self, skip: int = 0, limit: int = 100) -> List[Order]:
        return self.db.query(Order).order_by(Order.created_at.desc()).offset(skip).limit(limit).all()

    def get_by_id(self, order_id: int) -> Optional[Order]:
        return (
            self.db.query(Order)
            .options(joinedload(Order.items))
            .filter(Order.id == order_id)
            .first()
        )

    def create(self, order: Order) -> Order:
        self.db.add(order)
        self.db.flush()
        return order

    def add_item(self, item: OrderItem) -> OrderItem:
        self.db.add(item)
        return item

    def delete(self, order: Order) -> None:
        self.db.delete(order)
        self.db.commit()

    def count(self) -> int:
        return self.db.query(Order).count()
