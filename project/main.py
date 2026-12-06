import time

from fastapi import Depends, FastAPI, HTTPException, Query, Request
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

import repository as repo
from database import Base, engine, get_db
from schemas import (
    UserCreate, UserUpdate, UserResponse,
    ProductCreate, ProductUpdate, ProductResponse,
    OrderCreate, OrderUpdate, OrderResponse,
)

Base.metadata.create_all(bind=engine)

app = FastAPI(title="Online Store API")


@app.middleware("http")
async def add_process_time(request: Request, call_next):
    start = time.perf_counter()
    response = await call_next(request)
    response.headers["X-Process-Time"] = str(time.perf_counter() - start)
    return response


def not_found(entity: str):
    raise HTTPException(status_code=404, detail=f"{entity} not found")


def check_user(db: Session, user_id: int):
    if repo.get_user(db, user_id) is None:
        raise HTTPException(status_code=404, detail="User not found")


def check_products(db: Session, items: list[dict]):
    for item in items:
        if repo.get_product(db, item["product_id"]) is None:
            raise HTTPException(
                status_code=404,
                detail=f"Product {item['product_id']} not found",
            )


@app.post("/users", response_model=UserResponse, status_code=201)
def create_user(data: UserCreate, db: Session = Depends(get_db)):
    return repo.create_user(db, data.model_dump())


@app.get("/users", response_model=list[UserResponse])
def read_users(db: Session = Depends(get_db)):
    return repo.get_users(db)


@app.get("/users/{id}", response_model=UserResponse)
def read_user(id: int, db: Session = Depends(get_db)):
    obj = repo.get_user(db, id)
    if obj is None:
        not_found("User")
    return obj


@app.patch("/users/{id}", response_model=UserResponse)
def update_user(id: int, data: UserUpdate, db: Session = Depends(get_db)):
    obj = repo.get_user(db, id)
    if obj is None:
        not_found("User")
    return repo.update_user(db, obj, data.model_dump(exclude_unset=True))


@app.delete("/users/{id}", status_code=204)
def delete_user(id: int, db: Session = Depends(get_db)):
    obj = repo.get_user(db, id)
    if obj is None:
        not_found("User")
    repo.delete_user(db, obj)


@app.post("/products", response_model=ProductResponse, status_code=201)
def create_product(data: ProductCreate, db: Session = Depends(get_db)):
    return repo.create_product(db, data.model_dump())


@app.get("/products", response_model=list[ProductResponse])
def read_products(
    min_price: float | None = Query(default=None, gt=0),
    db: Session = Depends(get_db),
):
    return repo.get_products(db, min_price)


@app.get("/products/{id}", response_model=ProductResponse)
def read_product(id: int, db: Session = Depends(get_db)):
    obj = repo.get_product(db, id)
    if obj is None:
        not_found("Product")
    return obj


@app.patch("/products/{id}", response_model=ProductResponse)
def update_product(id: int, data: ProductUpdate, db: Session = Depends(get_db)):
    obj = repo.get_product(db, id)
    if obj is None:
        not_found("Product")
    return repo.update_product(db, obj, data.model_dump(exclude_unset=True))


@app.delete("/products/{id}", status_code=204)
def delete_product(id: int, db: Session = Depends(get_db)):
    obj = repo.get_product(db, id)
    if obj is None:
        not_found("Product")
    try:
        repo.delete_product(db, obj)
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=409, detail="Product is used in an order")


@app.post("/orders", response_model=OrderResponse, status_code=201)
def create_order(data: OrderCreate, db: Session = Depends(get_db)):
    check_user(db, data.user_id)
    items = [item.model_dump() for item in data.items]
    check_products(db, items)
    return repo.create_order(db, data.user_id, items)


@app.get("/orders", response_model=list[OrderResponse])
def read_orders(db: Session = Depends(get_db)):
    return repo.get_orders(db)


@app.get("/orders/{id}", response_model=OrderResponse)
def read_order(id: int, db: Session = Depends(get_db)):
    obj = repo.get_order(db, id)
    if obj is None:
        not_found("Order")
    return obj


@app.patch("/orders/{id}", response_model=OrderResponse)
def update_order(id: int, data: OrderUpdate, db: Session = Depends(get_db)):
    obj = repo.get_order(db, id)
    if obj is None:
        not_found("Order")
    changes = data.model_dump(exclude_unset=True)
    if changes.get("user_id") is not None:
        check_user(db, changes["user_id"])
    if "items" in changes and changes["items"] is not None:
        check_products(db, changes["items"])
    return repo.update_order(db, obj, changes)


@app.delete("/orders/{id}", status_code=204)
def delete_order(id: int, db: Session = Depends(get_db)):
    obj = repo.get_order(db, id)
    if obj is None:
        not_found("Order")
    repo.delete_order(db, obj)
