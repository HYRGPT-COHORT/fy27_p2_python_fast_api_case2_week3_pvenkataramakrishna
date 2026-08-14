from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from app.models.order import Order


def create(db: Session, order: Order) -> Order:
    db.add(order)
    db.commit()
    db.refresh(order)
    return order


def get_by_user(db: Session, user_id: int) -> list[Order]:
    return list(db.scalars(select(Order).where(Order.user_id == user_id)).all())


def get_by_id(db: Session, order_id: int) -> Order | None:
    statement = select(Order).options(selectinload(Order.details)).where(Order.id == order_id)
    return db.scalar(statement)