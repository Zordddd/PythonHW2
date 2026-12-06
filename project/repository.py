from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from models import User, Product, Order, OrderItem


def get_user(db: Session, user_id: int):
    return db.get(User, user_id)


def get_users(db: Session):
    return db.scalars(select(User)).all()


def create_user(db: Session, data: dict):
    obj = User(**data)
    db.add(obj)
    db.commit()
    db.refresh(obj)
    return obj


def update_user(db: Session, obj: User, data: dict):
    for key, value in data.items():
        if value is not None:
            setattr(obj, key, value)
    db.commit()
    db.refresh(obj)
    return obj


def delete_user(db: Session, obj: User):
    db.delete(obj)
    db.commit()


def get_product(db: Session, product_id: int):
    return db.get(Product, product_id)


def get_products(db: Session, min_price: float | None = None):
    stmt = select(Product)
    if min_price is not None:
        stmt = stmt.where(Product.price >= min_price)
    return db.scalars(stmt).all()


def create_product(db: Session, data: dict):
    obj = Product(**data)
    db.add(obj)
    db.commit()
    db.refresh(obj)
    return obj


def update_product(db: Session, obj: Product, data: dict):
    for key, value in data.items():
        if value is not None:
            setattr(obj, key, value)
    db.commit()
    db.refresh(obj)
    return obj


def delete_product(db: Session, obj: Product):
    db.delete(obj)
    db.commit()


def get_order(db: Session, order_id: int):
    stmt = select(Order).options(selectinload(Order.items)).where(Order.id == order_id)
    return db.scalars(stmt).first()


def get_orders(db: Session):
    stmt = select(Order).options(selectinload(Order.items))
    return db.scalars(stmt).all()


def create_order(db: Session, user_id: int, items: list[dict]):
    obj = Order(user_id=user_id, items=[OrderItem(**item) for item in items])
    db.add(obj)
    db.commit()
    return get_order(db, obj.id)


def update_order(db: Session, obj: Order, data: dict):
    if data.get("user_id") is not None:
        obj.user_id = data["user_id"]
    if data.get("items") is not None:
        obj.items = [OrderItem(**item) for item in data["items"]]
    db.commit()
    return get_order(db, obj.id)


def delete_order(db: Session, obj: Order):
    db.delete(obj)
    db.commit()
