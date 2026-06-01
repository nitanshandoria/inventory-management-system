import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.main import app
from app.database.base import Base, get_db

SQLALCHEMY_DATABASE_URL = "sqlite:///./test.db"
engine = create_engine(SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False})
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def override_get_db():
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()


app.dependency_overrides[get_db] = override_get_db


@pytest.fixture(autouse=True)
def setup_db():
    Base.metadata.create_all(bind=engine)
    yield
    Base.metadata.drop_all(bind=engine)


client = TestClient(app)


# ── Health ──────────────────────────────────────────────
def test_health():
    r = client.get("/health")
    assert r.status_code == 200
    assert r.json()["status"] == "healthy"


# ── Products ─────────────────────────────────────────────
def test_create_product():
    r = client.post("/api/products", json={"name": "Widget", "sku": "WDG-001", "price": 9.99, "quantity": 50})
    assert r.status_code == 201
    data = r.json()
    assert data["sku"] == "WDG-001"
    assert data["quantity"] == 50


def test_duplicate_sku():
    client.post("/api/products", json={"name": "Widget", "sku": "WDG-001", "price": 9.99, "quantity": 50})
    r = client.post("/api/products", json={"name": "Widget2", "sku": "WDG-001", "price": 5.00, "quantity": 10})
    assert r.status_code == 400


def test_negative_quantity():
    r = client.post("/api/products", json={"name": "Bad", "sku": "BAD-001", "price": 5.00, "quantity": -1})
    assert r.status_code == 422


def test_get_products():
    client.post("/api/products", json={"name": "Item A", "sku": "A-001", "price": 5.00, "quantity": 10})
    r = client.get("/api/products")
    assert r.status_code == 200
    assert len(r.json()) == 1


def test_update_product():
    r = client.post("/api/products", json={"name": "Widget", "sku": "WDG-001", "price": 9.99, "quantity": 50})
    pid = r.json()["id"]
    r2 = client.put(f"/api/products/{pid}", json={"price": 14.99})
    assert r2.status_code == 200
    assert r2.json()["price"] == 14.99


def test_delete_product():
    r = client.post("/api/products", json={"name": "Del", "sku": "DEL-001", "price": 1.00, "quantity": 5})
    pid = r.json()["id"]
    assert client.delete(f"/api/products/{pid}").status_code == 204
    assert client.get(f"/api/products/{pid}").status_code == 404


# ── Customers ────────────────────────────────────────────
def test_create_customer():
    r = client.post("/api/customers", json={"full_name": "Alice Smith", "email": "alice@test.com", "phone": "555-1234"})
    assert r.status_code == 201
    assert r.json()["email"] == "alice@test.com"


def test_duplicate_email():
    client.post("/api/customers", json={"full_name": "Alice", "email": "a@test.com"})
    r = client.post("/api/customers", json={"full_name": "Bob", "email": "a@test.com"})
    assert r.status_code == 400


def test_delete_customer():
    r = client.post("/api/customers", json={"full_name": "Del User", "email": "del@test.com"})
    cid = r.json()["id"]
    assert client.delete(f"/api/customers/{cid}").status_code == 204


# ── Orders ───────────────────────────────────────────────
def _seed():
    product = client.post("/api/products", json={"name": "Widget", "sku": "WDG-001", "price": 10.00, "quantity": 100}).json()
    customer = client.post("/api/customers", json={"full_name": "Bob Jones", "email": "bob@test.com"}).json()
    return product, customer


def test_create_order():
    product, customer = _seed()
    r = client.post("/api/orders", json={"customer_id": customer["id"], "items": [{"product_id": product["id"], "quantity": 3}]})
    assert r.status_code == 201
    data = r.json()
    assert data["total_amount"] == 30.0
    # Stock should be reduced
    p = client.get(f"/api/products/{product['id']}").json()
    assert p["quantity"] == 97


def test_insufficient_stock():
    product, customer = _seed()
    r = client.post("/api/orders", json={"customer_id": customer["id"], "items": [{"product_id": product["id"], "quantity": 999}]})
    assert r.status_code == 400


def test_delete_order_restores_stock():
    product, customer = _seed()
    order = client.post("/api/orders", json={"customer_id": customer["id"], "items": [{"product_id": product["id"], "quantity": 10}]}).json()
    client.delete(f"/api/orders/{order['id']}")
    p = client.get(f"/api/products/{product['id']}").json()
    assert p["quantity"] == 100  # restored
