# BookStore Microservices Design

## Overview
Decompose a monolithic BookStore into 12 microservices using Django REST Framework, with REST inter-service calls, Docker Compose, and independent databases.

## Architecture

### Services & Ports
| Service | Port | Database | Role |
|---|---|---|---|
| api-gateway | 8000 | None | Route requests to services |
| customer-service | 8001 | SQLite | Customer registration & management |
| staff-service | 8002 | SQLite | Staff management |
| manager-service | 8003 | SQLite | Manager + proxy to staff/book |
| catalog-service | 8004 | None | Read-only proxy to book-service |
| book-service | 8005 | SQLite | Book CRUD |
| cart-service | 8006 | SQLite | Cart management |
| order-service | 8007 | SQLite | Order orchestration |
| pay-service | 8008 | SQLite | Payment processing |
| ship-service | 8009 | SQLite | Shipping management |
| comment-rate-service | 8010 | SQLite | Reviews & ratings |
| recommender-ai-service | 8011 | None | Rule-based recommendations |

## Data Models

### customer-service
- `Customer(id, name, email, phone, address, created_at)`

### staff-service
- `Staff(id, name, email, role, is_active, created_at)`

### manager-service
- `Manager(id, name, email, created_at)`

### book-service
- `Book(id, title, author, description, price, stock, category, is_approved, created_by_staff_id, created_at)`

### cart-service
- `Cart(id, customer_id, created_at)`
- `CartItem(id, cart, book_id, quantity)`

### order-service
- `Order(id, customer_id, total_amount, status, payment_method, shipping_method, created_at)`
- `OrderItem(id, order, book_id, quantity, price)`
- Status flow: `pending → paid → shipping → delivered / cancelled`

### pay-service
- `Payment(id, order_id, amount, method, status, created_at)`
- Methods: `cod, credit_card, banking`

### ship-service
- `Shipment(id, order_id, address, method, status, tracking_code, created_at)`
- Methods: `standard, express`

### comment-rate-service
- `Review(id, customer_id, book_id, rating, comment, created_at)`

## APIs

### customer-service
- `POST /customers/` → auto-create cart
- `GET /customers/`, `GET /customers/{id}/`, `PUT /customers/{id}/`

### staff-service
- `POST /staff/`, `GET /staff/`, `GET /staff/{id}/`, `PUT /staff/{id}/`, `DELETE /staff/{id}/`

### manager-service
- `POST /managers/`, `GET /managers/`
- Proxy: `GET/POST /managers/staff/`, `DELETE /managers/staff/{id}/`
- Proxy: `GET /managers/books/`, `DELETE /managers/books/{id}/`, `PUT /managers/books/{id}/approve/`

### book-service
- `POST /books/`, `GET /books/`, `GET /books/{id}/`, `PUT /books/{id}/`, `DELETE /books/{id}/`
- `PATCH /books/{id}/stock/`

### catalog-service
- `GET /catalog/`, `GET /catalog/{id}/`, `GET /catalog/search/?q=keyword`

### cart-service
- `POST /carts/`, `GET /carts/{customer_id}/`
- `POST /carts/{customer_id}/items/`, `PUT /carts/{customer_id}/items/{item_id}/`
- `DELETE /carts/{customer_id}/items/{item_id}/`, `DELETE /carts/{customer_id}/items/`

### order-service
- `POST /orders/`, `GET /orders/`, `GET /orders/{id}/`, `PATCH /orders/{id}/status/`

### pay-service
- `POST /payments/`, `GET /payments/{order_id}/`, `PATCH /payments/{id}/confirm/`

### ship-service
- `POST /shipments/`, `GET /shipments/{order_id}/`, `PATCH /shipments/{id}/status/`

### comment-rate-service
- `POST /reviews/`, `GET /reviews/book/{book_id}/`, `GET /reviews/customer/{customer_id}/`

### recommender-ai-service
- `GET /recommendations/{customer_id}/`

### api-gateway
- Routes all requests via prefix: `/api/customers/`, `/api/staff/`, `/api/books/`, etc.

## Business Flows

### Flow 1: Customer Registration
`Client → gateway → customer-service → cart-service (auto-create cart)`

### Flow 2: Staff Manages Books
`Client → gateway → book-service (staff adds book, is_approved=False)`
`Client → gateway → manager-service → book-service (manager approves)`

### Flow 3: Customer Browses Catalog
`Client → gateway → catalog-service → book-service (read-only proxy)`

### Flow 4: Add to Cart
`Client → gateway → cart-service → book-service (validate book + stock)`

### Flow 5: Place Order
`Client → gateway → order-service`
- `→ cart-service (get items)`
- `→ book-service (get price + check stock + deduct stock)`
- `→ pay-service (create payment)`
- `→ ship-service (create shipment)`
- `→ cart-service (clear cart)`

### Flow 6: Review Book
`Client → gateway → comment-rate-service → book-service + customer-service (validate)`

### Flow 7: Get Recommendations
`Client → gateway → recommender-ai-service`
- `→ comment-rate-service (get customer reviews)`
- `→ book-service (get all books)`
- Logic: find books with same author/category as highly-rated books (≥4 stars)

## Technical Stack
- Django REST Framework for all services
- REST inter-service calls via `requests` library
- Docker Compose for orchestration
- Independent SQLite database per service
- Each service has: Dockerfile, requirements.txt, manage.py, settings, models, views, serializers, urls
