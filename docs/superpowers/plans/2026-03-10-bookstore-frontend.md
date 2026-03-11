# BookStore Frontend UI Implementation Plan

> **For agentic workers:** REQUIRED: Use superpowers:subagent-driven-development (if subagents available) or superpowers:executing-plans to implement this plan. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build a multi-page frontend UI for the BookStore microservices with Customer and Admin sections.

**Architecture:** Static HTML/CSS/JS files served from `api-gateway/static/`. All API calls go through the same-origin api-gateway at `/api/...`. Editorial/magazine aesthetic with Vietnamese language, using Lora + Source Sans 3 Google Fonts.

**Tech Stack:** Vanilla HTML, CSS, JavaScript (no frameworks, no build tools)

---

## Chunk 1: Foundation (Config + Shared Assets)

### Task 1: Configure Django to serve static files

**Files:**
- Modify: `api-gateway/api_gateway/settings.py`
- Modify: `api-gateway/api_gateway/urls.py`

- [ ] **Step 1: Add STATICFILES_DIRS to settings.py**

Add after `STATIC_URL = 'static/'` line in `api-gateway/api_gateway/settings.py`:

```python
STATICFILES_DIRS = [BASE_DIR / 'static']
```

- [ ] **Step 2: Add static file URL serving to urls.py**

Replace `api-gateway/api_gateway/urls.py` with:

```python
from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from django.views.generic import RedirectView

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include('app.urls')),
]

urlpatterns += static(settings.STATIC_URL, document_root=settings.STATICFILES_DIRS[0])
```

- [ ] **Step 3: Create the static directory structure**

```bash
mkdir -p api-gateway/static/css api-gateway/static/js
```

- [ ] **Step 4: Verify by starting server**

```bash
cd api-gateway && python manage.py runserver 8000
```

Open `http://localhost:8000/static/` — should get a 404 (no files yet), but no server crash.

- [ ] **Step 5: Commit**

```bash
git add api-gateway/api_gateway/settings.py api-gateway/api_gateway/urls.py
git commit -m "feat: configure api-gateway to serve static frontend files"
```

---

### Task 2: Create shared CSS theme (style.css)

**Files:**
- Create: `api-gateway/static/css/style.css`

- [ ] **Step 1: Write the complete CSS file**

Create `api-gateway/static/css/style.css` with the full editorial theme:

```css
/* Google Fonts */
@import url('https://fonts.googleapis.com/css2?family=Lora:ital,wght@0,400;0,600;0,700;1,400&family=Source+Sans+3:wght@300;400;600;700&display=swap');

/* Reset & Base */
*, *::before, *::after {
    margin: 0;
    padding: 0;
    box-sizing: border-box;
}

:root {
    --bg: #faf7f2;
    --text: #2c2c2c;
    --accent: #e74c3c;
    --muted: #666666;
    --card: #ffffff;
    --border: #ddd;
    --border-dark: #2c2c2c;
    --font-heading: 'Lora', 'Georgia', serif;
    --font-body: 'Source Sans 3', 'Segoe UI', sans-serif;
}

body {
    font-family: var(--font-body);
    background: var(--bg);
    color: var(--text);
    line-height: 1.6;
    min-height: 100vh;
}

a {
    color: var(--text);
    text-decoration: none;
}

a:hover {
    color: var(--accent);
}

/* Navigation */
.nav {
    display: flex;
    justify-content: space-between;
    align-items: center;
    padding: 16px 40px;
    border-bottom: 2px solid var(--border-dark);
    background: var(--bg);
}

.nav-logo {
    font-family: var(--font-heading);
    font-size: 22px;
    color: var(--text);
}

.nav-logo i {
    font-style: italic;
}

.nav-links {
    display: flex;
    gap: 24px;
    list-style: none;
}

.nav-links a {
    font-size: 12px;
    letter-spacing: 2px;
    color: var(--muted);
    font-weight: 600;
    text-transform: uppercase;
    padding-bottom: 4px;
    transition: color 0.2s;
}

.nav-links a:hover,
.nav-links a.active {
    color: var(--text);
    border-bottom: 2px solid var(--accent);
}

.nav-links a.accent {
    color: var(--accent);
}

/* Layout */
.container {
    max-width: 1100px;
    margin: 0 auto;
    padding: 32px 40px;
}

.section-label {
    font-size: 12px;
    color: var(--accent);
    letter-spacing: 4px;
    font-weight: 600;
    text-transform: uppercase;
    margin-bottom: 16px;
}

.section-title {
    font-family: var(--font-heading);
    font-size: 28px;
    color: var(--text);
    margin-bottom: 24px;
}

/* Buttons */
.btn {
    display: inline-block;
    padding: 12px 28px;
    font-family: var(--font-body);
    font-size: 13px;
    font-weight: 600;
    letter-spacing: 2px;
    text-transform: uppercase;
    border: none;
    cursor: pointer;
    transition: opacity 0.2s;
}

.btn:hover {
    opacity: 0.85;
}

.btn-primary {
    background: var(--text);
    color: var(--bg);
}

.btn-outline {
    background: transparent;
    border: 2px solid var(--text);
    color: var(--text);
}

.btn-accent {
    background: var(--accent);
    color: white;
}

.btn-small {
    padding: 6px 16px;
    font-size: 11px;
    letter-spacing: 1px;
}

.btn-danger {
    background: transparent;
    color: var(--accent);
    border: 1px solid var(--accent);
    padding: 6px 16px;
    font-size: 11px;
}

.btn-danger:hover {
    background: var(--accent);
    color: white;
}

/* Cards */
.card-grid {
    display: grid;
    grid-template-columns: repeat(3, 1fr);
    gap: 16px;
}

.card {
    border: 1px solid var(--border);
    background: var(--card);
    padding: 24px;
    transition: box-shadow 0.2s;
}

.card:hover {
    box-shadow: 0 4px 12px rgba(0,0,0,0.08);
}

.card-category {
    font-size: 11px;
    color: var(--muted);
    letter-spacing: 2px;
    font-weight: 600;
    text-transform: uppercase;
    margin-bottom: 8px;
}

.card-title {
    font-family: var(--font-heading);
    font-size: 18px;
    color: var(--text);
    margin-bottom: 4px;
}

.card-subtitle {
    font-size: 13px;
    color: var(--muted);
    margin-bottom: 4px;
}

.card-meta {
    font-size: 12px;
    color: #888;
    margin-bottom: 12px;
}

.card-footer {
    display: flex;
    justify-content: space-between;
    align-items: center;
}

.card-price {
    font-family: var(--font-heading);
    font-size: 20px;
    color: var(--accent);
}

/* Tables */
.table-wrapper {
    background: var(--card);
    border: 1px solid var(--border);
    overflow-x: auto;
}

.table {
    width: 100%;
    border-collapse: collapse;
}

.table th {
    font-size: 11px;
    color: var(--muted);
    letter-spacing: 2px;
    font-weight: 600;
    text-transform: uppercase;
    text-align: left;
    padding: 12px 16px;
    border-bottom: 1px solid var(--border);
}

.table td {
    padding: 14px 16px;
    font-size: 14px;
    border-bottom: 1px solid #eee;
}

.table tr:last-child td {
    border-bottom: none;
}

/* Forms */
.form-group {
    margin-bottom: 20px;
}

.form-group label {
    display: block;
    font-size: 12px;
    font-weight: 600;
    letter-spacing: 2px;
    text-transform: uppercase;
    color: var(--muted);
    margin-bottom: 8px;
}

.form-group input,
.form-group select,
.form-group textarea {
    width: 100%;
    padding: 12px 16px;
    font-family: var(--font-body);
    font-size: 14px;
    border: 1px solid var(--border);
    background: var(--card);
    color: var(--text);
    outline: none;
    transition: border-color 0.2s;
}

.form-group input:focus,
.form-group select:focus,
.form-group textarea:focus {
    border-color: var(--text);
}

.form-group textarea {
    resize: vertical;
    min-height: 100px;
}

.form-inline {
    display: flex;
    gap: 12px;
}

.form-inline input {
    flex: 1;
}

/* Tabs */
.tabs {
    display: flex;
    gap: 0;
    border-bottom: 1px solid var(--border);
    margin-bottom: 24px;
}

.tab {
    padding: 12px 24px;
    font-size: 12px;
    font-weight: 600;
    letter-spacing: 2px;
    text-transform: uppercase;
    color: var(--muted);
    cursor: pointer;
    border-bottom: 2px solid transparent;
    transition: all 0.2s;
}

.tab:hover {
    color: var(--text);
}

.tab.active {
    color: var(--text);
    border-bottom-color: var(--accent);
}

.tab-content {
    display: none;
}

.tab-content.active {
    display: block;
}

/* Stars */
.stars {
    display: inline-flex;
    gap: 4px;
}

.star {
    font-size: 20px;
    cursor: pointer;
    color: var(--border);
    transition: color 0.2s;
}

.star.filled {
    color: #f39c12;
}

.star:hover {
    color: #f39c12;
}

/* Alert / Toast */
.alert {
    padding: 14px 20px;
    margin-bottom: 16px;
    font-size: 14px;
    border: 1px solid;
}

.alert-success {
    background: #f0fff0;
    border-color: #2ecc71;
    color: #27ae60;
}

.alert-error {
    background: #fff0f0;
    border-color: #e74c3c;
    color: #c0392b;
}

.alert-info {
    background: #f0f8ff;
    border-color: #3498db;
    color: #2980b9;
}

/* Hero (landing page) */
.hero {
    text-align: center;
    padding: 80px 40px;
}

.hero-label {
    font-size: 12px;
    color: var(--accent);
    letter-spacing: 6px;
    font-weight: 600;
    text-transform: uppercase;
    margin-bottom: 16px;
}

.hero-title {
    font-family: var(--font-heading);
    font-size: 56px;
    color: var(--text);
    line-height: 1.1;
}

.hero-title-italic {
    font-family: var(--font-heading);
    font-size: 42px;
    color: var(--text);
    font-style: italic;
}

.hero-divider {
    width: 60px;
    height: 2px;
    background: var(--text);
    margin: 24px auto;
}

.hero-desc {
    font-size: 16px;
    color: var(--muted);
    max-width: 420px;
    margin: 0 auto 32px;
    line-height: 1.7;
}

.hero-actions {
    display: flex;
    gap: 16px;
    justify-content: center;
}

/* Quick access cards */
.quick-cards {
    display: grid;
    grid-template-columns: repeat(4, 1fr);
    gap: 16px;
    border-top: 1px solid var(--border);
    padding-top: 32px;
}

.quick-card {
    border: 1px solid var(--border);
    padding: 24px;
    text-align: center;
    background: var(--card);
    transition: box-shadow 0.2s;
    cursor: pointer;
}

.quick-card:hover {
    box-shadow: 0 4px 12px rgba(0,0,0,0.08);
}

.quick-card-icon {
    font-size: 32px;
    margin-bottom: 8px;
}

.quick-card-title {
    font-family: var(--font-heading);
    font-size: 18px;
    color: var(--text);
    margin-bottom: 4px;
}

.quick-card-desc {
    font-size: 13px;
    color: #888;
}

/* Misc */
.text-accent { color: var(--accent); }
.text-muted { color: var(--muted); }
.mt-16 { margin-top: 16px; }
.mt-24 { margin-top: 24px; }
.mb-16 { margin-bottom: 16px; }
.mb-24 { margin-bottom: 24px; }
.flex-between {
    display: flex;
    justify-content: space-between;
    align-items: center;
}
.hidden { display: none; }

/* Loading */
.loading {
    text-align: center;
    padding: 40px;
    color: var(--muted);
    font-style: italic;
}

/* Empty state */
.empty-state {
    text-align: center;
    padding: 60px 20px;
    color: var(--muted);
}

.empty-state-icon {
    font-size: 48px;
    margin-bottom: 12px;
}

.empty-state-text {
    font-size: 16px;
}

/* Modal */
.modal-overlay {
    display: none;
    position: fixed;
    inset: 0;
    background: rgba(0,0,0,0.4);
    z-index: 100;
    justify-content: center;
    align-items: center;
}

.modal-overlay.active {
    display: flex;
}

.modal {
    background: var(--card);
    padding: 32px;
    max-width: 500px;
    width: 90%;
    border: 1px solid var(--border);
}

.modal-title {
    font-family: var(--font-heading);
    font-size: 22px;
    margin-bottom: 20px;
}

/* Cart item */
.cart-item {
    display: flex;
    justify-content: space-between;
    align-items: center;
    padding: 16px 0;
    border-bottom: 1px solid #eee;
}

.cart-item-info h3 {
    font-family: var(--font-heading);
    font-size: 16px;
    margin-bottom: 4px;
}

.cart-item-info p {
    font-size: 13px;
    color: var(--muted);
}

.cart-item-actions {
    display: flex;
    align-items: center;
    gap: 12px;
}

.qty-btn {
    width: 30px;
    height: 30px;
    border: 1px solid var(--border);
    background: var(--card);
    cursor: pointer;
    font-size: 16px;
    display: flex;
    align-items: center;
    justify-content: center;
}

.qty-btn:hover {
    border-color: var(--text);
}

.qty-value {
    font-size: 16px;
    font-weight: 600;
    min-width: 24px;
    text-align: center;
}

/* Order card */
.order-card {
    border: 1px solid var(--border);
    background: var(--card);
    padding: 20px;
    margin-bottom: 12px;
}

.order-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 12px;
}

.order-id {
    font-family: var(--font-heading);
    font-size: 16px;
}

.order-status {
    font-size: 11px;
    font-weight: 600;
    letter-spacing: 1px;
    text-transform: uppercase;
    padding: 4px 12px;
}

.status-pending { background: #fff3cd; color: #856404; }
.status-paid { background: #d4edda; color: #155724; }
.status-shipping { background: #cce5ff; color: #004085; }
.status-delivered { background: #d4edda; color: #155724; }
.status-cancelled { background: #f8d7da; color: #721c24; }

/* Review card */
.review-card {
    border: 1px solid var(--border);
    background: var(--card);
    padding: 20px;
    margin-bottom: 12px;
}

.review-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 8px;
}

.review-book {
    font-family: var(--font-heading);
    font-size: 16px;
}

.review-stars {
    color: #f39c12;
}

.review-comment {
    font-size: 14px;
    color: var(--muted);
    line-height: 1.6;
}

/* Footer */
.footer {
    text-align: center;
    padding: 24px 40px;
    border-top: 1px solid var(--border);
    margin-top: 60px;
    font-size: 13px;
    color: var(--muted);
}
```

- [ ] **Step 2: Commit**

```bash
git add api-gateway/static/css/style.css
git commit -m "feat: add shared editorial CSS theme with Vietnamese font support"
```

---

### Task 3: Create shared API helper (api.js)

**Files:**
- Create: `api-gateway/static/js/api.js`

- [ ] **Step 1: Write the API helper**

Create `api-gateway/static/js/api.js`:

```javascript
const API_BASE = '/api';

async function apiCall(method, path, data = null) {
    const url = `${API_BASE}/${path}`;
    const options = {
        method: method.toUpperCase(),
        headers: { 'Content-Type': 'application/json' },
    };
    if (data && ['POST', 'PUT', 'PATCH'].includes(options.method)) {
        options.body = JSON.stringify(data);
    }
    const resp = await fetch(url, options);
    if (resp.status === 204) return null;
    const json = await resp.json().catch(() => null);
    if (!resp.ok) {
        throw { status: resp.status, data: json };
    }
    return json;
}

function getCustomerId() {
    return localStorage.getItem('customer_id');
}

function setCustomerId(id) {
    localStorage.setItem('customer_id', id);
}

function getCustomerName() {
    return localStorage.getItem('customer_name') || '';
}

function setCustomerName(name) {
    localStorage.setItem('customer_name', name);
}

function requireCustomer() {
    const id = getCustomerId();
    if (!id) {
        window.location.href = '/static/register.html';
        return null;
    }
    return id;
}

function showAlert(container, message, type = 'success') {
    const div = document.createElement('div');
    div.className = `alert alert-${type}`;
    div.textContent = message;
    container.prepend(div);
    setTimeout(() => div.remove(), 4000);
}

function formatPrice(price) {
    return new Intl.NumberFormat('vi-VN').format(price) + 'đ';
}
```

- [ ] **Step 2: Commit**

```bash
git add api-gateway/static/js/api.js
git commit -m "feat: add shared API helper with auth and formatting utilities"
```

---

## Chunk 2: Customer Pages (index, register, catalog, cart)

### Task 4: Create landing page (index.html)

**Files:**
- Create: `api-gateway/static/index.html`

- [ ] **Step 1: Write the landing page**

Create `api-gateway/static/index.html`:

```html
<!DOCTYPE html>
<html lang="vi">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Nhà Sách Trực Tuyến</title>
    <link rel="stylesheet" href="/static/css/style.css">
</head>
<body>
    <nav class="nav">
        <a href="/static/index.html" class="nav-logo">Nhà Sách <i>Trực Tuyến</i></a>
        <ul class="nav-links">
            <li><a href="/static/catalog.html">Danh mục</a></li>
            <li><a href="/static/cart.html">Giỏ hàng</a></li>
            <li><a href="/static/order.html">Đơn hàng</a></li>
            <li><a href="/static/reviews.html">Đánh giá</a></li>
            <li><a href="/static/admin.html" class="accent">Quản trị</a></li>
        </ul>
    </nav>

    <section class="hero">
        <div class="hero-label">Chào mừng đến với</div>
        <div class="hero-title">Nhà Sách</div>
        <div class="hero-title-italic">Trực Tuyến</div>
        <div class="hero-divider"></div>
        <div class="hero-desc">
            Điểm đến lý tưởng để khám phá, mua sắm và đánh giá những cuốn sách hay nhất.
        </div>
        <div class="hero-actions">
            <a href="/static/catalog.html" class="btn btn-primary">Duyệt Sách</a>
            <a href="/static/admin.html" class="btn btn-outline">Quản Trị</a>
        </div>
    </section>

    <div class="container">
        <div class="section-label">Truy cập nhanh</div>
        <div class="quick-cards">
            <a href="/static/catalog.html" class="quick-card">
                <div class="quick-card-icon">📚</div>
                <div class="quick-card-title">Danh Mục Sách</div>
                <div class="quick-card-desc">Duyệt và tìm kiếm</div>
            </a>
            <a href="/static/cart.html" class="quick-card">
                <div class="quick-card-icon">🛒</div>
                <div class="quick-card-title">Giỏ Hàng</div>
                <div class="quick-card-desc">Quản lý giỏ hàng</div>
            </a>
            <a href="/static/order.html" class="quick-card">
                <div class="quick-card-icon">📦</div>
                <div class="quick-card-title">Đơn Hàng</div>
                <div class="quick-card-desc">Đặt hàng & theo dõi</div>
            </a>
            <a href="/static/reviews.html" class="quick-card">
                <div class="quick-card-icon">⭐</div>
                <div class="quick-card-title">Đánh Giá</div>
                <div class="quick-card-desc">Nhận xét & chấm điểm</div>
            </a>
        </div>
    </div>

    <div id="customer-bar" class="container" style="text-align:center; padding-top:24px;">
        <div id="logged-in" class="hidden">
            <span class="text-muted">Xin chào, </span>
            <strong id="customer-name-display"></strong>
            <span class="text-muted"> (ID: <span id="customer-id-display"></span>)</span>
            <button onclick="logout()" class="btn btn-small btn-danger" style="margin-left:12px;">Đăng xuất</button>
        </div>
        <div id="logged-out">
            <a href="/static/register.html" class="btn btn-small btn-accent">Đăng ký / Đăng nhập</a>
        </div>
    </div>

    <footer class="footer">
        Nhà Sách Trực Tuyến &copy; 2026 — Microservices BookStore
    </footer>

    <script src="/static/js/api.js"></script>
    <script>
        const customerId = getCustomerId();
        if (customerId) {
            document.getElementById('logged-in').classList.remove('hidden');
            document.getElementById('logged-out').classList.add('hidden');
            document.getElementById('customer-id-display').textContent = customerId;
            document.getElementById('customer-name-display').textContent = getCustomerName();
        }

        function logout() {
            localStorage.removeItem('customer_id');
            localStorage.removeItem('customer_name');
            location.reload();
        }
    </script>
</body>
</html>
```

- [ ] **Step 2: Verify in browser**

Start api-gateway: `cd api-gateway && python manage.py runserver 8000`
Open: `http://localhost:8000/static/index.html`
Expected: Landing page with editorial design, Vietnamese text, working navigation links.

- [ ] **Step 3: Commit**

```bash
git add api-gateway/static/index.html
git commit -m "feat: add landing page with editorial hero and quick access cards"
```

---

### Task 5: Create registration page (register.html)

**Files:**
- Create: `api-gateway/static/register.html`

- [ ] **Step 1: Write the registration page**

Create `api-gateway/static/register.html`:

```html
<!DOCTYPE html>
<html lang="vi">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Đăng Ký — Nhà Sách Trực Tuyến</title>
    <link rel="stylesheet" href="/static/css/style.css">
</head>
<body>
    <nav class="nav">
        <a href="/static/index.html" class="nav-logo">Nhà Sách <i>Trực Tuyến</i></a>
        <ul class="nav-links">
            <li><a href="/static/catalog.html">Danh mục</a></li>
            <li><a href="/static/cart.html">Giỏ hàng</a></li>
            <li><a href="/static/order.html">Đơn hàng</a></li>
            <li><a href="/static/reviews.html">Đánh giá</a></li>
            <li><a href="/static/admin.html" class="accent">Quản trị</a></li>
        </ul>
    </nav>

    <div class="container" style="max-width: 500px;">
        <div class="section-label">Tài khoản</div>
        <div class="section-title">Đăng Ký Khách Hàng</div>

        <div id="alerts"></div>

        <!-- Register form -->
        <div id="register-section">
            <form id="register-form">
                <div class="form-group">
                    <label>Họ và tên</label>
                    <input type="text" id="reg-name" required placeholder="Nguyễn Văn A">
                </div>
                <div class="form-group">
                    <label>Email</label>
                    <input type="email" id="reg-email" required placeholder="email@example.com">
                </div>
                <div class="form-group">
                    <label>Số điện thoại</label>
                    <input type="text" id="reg-phone" placeholder="0912345678">
                </div>
                <div class="form-group">
                    <label>Địa chỉ</label>
                    <input type="text" id="reg-address" placeholder="123 Đường ABC, Quận 1, TP.HCM">
                </div>
                <button type="submit" class="btn btn-primary" style="width:100%;">Đăng Ký</button>
            </form>

            <div style="text-align:center; margin-top:24px; padding-top:24px; border-top:1px solid var(--border);">
                <span class="text-muted">Đã có tài khoản?</span>
                <a href="#" onclick="showLogin()" style="color:var(--accent); font-weight:600;">Đăng nhập bằng ID</a>
            </div>
        </div>

        <!-- Login form -->
        <div id="login-section" class="hidden">
            <form id="login-form">
                <div class="form-group">
                    <label>Customer ID</label>
                    <input type="number" id="login-id" required placeholder="Nhập ID khách hàng">
                </div>
                <button type="submit" class="btn btn-primary" style="width:100%;">Đăng Nhập</button>
            </form>

            <div style="text-align:center; margin-top:24px; padding-top:24px; border-top:1px solid var(--border);">
                <span class="text-muted">Chưa có tài khoản?</span>
                <a href="#" onclick="showRegister()" style="color:var(--accent); font-weight:600;">Đăng ký mới</a>
            </div>
        </div>
    </div>

    <footer class="footer">
        Nhà Sách Trực Tuyến &copy; 2026
    </footer>

    <script src="/static/js/api.js"></script>
    <script>
        function showLogin() {
            document.getElementById('register-section').classList.add('hidden');
            document.getElementById('login-section').classList.remove('hidden');
        }
        function showRegister() {
            document.getElementById('register-section').classList.remove('hidden');
            document.getElementById('login-section').classList.add('hidden');
        }

        document.getElementById('register-form').addEventListener('submit', async (e) => {
            e.preventDefault();
            const alerts = document.getElementById('alerts');
            try {
                const customer = await apiCall('POST', 'customers/', {
                    name: document.getElementById('reg-name').value,
                    email: document.getElementById('reg-email').value,
                    phone: document.getElementById('reg-phone').value,
                    address: document.getElementById('reg-address').value,
                });
                setCustomerId(customer.id);
                setCustomerName(customer.name);
                showAlert(alerts, `Đăng ký thành công! ID của bạn: ${customer.id}`, 'success');
                setTimeout(() => window.location.href = '/static/catalog.html', 1500);
            } catch (err) {
                const msg = err.data ? JSON.stringify(err.data) : 'Đăng ký thất bại';
                showAlert(alerts, msg, 'error');
            }
        });

        document.getElementById('login-form').addEventListener('submit', async (e) => {
            e.preventDefault();
            const alerts = document.getElementById('alerts');
            const id = document.getElementById('login-id').value;
            try {
                const customer = await apiCall('GET', `customers/${id}/`);
                setCustomerId(customer.id);
                setCustomerName(customer.name);
                showAlert(alerts, `Xin chào, ${customer.name}!`, 'success');
                setTimeout(() => window.location.href = '/static/catalog.html', 1000);
            } catch (err) {
                showAlert(alerts, 'Không tìm thấy khách hàng với ID này', 'error');
            }
        });
    </script>
</body>
</html>
```

- [ ] **Step 2: Commit**

```bash
git add api-gateway/static/register.html
git commit -m "feat: add customer registration and login page"
```

---

### Task 6: Create catalog page (catalog.html)

**Files:**
- Create: `api-gateway/static/catalog.html`

- [ ] **Step 1: Write the catalog page**

Create `api-gateway/static/catalog.html`:

```html
<!DOCTYPE html>
<html lang="vi">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Danh Mục Sách — Nhà Sách Trực Tuyến</title>
    <link rel="stylesheet" href="/static/css/style.css">
</head>
<body>
    <nav class="nav">
        <a href="/static/index.html" class="nav-logo">Nhà Sách <i>Trực Tuyến</i></a>
        <ul class="nav-links">
            <li><a href="/static/catalog.html" class="active">Danh mục</a></li>
            <li><a href="/static/cart.html">Giỏ hàng</a></li>
            <li><a href="/static/order.html">Đơn hàng</a></li>
            <li><a href="/static/reviews.html">Đánh giá</a></li>
            <li><a href="/static/admin.html" class="accent">Quản trị</a></li>
        </ul>
    </nav>

    <div class="container">
        <div id="alerts"></div>

        <!-- Search -->
        <div style="margin-bottom: 24px;">
            <form id="search-form" class="form-inline">
                <input type="text" id="search-input" placeholder="Tìm kiếm theo tên sách, tác giả, thể loại...">
                <button type="submit" class="btn btn-primary">Tìm Kiếm</button>
                <button type="button" onclick="loadBooks()" class="btn btn-outline">Tất Cả</button>
            </form>
        </div>

        <div class="section-label">Sách đã duyệt</div>

        <div id="books-container">
            <div class="loading">Đang tải sách...</div>
        </div>
    </div>

    <footer class="footer">
        Nhà Sách Trực Tuyến &copy; 2026
    </footer>

    <script src="/static/js/api.js"></script>
    <script>
        async function loadBooks() {
            const container = document.getElementById('books-container');
            container.innerHTML = '<div class="loading">Đang tải sách...</div>';
            try {
                const books = await apiCall('GET', 'catalog/');
                renderBooks(books);
            } catch (err) {
                container.innerHTML = '<div class="empty-state"><div class="empty-state-icon">📚</div><div class="empty-state-text">Không thể tải danh sách sách</div></div>';
            }
        }

        async function searchBooks(query) {
            const container = document.getElementById('books-container');
            container.innerHTML = '<div class="loading">Đang tìm kiếm...</div>';
            try {
                const books = await apiCall('GET', `catalog/search/?q=${encodeURIComponent(query)}`);
                renderBooks(books);
            } catch (err) {
                container.innerHTML = '<div class="empty-state"><div class="empty-state-icon">🔍</div><div class="empty-state-text">Không tìm thấy kết quả</div></div>';
            }
        }

        function renderBooks(books) {
            const container = document.getElementById('books-container');
            if (!books || books.length === 0) {
                container.innerHTML = '<div class="empty-state"><div class="empty-state-icon">📚</div><div class="empty-state-text">Chưa có sách nào</div></div>';
                return;
            }
            container.innerHTML = '<div class="card-grid">' + books.map(book => `
                <div class="card">
                    <div class="card-category">${book.category || 'Chung'}</div>
                    <div class="card-title">${book.title}</div>
                    <div class="card-subtitle">${book.author}</div>
                    <div class="card-meta">Còn lại: ${book.stock} cuốn</div>
                    ${book.description ? `<p class="text-muted" style="font-size:13px;margin-bottom:12px;">${book.description}</p>` : ''}
                    <div class="card-footer">
                        <div class="card-price">${formatPrice(book.price)}</div>
                        <button onclick="addToCart(${book.id})" class="btn btn-small btn-primary">Thêm vào giỏ</button>
                    </div>
                </div>
            `).join('') + '</div>';
        }

        async function addToCart(bookId) {
            const alerts = document.getElementById('alerts');
            const customerId = getCustomerId();
            if (!customerId) {
                showAlert(alerts, 'Vui lòng đăng nhập trước khi thêm sách vào giỏ hàng', 'error');
                return;
            }
            try {
                await apiCall('POST', `carts/${customerId}/items/`, {
                    book_id: bookId,
                    quantity: 1
                });
                showAlert(alerts, 'Đã thêm vào giỏ hàng!', 'success');
            } catch (err) {
                const msg = err.data?.error || 'Không thể thêm vào giỏ hàng';
                showAlert(alerts, msg, 'error');
            }
        }

        document.getElementById('search-form').addEventListener('submit', (e) => {
            e.preventDefault();
            const query = document.getElementById('search-input').value.trim();
            if (query) {
                searchBooks(query);
            } else {
                loadBooks();
            }
        });

        loadBooks();
    </script>
</body>
</html>
```

- [ ] **Step 2: Commit**

```bash
git add api-gateway/static/catalog.html
git commit -m "feat: add catalog page with search and add-to-cart"
```

---

### Task 7: Create cart page (cart.html)

**Files:**
- Create: `api-gateway/static/cart.html`

- [ ] **Step 1: Write the cart page**

Create `api-gateway/static/cart.html`:

```html
<!DOCTYPE html>
<html lang="vi">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Giỏ Hàng — Nhà Sách Trực Tuyến</title>
    <link rel="stylesheet" href="/static/css/style.css">
</head>
<body>
    <nav class="nav">
        <a href="/static/index.html" class="nav-logo">Nhà Sách <i>Trực Tuyến</i></a>
        <ul class="nav-links">
            <li><a href="/static/catalog.html">Danh mục</a></li>
            <li><a href="/static/cart.html" class="active">Giỏ hàng</a></li>
            <li><a href="/static/order.html">Đơn hàng</a></li>
            <li><a href="/static/reviews.html">Đánh giá</a></li>
            <li><a href="/static/admin.html" class="accent">Quản trị</a></li>
        </ul>
    </nav>

    <div class="container">
        <div class="section-label">Giỏ hàng của bạn</div>
        <div class="section-title">Giỏ Hàng</div>

        <div id="alerts"></div>
        <div id="cart-container">
            <div class="loading">Đang tải giỏ hàng...</div>
        </div>

        <div id="cart-footer" class="hidden" style="margin-top:24px; padding-top:24px; border-top:2px solid var(--border-dark);">
            <div class="flex-between">
                <div>
                    <span class="text-muted">Tổng cộng: </span>
                    <span id="cart-total" style="font-family:var(--font-heading); font-size:24px; color:var(--accent);"></span>
                </div>
                <div style="display:flex; gap:12px;">
                    <button onclick="clearCart()" class="btn btn-danger">Xóa tất cả</button>
                    <a href="/static/order.html" class="btn btn-primary">Đặt Hàng</a>
                </div>
            </div>
        </div>
    </div>

    <footer class="footer">
        Nhà Sách Trực Tuyến &copy; 2026
    </footer>

    <script src="/static/js/api.js"></script>
    <script>
        let cartItems = [];
        let bookCache = {};

        async function loadCart() {
            const customerId = requireCustomer();
            if (!customerId) return;

            const container = document.getElementById('cart-container');
            container.innerHTML = '<div class="loading">Đang tải giỏ hàng...</div>';

            try {
                const cart = await apiCall('GET', `carts/${customerId}/`);
                cartItems = cart.items || [];

                if (cartItems.length === 0) {
                    container.innerHTML = '<div class="empty-state"><div class="empty-state-icon">🛒</div><div class="empty-state-text">Giỏ hàng trống</div><a href="/static/catalog.html" class="btn btn-primary mt-24">Duyệt Sách</a></div>';
                    document.getElementById('cart-footer').classList.add('hidden');
                    return;
                }

                // Fetch book details for each item
                const bookIds = [...new Set(cartItems.map(item => item.book_id))];
                await Promise.all(bookIds.map(async (id) => {
                    if (!bookCache[id]) {
                        try {
                            bookCache[id] = await apiCall('GET', `books/${id}/`);
                        } catch {
                            bookCache[id] = { title: `Sách #${id}`, price: 0, author: '' };
                        }
                    }
                }));

                renderCart();
            } catch (err) {
                container.innerHTML = '<div class="empty-state"><div class="empty-state-icon">🛒</div><div class="empty-state-text">Không thể tải giỏ hàng</div></div>';
            }
        }

        function renderCart() {
            const container = document.getElementById('cart-container');
            let total = 0;

            container.innerHTML = cartItems.map(item => {
                const book = bookCache[item.book_id] || {};
                const itemTotal = (book.price || 0) * item.quantity;
                total += itemTotal;
                return `
                    <div class="cart-item">
                        <div class="cart-item-info">
                            <h3>${book.title || 'Sách #' + item.book_id}</h3>
                            <p>${book.author || ''} — ${formatPrice(book.price || 0)} / cuốn</p>
                        </div>
                        <div class="cart-item-actions">
                            <button class="qty-btn" onclick="updateQty(${item.id}, ${item.quantity - 1})">−</button>
                            <span class="qty-value">${item.quantity}</span>
                            <button class="qty-btn" onclick="updateQty(${item.id}, ${item.quantity + 1})">+</button>
                            <span style="margin-left:12px; font-family:var(--font-heading); color:var(--accent);">${formatPrice(itemTotal)}</span>
                            <button onclick="removeItem(${item.id})" class="btn btn-danger" style="margin-left:12px;">Xóa</button>
                        </div>
                    </div>
                `;
            }).join('');

            document.getElementById('cart-total').textContent = formatPrice(total);
            document.getElementById('cart-footer').classList.remove('hidden');
        }

        async function updateQty(itemId, newQty) {
            const customerId = getCustomerId();
            const alerts = document.getElementById('alerts');
            if (newQty < 1) {
                removeItem(itemId);
                return;
            }
            try {
                await apiCall('PUT', `carts/${customerId}/items/${itemId}/`, { quantity: newQty });
                loadCart();
            } catch (err) {
                showAlert(alerts, err.data?.error || 'Không thể cập nhật số lượng', 'error');
            }
        }

        async function removeItem(itemId) {
            const customerId = getCustomerId();
            try {
                await apiCall('DELETE', `carts/${customerId}/items/${itemId}/`);
                loadCart();
            } catch (err) {
                showAlert(document.getElementById('alerts'), 'Không thể xóa sản phẩm', 'error');
            }
        }

        async function clearCart() {
            const customerId = getCustomerId();
            try {
                await apiCall('POST', `carts/${customerId}/clear/`);
                loadCart();
            } catch (err) {
                showAlert(document.getElementById('alerts'), 'Không thể xóa giỏ hàng', 'error');
            }
        }

        loadCart();
    </script>
</body>
</html>
```

- [ ] **Step 2: Commit**

```bash
git add api-gateway/static/cart.html
git commit -m "feat: add cart page with quantity controls and total calculation"
```

---

## Chunk 3: Customer Pages (order, reviews)

### Task 8: Create order page (order.html)

**Files:**
- Create: `api-gateway/static/order.html`

- [ ] **Step 1: Write the order page**

Create `api-gateway/static/order.html`:

```html
<!DOCTYPE html>
<html lang="vi">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Đơn Hàng — Nhà Sách Trực Tuyến</title>
    <link rel="stylesheet" href="/static/css/style.css">
</head>
<body>
    <nav class="nav">
        <a href="/static/index.html" class="nav-logo">Nhà Sách <i>Trực Tuyến</i></a>
        <ul class="nav-links">
            <li><a href="/static/catalog.html">Danh mục</a></li>
            <li><a href="/static/cart.html">Giỏ hàng</a></li>
            <li><a href="/static/order.html" class="active">Đơn hàng</a></li>
            <li><a href="/static/reviews.html">Đánh giá</a></li>
            <li><a href="/static/admin.html" class="accent">Quản trị</a></li>
        </ul>
    </nav>

    <div class="container">
        <div id="alerts"></div>

        <!-- Place order section -->
        <div class="section-label">Đặt hàng mới</div>
        <div class="section-title">Tạo Đơn Hàng</div>

        <form id="order-form" style="max-width:500px; margin-bottom:48px;">
            <div class="form-group">
                <label>Phương thức thanh toán</label>
                <select id="payment-method">
                    <option value="cod">Thanh toán khi nhận hàng (COD)</option>
                    <option value="credit_card">Thẻ tín dụng</option>
                    <option value="banking">Chuyển khoản ngân hàng</option>
                </select>
            </div>
            <div class="form-group">
                <label>Phương thức vận chuyển</label>
                <select id="shipping-method">
                    <option value="standard">Tiêu chuẩn</option>
                    <option value="express">Nhanh</option>
                </select>
            </div>
            <button type="submit" class="btn btn-primary">Đặt Hàng</button>
            <a href="/static/cart.html" class="btn btn-outline" style="margin-left:12px;">Xem Giỏ Hàng</a>
        </form>

        <!-- Order history -->
        <div class="section-label">Lịch sử đơn hàng</div>
        <div class="section-title">Đơn Hàng Của Bạn</div>

        <div id="orders-container">
            <div class="loading">Đang tải đơn hàng...</div>
        </div>
    </div>

    <footer class="footer">
        Nhà Sách Trực Tuyến &copy; 2026
    </footer>

    <script src="/static/js/api.js"></script>
    <script>
        const statusLabels = {
            pending: 'Chờ xử lý',
            paid: 'Đã thanh toán',
            shipping: 'Đang giao',
            delivered: 'Đã giao',
            cancelled: 'Đã hủy'
        };

        const paymentLabels = {
            cod: 'COD',
            credit_card: 'Thẻ tín dụng',
            banking: 'Chuyển khoản'
        };

        const shippingLabels = {
            standard: 'Tiêu chuẩn',
            express: 'Nhanh'
        };

        document.getElementById('order-form').addEventListener('submit', async (e) => {
            e.preventDefault();
            const customerId = requireCustomer();
            if (!customerId) return;

            const alerts = document.getElementById('alerts');
            const btn = e.target.querySelector('button[type="submit"]');
            btn.textContent = 'Đang xử lý...';
            btn.disabled = true;

            try {
                const order = await apiCall('POST', 'orders/', {
                    customer_id: parseInt(customerId),
                    payment_method: document.getElementById('payment-method').value,
                    shipping_method: document.getElementById('shipping-method').value,
                });
                showAlert(alerts, `Đặt hàng thành công! Mã đơn hàng: #${order.id}`, 'success');
                loadOrders();
            } catch (err) {
                const msg = err.data?.error || 'Đặt hàng thất bại. Vui lòng kiểm tra giỏ hàng.';
                showAlert(alerts, msg, 'error');
            } finally {
                btn.textContent = 'Đặt Hàng';
                btn.disabled = false;
            }
        });

        async function loadOrders() {
            const customerId = requireCustomer();
            if (!customerId) return;

            const container = document.getElementById('orders-container');
            container.innerHTML = '<div class="loading">Đang tải đơn hàng...</div>';

            try {
                const orders = await apiCall('GET', `orders/?customer_id=${customerId}`);
                if (!orders || orders.length === 0) {
                    container.innerHTML = '<div class="empty-state"><div class="empty-state-icon">📦</div><div class="empty-state-text">Chưa có đơn hàng nào</div></div>';
                    return;
                }

                container.innerHTML = orders.map(order => `
                    <div class="order-card">
                        <div class="order-header">
                            <div class="order-id">Đơn hàng #${order.id}</div>
                            <span class="order-status status-${order.status}">${statusLabels[order.status] || order.status}</span>
                        </div>
                        <div style="display:grid; grid-template-columns:1fr 1fr 1fr; gap:12px; font-size:13px; color:var(--muted);">
                            <div><strong>Tổng tiền:</strong> ${formatPrice(order.total_amount)}</div>
                            <div><strong>Thanh toán:</strong> ${paymentLabels[order.payment_method] || order.payment_method}</div>
                            <div><strong>Vận chuyển:</strong> ${shippingLabels[order.shipping_method] || order.shipping_method}</div>
                        </div>
                        ${order.items && order.items.length > 0 ? `
                            <div style="margin-top:12px; padding-top:12px; border-top:1px solid #eee;">
                                <div style="font-size:12px; color:var(--muted); font-weight:600; text-transform:uppercase; letter-spacing:1px; margin-bottom:8px;">Chi tiết</div>
                                ${order.items.map(item => `
                                    <div style="display:flex; justify-content:space-between; font-size:13px; padding:4px 0;">
                                        <span>Sách #${item.book_id} × ${item.quantity}</span>
                                        <span>${formatPrice(item.price * item.quantity)}</span>
                                    </div>
                                `).join('')}
                            </div>
                        ` : ''}
                        <div style="margin-top:8px; font-size:12px; color:#999;">
                            Ngày tạo: ${new Date(order.created_at).toLocaleString('vi-VN')}
                        </div>
                    </div>
                `).join('');
            } catch (err) {
                container.innerHTML = '<div class="empty-state"><div class="empty-state-icon">📦</div><div class="empty-state-text">Không thể tải đơn hàng</div></div>';
            }
        }

        loadOrders();
    </script>
</body>
</html>
```

- [ ] **Step 2: Commit**

```bash
git add api-gateway/static/order.html
git commit -m "feat: add order page with place order form and order history"
```

---

### Task 9: Create reviews page (reviews.html)

**Files:**
- Create: `api-gateway/static/reviews.html`

- [ ] **Step 1: Write the reviews page**

Create `api-gateway/static/reviews.html`:

```html
<!DOCTYPE html>
<html lang="vi">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Đánh Giá — Nhà Sách Trực Tuyến</title>
    <link rel="stylesheet" href="/static/css/style.css">
</head>
<body>
    <nav class="nav">
        <a href="/static/index.html" class="nav-logo">Nhà Sách <i>Trực Tuyến</i></a>
        <ul class="nav-links">
            <li><a href="/static/catalog.html">Danh mục</a></li>
            <li><a href="/static/cart.html">Giỏ hàng</a></li>
            <li><a href="/static/order.html">Đơn hàng</a></li>
            <li><a href="/static/reviews.html" class="active">Đánh giá</a></li>
            <li><a href="/static/admin.html" class="accent">Quản trị</a></li>
        </ul>
    </nav>

    <div class="container">
        <div id="alerts"></div>

        <!-- Write review -->
        <div class="section-label">Viết đánh giá</div>
        <div class="section-title">Đánh Giá Sách</div>

        <form id="review-form" style="max-width:500px; margin-bottom:48px;">
            <div class="form-group">
                <label>Chọn sách</label>
                <select id="review-book">
                    <option value="">-- Chọn sách để đánh giá --</option>
                </select>
            </div>
            <div class="form-group">
                <label>Đánh giá</label>
                <div class="stars" id="star-rating">
                    <span class="star" data-value="1" onclick="setRating(1)">★</span>
                    <span class="star" data-value="2" onclick="setRating(2)">★</span>
                    <span class="star" data-value="3" onclick="setRating(3)">★</span>
                    <span class="star" data-value="4" onclick="setRating(4)">★</span>
                    <span class="star" data-value="5" onclick="setRating(5)">★</span>
                </div>
                <input type="hidden" id="review-rating" value="0">
            </div>
            <div class="form-group">
                <label>Nhận xét</label>
                <textarea id="review-comment" placeholder="Viết nhận xét của bạn về cuốn sách..."></textarea>
            </div>
            <button type="submit" class="btn btn-primary">Gửi Đánh Giá</button>
        </form>

        <!-- Recommendations -->
        <div class="section-label">Gợi ý cho bạn</div>
        <div class="section-title">Sách Gợi Ý</div>
        <div id="recommendations-container" class="mb-24">
            <div class="loading">Đang tải gợi ý...</div>
        </div>

        <!-- Existing reviews -->
        <div class="section-label">Đánh giá gần đây</div>
        <div class="section-title">Tất Cả Đánh Giá</div>
        <div id="reviews-container">
            <div class="loading">Đang tải đánh giá...</div>
        </div>
    </div>

    <footer class="footer">
        Nhà Sách Trực Tuyến &copy; 2026
    </footer>

    <script src="/static/js/api.js"></script>
    <script>
        let currentRating = 0;

        function setRating(value) {
            currentRating = value;
            document.getElementById('review-rating').value = value;
            document.querySelectorAll('#star-rating .star').forEach(star => {
                star.classList.toggle('filled', parseInt(star.dataset.value) <= value);
            });
        }

        function renderStars(rating) {
            return '★'.repeat(rating) + '☆'.repeat(5 - rating);
        }

        async function loadBooks() {
            try {
                const books = await apiCall('GET', 'catalog/');
                const select = document.getElementById('review-book');
                books.forEach(book => {
                    const opt = document.createElement('option');
                    opt.value = book.id;
                    opt.textContent = `${book.title} — ${book.author}`;
                    select.appendChild(opt);
                });
            } catch (err) {
                console.error('Cannot load books:', err);
            }
        }

        async function loadReviews() {
            const container = document.getElementById('reviews-container');
            try {
                const reviews = await apiCall('GET', 'reviews/');
                if (!reviews || reviews.length === 0) {
                    container.innerHTML = '<div class="empty-state"><div class="empty-state-icon">⭐</div><div class="empty-state-text">Chưa có đánh giá nào</div></div>';
                    return;
                }
                container.innerHTML = reviews.map(review => `
                    <div class="review-card">
                        <div class="review-header">
                            <div class="review-book">Sách #${review.book_id} — Khách hàng #${review.customer_id}</div>
                            <div class="review-stars">${renderStars(review.rating)}</div>
                        </div>
                        <div class="review-comment">${review.comment || 'Không có nhận xét'}</div>
                    </div>
                `).join('');
            } catch (err) {
                container.innerHTML = '<div class="empty-state"><div class="empty-state-icon">⭐</div><div class="empty-state-text">Không thể tải đánh giá</div></div>';
            }
        }

        async function loadRecommendations() {
            const container = document.getElementById('recommendations-container');
            const customerId = getCustomerId();
            if (!customerId) {
                container.innerHTML = '<div class="empty-state"><div class="empty-state-text">Đăng nhập để xem gợi ý sách</div></div>';
                return;
            }
            try {
                const data = await apiCall('GET', `recommendations/${customerId}/`);
                const books = data.recommendations || data || [];
                if (!books || books.length === 0) {
                    container.innerHTML = '<div class="empty-state"><div class="empty-state-text">Hãy đánh giá sách để nhận gợi ý phù hợp</div></div>';
                    return;
                }
                container.innerHTML = '<div class="card-grid">' + books.map(book => `
                    <div class="card">
                        <div class="card-category">${book.category || 'Chung'}</div>
                        <div class="card-title">${book.title}</div>
                        <div class="card-subtitle">${book.author}</div>
                        <div class="card-footer">
                            <div class="card-price">${formatPrice(book.price)}</div>
                        </div>
                    </div>
                `).join('') + '</div>';
            } catch (err) {
                container.innerHTML = '<div class="empty-state"><div class="empty-state-text">Không thể tải gợi ý</div></div>';
            }
        }

        document.getElementById('review-form').addEventListener('submit', async (e) => {
            e.preventDefault();
            const customerId = requireCustomer();
            if (!customerId) return;

            const alerts = document.getElementById('alerts');
            const bookId = document.getElementById('review-book').value;
            const rating = parseInt(document.getElementById('review-rating').value);
            const comment = document.getElementById('review-comment').value;

            if (!bookId) {
                showAlert(alerts, 'Vui lòng chọn sách', 'error');
                return;
            }
            if (rating < 1) {
                showAlert(alerts, 'Vui lòng chọn số sao', 'error');
                return;
            }

            try {
                await apiCall('POST', 'reviews/', {
                    customer_id: parseInt(customerId),
                    book_id: parseInt(bookId),
                    rating: rating,
                    comment: comment,
                });
                showAlert(alerts, 'Đánh giá thành công!', 'success');
                document.getElementById('review-form').reset();
                setRating(0);
                loadReviews();
                loadRecommendations();
            } catch (err) {
                const msg = err.data?.error || err.data?.non_field_errors?.[0] || 'Gửi đánh giá thất bại';
                showAlert(alerts, msg, 'error');
            }
        });

        loadBooks();
        loadReviews();
        loadRecommendations();
    </script>
</body>
</html>
```

- [ ] **Step 2: Commit**

```bash
git add api-gateway/static/reviews.html
git commit -m "feat: add reviews page with star rating, recommendations, and review list"
```

---

## Chunk 4: Admin Page

### Task 10: Create admin page (admin.html)

**Files:**
- Create: `api-gateway/static/admin.html`

- [ ] **Step 1: Write the admin page**

Create `api-gateway/static/admin.html`:

```html
<!DOCTYPE html>
<html lang="vi">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Quản Trị — Nhà Sách Trực Tuyến</title>
    <link rel="stylesheet" href="/static/css/style.css">
</head>
<body>
    <nav class="nav">
        <a href="/static/index.html" class="nav-logo">Nhà Sách <span class="text-accent">Quản Trị</span></a>
        <ul class="nav-links">
            <li><a href="/static/catalog.html">Danh mục</a></li>
            <li><a href="/static/cart.html">Giỏ hàng</a></li>
            <li><a href="/static/order.html">Đơn hàng</a></li>
            <li><a href="/static/reviews.html">Đánh giá</a></li>
            <li><a href="/static/admin.html" class="active accent">Quản trị</a></li>
        </ul>
    </nav>

    <div class="container">
        <div id="alerts"></div>

        <div class="tabs">
            <div class="tab active" onclick="switchTab('staff')">Nhân viên</div>
            <div class="tab" onclick="switchTab('books')">Sách</div>
            <div class="tab" onclick="switchTab('approve')">Duyệt sách</div>
        </div>

        <!-- STAFF TAB -->
        <div id="tab-staff" class="tab-content active">
            <div class="flex-between mb-24">
                <div class="section-label" style="margin-bottom:0;">Quản lý nhân viên</div>
                <button onclick="showAddStaffModal()" class="btn btn-accent btn-small">+ Thêm nhân viên</button>
            </div>
            <div id="staff-container">
                <div class="loading">Đang tải...</div>
            </div>
        </div>

        <!-- BOOKS TAB -->
        <div id="tab-books" class="tab-content">
            <div class="section-label">Tất cả sách</div>
            <div id="books-container">
                <div class="loading">Đang tải...</div>
            </div>
        </div>

        <!-- APPROVE TAB -->
        <div id="tab-approve" class="tab-content">
            <div class="section-label">Sách chờ duyệt</div>
            <div id="approve-container">
                <div class="loading">Đang tải...</div>
            </div>
        </div>
    </div>

    <!-- Add Staff Modal -->
    <div class="modal-overlay" id="staff-modal">
        <div class="modal">
            <div class="modal-title">Thêm Nhân Viên Mới</div>
            <form id="add-staff-form">
                <div class="form-group">
                    <label>Họ và tên</label>
                    <input type="text" id="staff-name" required placeholder="Nguyễn Văn A">
                </div>
                <div class="form-group">
                    <label>Email</label>
                    <input type="email" id="staff-email" required placeholder="email@bookstore.vn">
                </div>
                <div class="form-group">
                    <label>Vai trò</label>
                    <input type="text" id="staff-role" placeholder="Nhân viên, Thủ kho, Quản lý...">
                </div>
                <div style="display:flex; gap:12px;">
                    <button type="submit" class="btn btn-primary">Thêm</button>
                    <button type="button" onclick="hideAddStaffModal()" class="btn btn-outline">Hủy</button>
                </div>
            </form>
        </div>
    </div>

    <footer class="footer">
        Nhà Sách Trực Tuyến &copy; 2026 — Trang Quản Trị
    </footer>

    <script src="/static/js/api.js"></script>
    <script>
        function switchTab(tab) {
            document.querySelectorAll('.tab').forEach(t => t.classList.remove('active'));
            document.querySelectorAll('.tab-content').forEach(t => t.classList.remove('active'));
            document.querySelector(`.tab-content#tab-${tab}`).classList.add('active');
            event.target.classList.add('active');

            if (tab === 'staff') loadStaff();
            if (tab === 'books') loadBooks();
            if (tab === 'approve') loadApproveBooks();
        }

        // ===== STAFF =====
        async function loadStaff() {
            const container = document.getElementById('staff-container');
            container.innerHTML = '<div class="loading">Đang tải...</div>';
            try {
                const staff = await apiCall('GET', 'managers/staff/');
                if (!staff || staff.length === 0) {
                    container.innerHTML = '<div class="empty-state"><div class="empty-state-text">Chưa có nhân viên</div></div>';
                    return;
                }
                container.innerHTML = `
                    <div class="table-wrapper">
                        <table class="table">
                            <thead>
                                <tr>
                                    <th>ID</th>
                                    <th>Tên</th>
                                    <th>Email</th>
                                    <th>Vai trò</th>
                                    <th>Trạng thái</th>
                                    <th>Thao tác</th>
                                </tr>
                            </thead>
                            <tbody>
                                ${staff.map(s => `
                                    <tr>
                                        <td>#${s.id}</td>
                                        <td>${s.name}</td>
                                        <td class="text-muted">${s.email}</td>
                                        <td>${s.role || '—'}</td>
                                        <td>${s.is_active ? '<span style="color:#27ae60;">Hoạt động</span>' : '<span style="color:#e74c3c;">Đã xóa</span>'}</td>
                                        <td>
                                            ${s.is_active ? `<button onclick="deleteStaff(${s.id})" class="btn btn-danger">Xóa</button>` : '—'}
                                        </td>
                                    </tr>
                                `).join('')}
                            </tbody>
                        </table>
                    </div>
                `;
            } catch (err) {
                container.innerHTML = '<div class="empty-state"><div class="empty-state-text">Không thể tải danh sách nhân viên</div></div>';
            }
        }

        function showAddStaffModal() {
            document.getElementById('staff-modal').classList.add('active');
        }

        function hideAddStaffModal() {
            document.getElementById('staff-modal').classList.remove('active');
            document.getElementById('add-staff-form').reset();
        }

        document.getElementById('add-staff-form').addEventListener('submit', async (e) => {
            e.preventDefault();
            const alerts = document.getElementById('alerts');
            try {
                await apiCall('POST', 'managers/staff/', {
                    name: document.getElementById('staff-name').value,
                    email: document.getElementById('staff-email').value,
                    role: document.getElementById('staff-role').value,
                });
                hideAddStaffModal();
                showAlert(alerts, 'Thêm nhân viên thành công!', 'success');
                loadStaff();
            } catch (err) {
                const msg = err.data ? JSON.stringify(err.data) : 'Thêm nhân viên thất bại';
                showAlert(alerts, msg, 'error');
            }
        });

        async function deleteStaff(id) {
            if (!confirm('Bạn có chắc muốn xóa nhân viên này?')) return;
            try {
                await apiCall('DELETE', `managers/staff/${id}/`);
                showAlert(document.getElementById('alerts'), 'Đã xóa nhân viên', 'success');
                loadStaff();
            } catch (err) {
                showAlert(document.getElementById('alerts'), 'Không thể xóa nhân viên', 'error');
            }
        }

        // ===== BOOKS =====
        async function loadBooks() {
            const container = document.getElementById('books-container');
            container.innerHTML = '<div class="loading">Đang tải...</div>';
            try {
                const books = await apiCall('GET', 'managers/books/');
                if (!books || books.length === 0) {
                    container.innerHTML = '<div class="empty-state"><div class="empty-state-text">Chưa có sách</div></div>';
                    return;
                }
                container.innerHTML = `
                    <div class="table-wrapper">
                        <table class="table">
                            <thead>
                                <tr>
                                    <th>ID</th>
                                    <th>Tên sách</th>
                                    <th>Tác giả</th>
                                    <th>Thể loại</th>
                                    <th>Giá</th>
                                    <th>Kho</th>
                                    <th>Trạng thái</th>
                                    <th>Thao tác</th>
                                </tr>
                            </thead>
                            <tbody>
                                ${books.map(b => `
                                    <tr>
                                        <td>#${b.id}</td>
                                        <td>${b.title}</td>
                                        <td class="text-muted">${b.author}</td>
                                        <td>${b.category || '—'}</td>
                                        <td>${formatPrice(b.price)}</td>
                                        <td>${b.stock}</td>
                                        <td>${b.is_approved ? '<span style="color:#27ae60;">Đã duyệt</span>' : '<span style="color:#f39c12;">Chờ duyệt</span>'}</td>
                                        <td>
                                            <button onclick="deleteBook(${b.id})" class="btn btn-danger">Xóa</button>
                                        </td>
                                    </tr>
                                `).join('')}
                            </tbody>
                        </table>
                    </div>
                `;
            } catch (err) {
                container.innerHTML = '<div class="empty-state"><div class="empty-state-text">Không thể tải danh sách sách</div></div>';
            }
        }

        async function deleteBook(id) {
            if (!confirm('Bạn có chắc muốn xóa sách này?')) return;
            try {
                await apiCall('DELETE', `managers/books/${id}/`);
                showAlert(document.getElementById('alerts'), 'Đã xóa sách', 'success');
                loadBooks();
            } catch (err) {
                showAlert(document.getElementById('alerts'), 'Không thể xóa sách', 'error');
            }
        }

        // ===== APPROVE =====
        async function loadApproveBooks() {
            const container = document.getElementById('approve-container');
            container.innerHTML = '<div class="loading">Đang tải...</div>';
            try {
                const books = await apiCall('GET', 'managers/books/');
                const unapproved = (books || []).filter(b => !b.is_approved);
                if (unapproved.length === 0) {
                    container.innerHTML = '<div class="empty-state"><div class="empty-state-icon">✅</div><div class="empty-state-text">Tất cả sách đã được duyệt</div></div>';
                    return;
                }
                container.innerHTML = `
                    <div class="table-wrapper">
                        <table class="table">
                            <thead>
                                <tr>
                                    <th>ID</th>
                                    <th>Tên sách</th>
                                    <th>Tác giả</th>
                                    <th>Thể loại</th>
                                    <th>Giá</th>
                                    <th>Thao tác</th>
                                </tr>
                            </thead>
                            <tbody>
                                ${unapproved.map(b => `
                                    <tr>
                                        <td>#${b.id}</td>
                                        <td>${b.title}</td>
                                        <td class="text-muted">${b.author}</td>
                                        <td>${b.category || '—'}</td>
                                        <td>${formatPrice(b.price)}</td>
                                        <td>
                                            <button onclick="approveBook(${b.id})" class="btn btn-small btn-primary">Duyệt</button>
                                            <button onclick="deleteBook(${b.id})" class="btn btn-danger" style="margin-left:8px;">Xóa</button>
                                        </td>
                                    </tr>
                                `).join('')}
                            </tbody>
                        </table>
                    </div>
                `;
            } catch (err) {
                container.innerHTML = '<div class="empty-state"><div class="empty-state-text">Không thể tải danh sách</div></div>';
            }
        }

        async function approveBook(id) {
            try {
                await apiCall('PUT', `managers/books/${id}/approve/`);
                showAlert(document.getElementById('alerts'), 'Đã duyệt sách!', 'success');
                loadApproveBooks();
            } catch (err) {
                showAlert(document.getElementById('alerts'), 'Không thể duyệt sách', 'error');
            }
        }

        // Load initial tab
        loadStaff();
    </script>
</body>
</html>
```

- [ ] **Step 2: Commit**

```bash
git add api-gateway/static/admin.html
git commit -m "feat: add admin page with staff, books, and approval tabs"
```

---

## Chunk 5: Integration Testing & Final Touches

### Task 11: Add .gitignore entry for .superpowers

**Files:**
- Modify or create: `.gitignore`

- [ ] **Step 1: Add .superpowers to gitignore**

Add to `.gitignore` at project root:

```
.superpowers/
```

- [ ] **Step 2: Commit**

```bash
git add .gitignore
git commit -m "chore: add .superpowers to gitignore"
```

---

### Task 12: Integration test — full user flow

- [ ] **Step 1: Start all backend services**

Start each service on its designated port (or use docker-compose):

```bash
# Terminal per service (or docker-compose up)
cd book-service && python manage.py runserver 8005 &
cd staff-service && python manage.py runserver 8002 &
cd customer-service && python manage.py runserver 8001 &
cd cart-service && python manage.py runserver 8006 &
cd pay-service && python manage.py runserver 8008 &
cd ship-service && python manage.py runserver 8009 &
cd order-service && python manage.py runserver 8007 &
cd comment-rate-service && python manage.py runserver 8010 &
cd manager-service && python manage.py runserver 8003 &
cd catalog-service && python manage.py runserver 8004 &
cd recommender-ai-service && python manage.py runserver 8011 &
cd api-gateway && python manage.py runserver 8000
```

- [ ] **Step 2: Test landing page**

Open `http://localhost:8000/static/index.html`
Expected: Editorial landing page with Vietnamese text, working nav links.

- [ ] **Step 3: Test registration flow**

1. Click "Đăng ký / Đăng nhập"
2. Fill form and submit
3. Expected: Success alert, redirect to catalog

- [ ] **Step 4: Test catalog + add to cart**

1. Catalog page shows approved books
2. Click "Thêm vào giỏ" on a book
3. Expected: Success alert

- [ ] **Step 5: Test cart page**

1. Navigate to cart
2. Adjust quantities, verify total updates
3. Expected: Cart items displayed with correct totals

- [ ] **Step 6: Test order placement**

1. Click "Đặt Hàng" from cart
2. Select payment/shipping methods, submit
3. Expected: Order created, appears in history

- [ ] **Step 7: Test reviews + recommendations**

1. Navigate to reviews
2. Select book, rate, comment, submit
3. Expected: Review appears in list, recommendations update

- [ ] **Step 8: Test admin panel**

1. Navigate to admin
2. Staff tab: add/delete staff
3. Books tab: view all books, delete
4. Approve tab: approve pending books
5. Expected: All CRUD operations work

- [ ] **Step 9: Final commit**

```bash
git add -A
git commit -m "feat: complete BookStore frontend UI with editorial design"
```
