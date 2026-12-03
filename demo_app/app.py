from itertools import count
from typing import Literal

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

app = FastAPI(
    title="Demo E-commerce App",
    version="0.1.0",
    description="Sample shop that the monitoring system will watch.",
)

# Demo data kept in memory (it resets when the server restarts).
PRODUCTS = [
    {"id": 1, "name": "Wireless Mouse", "price": 799.0},
    {"id": 2, "name": "Keyboard", "price": 1499.0},
    {"id": 3, "name": "USB-C Cable", "price": 299.0},
    {"id": 4, "name": "Laptop Stand", "price": 1199.0},
]
USERS = {"demo": "demo123"}  # demo-only login, not a real password
ORDERS: list[dict] = []
_next_order_id = count(1)


class LoginRequest(BaseModel):
    username: str = Field(min_length=1)
    password: str = Field(min_length=1)


class OrderRequest(BaseModel):
    product_id: int
    quantity: int = Field(ge=1, le=10)


class PaymentRequest(BaseModel):
    order_id: int
    method: Literal["card", "upi", "cod"]


@app.get("/products")
def list_products() -> list[dict]:
    return PRODUCTS


@app.post("/login")
def login(request: LoginRequest) -> dict:
    if USERS.get(request.username) != request.password:
        raise HTTPException(status_code=401, detail="Invalid username or password")
    return {"message": "Login successful", "token": "demo-token"}


@app.get("/orders")
def list_orders() -> list[dict]:
    return ORDERS


@app.post("/orders", status_code=201)
def create_order(request: OrderRequest) -> dict:
    product = next((p for p in PRODUCTS if p["id"] == request.product_id), None)
    if product is None:
        raise HTTPException(status_code=404, detail="Product not found")
    order = {
        "id": next(_next_order_id),
        "product_id": product["id"],
        "quantity": request.quantity,
        "total": product["price"] * request.quantity,
        "status": "created",
    }
    ORDERS.append(order)
    return order


@app.post("/payment")
def pay_for_order(request: PaymentRequest) -> dict:
    order = next((o for o in ORDERS if o["id"] == request.order_id), None)
    if order is None:
        raise HTTPException(status_code=404, detail="Order not found")
    if order["status"] == "paid":
        raise HTTPException(status_code=409, detail="Order already paid")
    order["status"] = "paid"
    return {"message": "Payment successful", "order_id": order["id"], "method": request.method}