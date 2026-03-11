# BookStore Frontend UI Design

## Summary

A multi-page frontend UI for the BookStore microservices system, served as static files from the api-gateway service. Two sections: Customer (browse, cart, order, review) and Admin (manage staff, books, approvals). Editorial/magazine aesthetic with Vietnamese language and Vietnamese-friendly fonts.

## Architecture

- **Location:** `api-gateway/static/` — all HTML/CSS/JS files
- **Serving:** Django's `django.contrib.staticfiles` serves files; all API calls use relative `/api/...` paths (same origin, no CORS)
- **Tech:** Vanilla HTML/CSS/JS, no build tools, no frameworks
- **Fonts:** Google Fonts — Lora (serif, headings) + Source Sans 3 (sans-serif, body) — both support Vietnamese

## File Structure

```
api-gateway/static/
├── css/
│   └── style.css              # Shared editorial theme
├── js/
│   └── api.js                 # Shared fetch wrapper + error handling
├── index.html                 # Landing page
├── register.html              # Customer registration
├── catalog.html               # Browse approved books + search
├── cart.html                  # Shopping cart management
├── order.html                 # Place order + order history
├── reviews.html               # Rate & review books
└── admin.html                 # Admin panel (tabs: staff, books, approve)
```

## Visual Design

### Color Palette
- Background: `#faf7f2` (cream)
- Text: `#2c2c2c` (dark)
- Accent: `#e74c3c` (red)
- Muted: `#666666` (gray)
- Cards: `#ffffff` (white)

### Typography
- Headings: Lora (serif), 600/700 weight
- Body: Source Sans 3 (sans-serif), 400/600 weight
- Labels: Source Sans 3, 12px, uppercase, letter-spacing 2-4px
- All text in Vietnamese

### Layout Principles
- Editorial/magazine aesthetic: strong typography hierarchy, generous whitespace
- Shared nav bar across all pages with active indicator (red underline)
- Consistent card-based layouts for books, orders, reviews
- Tables for admin data (staff, books)
- 2px solid dark top border on nav as signature element

## Pages

### index.html — Trang Chủ
- Hero section: "Nhà Sách Trực Tuyến" with editorial typography
- Two CTA buttons: "Duyệt Sách" and "Quản Trị"
- Quick access cards: Danh Mục, Giỏ Hàng, Đơn Hàng, Đánh Giá

### register.html — Đăng Ký
- Form: name, email, phone, address
- POST /api/customers/ → auto-creates cart
- On success: save customer ID to localStorage, redirect to catalog

### catalog.html — Danh Mục Sách
- Search bar: GET /api/catalog/search/?q=keyword
- Book grid (3 columns): category label, title, author, stock, price
- "Thêm vào giỏ" button per book
- Data: GET /api/catalog/

### cart.html — Giỏ Hàng
- Cart items list with quantity controls (+/-) and remove button
- Total price calculation
- "Đặt Hàng" button → redirect to order page
- Data: GET/POST/PUT/DELETE /api/carts/{customer_id}/items/

### order.html — Đơn Hàng
- Order form: select payment method (COD/credit_card/banking) and shipping method (standard/express)
- POST /api/orders/ with customer_id, payment_method, shipping_method
- Order history list below form
- Data: GET /api/orders/?customer_id=

### reviews.html — Đánh Giá
- Select book, rate 1-5 stars, write comment
- POST /api/reviews/
- Existing reviews list with star display
- Recommendations section: GET /api/recommendations/{customer_id}/

### admin.html — Quản Trị
Three tabs in one page:

**Tab: Nhân viên**
- Staff table: ID, name, email, role, actions
- Add staff form (modal/inline)
- Delete (soft delete) button
- Data: GET/POST/DELETE /api/managers/staff/

**Tab: Sách**
- All books table (approved + unapproved)
- Delete button
- Data: GET/DELETE /api/managers/books/

**Tab: Duyệt Sách**
- Only unapproved books (is_approved=false)
- "Duyệt" (approve) button per book
- Data: PUT /api/managers/books/{id}/approve/

## Authentication (Simplified)

No real auth (not required by assignment). Customer enters their ID to "login", stored in localStorage. Admin page accessible directly. Customer ID used for all customer-specific API calls.

## API Integration

All API calls go through the api-gateway at same origin:
- `GET/POST /api/customers/`
- `GET/POST /api/catalog/`, `GET /api/catalog/search/?q=`
- `GET/POST/PUT/DELETE /api/carts/{id}/items/`
- `GET/POST /api/orders/`
- `GET/POST /api/reviews/`
- `GET /api/recommendations/{id}/`
- `GET/POST/DELETE /api/managers/staff/`
- `GET/DELETE /api/managers/books/`
- `PUT /api/managers/books/{id}/approve/`

## Django Configuration Changes

In `api-gateway/api_gateway/settings.py`:
- Add `'django.contrib.staticfiles'` to INSTALLED_APPS (likely already present)
- Set `STATICFILES_DIRS = [BASE_DIR / 'static']`
- Ensure `STATIC_URL = 'static/'` is set

In `api-gateway/api_gateway/urls.py`:
- Add static file serving for development: `urlpatterns += static(settings.STATIC_URL, document_root=settings.STATICFILES_DIRS[0])`
