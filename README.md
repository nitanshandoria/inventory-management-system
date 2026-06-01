# InvenTrack — Inventory & Order Management System

A production-ready full-stack application for managing products, customers, and orders — fully containerized with Docker and deployable to free-tier cloud platforms.

---

## Features

- **Product Management** — Create, read, update, delete products with SKU uniqueness enforcement
- **Customer Management** — Manage customers with unique email validation
- **Order Management** — Create orders with automatic inventory deduction and total calculation
- **Dashboard** — Live stats: total products, customers, orders, and low-stock alerts
- **Business Logic** — Insufficient stock protection, DB transactions, rollback on failure
- **Fully Containerized** — Docker + Docker Compose for one-command local setup
- **REST API** — FastAPI with automatic Swagger docs at `/docs`

---

## Tech Stack

| Layer | Technology |
|-------|-----------|
| Backend | Python 3.12, FastAPI, SQLAlchemy ORM |
| Frontend | React (Vite), Material UI, Axios |
| Database | PostgreSQL 16 |
| Container | Docker, Docker Compose |
| Backend Deploy | Render |
| Frontend Deploy | Vercel |

---

## Architecture

```
┌─────────────────────────────────────────┐
│              Docker Compose             │
│                                         │
│  ┌──────────┐   ┌──────────┐   ┌──────┐ │
│  │ Frontend │──▶│ Backend  │──▶│  DB  │ │
│  │  :3000   │   │  :8000   │   │ :5432│ │
│  │  React   │   │  FastAPI │   │ PG16 │ │
│  └──────────┘   └──────────┘   └──────┘ │
└─────────────────────────────────────────┘

Backend Layers:
  API Routes → Services → Repositories → Models → PostgreSQL
```

---

## Quick Start (Docker)

### 1. Clone the repository

```bash
git clone https://github.com/yourusername/inventory-system.git
cd inventory-system
```

### 2. Configure environment

```bash
cp .env.example .env
# Edit .env if needed (defaults work out of the box)
```

### 3. Run with Docker Compose

```bash
docker compose up --build
```

### 4. Access the app

| Service | URL |
|---------|-----|
| Frontend | http://localhost:3000 |
| Backend API | http://localhost:8000 |
| API Docs (Swagger) | http://localhost:8000/docs |
| API Docs (ReDoc) | http://localhost:8000/redoc |

---

## Local Development (without Docker)

### Backend

```bash
cd backend

# Create virtual environment
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Configure environment
cp .env.example .env
# Set DATABASE_URL to your local PostgreSQL

# Run development server
uvicorn app.main:app --reload --port 8000
```

### Frontend

```bash
cd frontend

# Install dependencies
npm install

# Configure environment
cp .env.example .env
# VITE_API_URL=http://localhost:8000/api

# Run development server
npm run dev
```

---

## Environment Variables

### Root `.env` (Docker Compose)

| Variable | Default | Description |
|----------|---------|-------------|
| `POSTGRES_USER` | `postgres` | DB username |
| `POSTGRES_PASSWORD` | `postgres` | DB password |
| `POSTGRES_DB` | `inventory_db` | DB name |
| `SECRET_KEY` | — | Backend secret key |
| `DEBUG` | `false` | Debug mode |
| `ALLOWED_ORIGINS` | `http://localhost:3000` | CORS origins |
| `VITE_API_URL` | `http://localhost:8000/api` | Frontend API base URL |

### Backend `.env`

| Variable | Description |
|----------|-------------|
| `DATABASE_URL` | Full PostgreSQL connection string |
| `SECRET_KEY` | Secret key for the application |
| `ALLOWED_ORIGINS` | Comma-separated list of allowed CORS origins |

---

## API Documentation

### Products

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/products` | List all products (supports `?search=`) |
| POST | `/api/products` | Create a product |
| GET | `/api/products/{id}` | Get product by ID |
| PUT | `/api/products/{id}` | Update product |
| DELETE | `/api/products/{id}` | Delete product |

**Create/Update Product Payload:**
```json
{
  "name": "Widget Pro",
  "sku": "WGT-001",
  "price": 29.99,
  "quantity": 100
}
```

### Customers

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/customers` | List all customers (supports `?search=`) |
| POST | `/api/customers` | Create a customer |
| GET | `/api/customers/{id}` | Get customer by ID |
| DELETE | `/api/customers/{id}` | Delete customer |

**Create Customer Payload:**
```json
{
  "full_name": "Jane Doe",
  "email": "jane@example.com",
  "phone": "+1-555-0123"
}
```

### Orders

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/orders` | List all orders |
| POST | `/api/orders` | Create an order |
| GET | `/api/orders/{id}` | Get order with items |
| DELETE | `/api/orders/{id}` | Cancel/delete order |

**Create Order Payload:**
```json
{
  "customer_id": 1,
  "items": [
    { "product_id": 1, "quantity": 2 },
    { "product_id": 3, "quantity": 1 }
  ]
}
```

### Dashboard

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/dashboard/stats` | Summary stats + low stock |

### Health

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/health` | Health check |

---

## Running Tests

```bash
cd backend

# Install test deps (already in requirements.txt)
pip install -r requirements.txt

# Run tests
pytest tests/ -v
```

Tests cover:
- Health endpoint
- Product CRUD + SKU uniqueness + negative quantity validation
- Customer CRUD + email uniqueness
- Order creation with inventory deduction
- Insufficient stock rejection
- Order deletion with stock restoration

---

## Deployment

### Backend → Render

1. Push your code to GitHub
2. Go to [render.com](https://render.com) → New → Web Service
3. Connect your GitHub repo, select the `backend` folder
4. Set:
   - **Build Command:** `pip install -r requirements.txt`
   - **Start Command:** `uvicorn app.main:app --host 0.0.0.0 --port $PORT`
5. Add a **PostgreSQL** database in Render and link it
6. Set environment variables:
   ```
   DATABASE_URL=<from Render PostgreSQL>
   SECRET_KEY=<generate a random string>
   ALLOWED_ORIGINS=https://your-app.vercel.app
   ```

### Frontend → Vercel

1. Go to [vercel.com](https://vercel.com) → New Project
2. Import your GitHub repo, set **Root Directory** to `frontend`
3. Framework: **Vite**
4. Set environment variable:
   ```
   VITE_API_URL=https://your-backend.onrender.com/api
   ```
5. Deploy

### Docker Hub (Backend Image)

```bash
# Build image
docker build -t yourdockerhubuser/inventory-backend:latest ./backend

# Push to Docker Hub
docker login
docker push yourdockerhubuser/inventory-backend:latest
```

---

## Project Structure

```
inventory-system/
├── docker-compose.yml
├── .env.example
├── .gitignore
│
├── backend/
│   ├── app/
│   │   ├── api/routes/        # FastAPI route handlers
│   │   ├── models/            # SQLAlchemy ORM models
│   │   ├── schemas/           # Pydantic request/response schemas
│   │   ├── services/          # Business logic layer
│   │   ├── repositories/      # Database query layer
│   │   ├── database/          # DB engine + session
│   │   ├── core/              # Config, settings
│   │   └── main.py            # FastAPI app entry point
│   ├── tests/
│   ├── requirements.txt
│   ├── Dockerfile
│   └── render.yaml
│
└── frontend/
    ├── src/
    │   ├── pages/             # Dashboard, Products, Customers, Orders
    │   ├── layouts/           # App shell with sidebar
    │   ├── services/          # Axios API service layer
    │   └── App.jsx
    ├── Dockerfile
    ├── nginx.conf
    └── vercel.json
```

---

## Screenshots

_Add screenshots of Dashboard, Products, Customers, and Orders pages here._

---

## License

MIT
