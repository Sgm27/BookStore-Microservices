# BookStore Microservices Implementation Plan

> **For agentic workers:** REQUIRED: Use superpowers:subagent-driven-development (if subagents available) or superpowers:executing-plans to implement this plan. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Rewrite a BookStore as 12 microservices using Django REST Framework with Docker Compose orchestration.

**Architecture:** Each service is an independent Django project with its own SQLite database, Dockerfile, and REST API. Services communicate via synchronous HTTP calls using the `requests` library. An API gateway routes all client requests to the appropriate service.

**Tech Stack:** Python 3.11, Django 5.x, Django REST Framework, requests, Docker, Docker Compose

---

## Chunk 1: Foundation Services (book-service, staff-service, customer-service)

These are standalone services with no inter-service dependencies. They can be built independently.

### Task 1: Create book-service

**Files:**
- Create: `book-service/requirements.txt`
- Create: `book-service/Dockerfile`
- Create: `book-service/manage.py`
- Create: `book-service/book_service/__init__.py`
- Create: `book-service/book_service/settings.py`
- Create: `book-service/book_service/urls.py`
- Create: `book-service/book_service/wsgi.py`
- Create: `book-service/app/__init__.py`
- Create: `book-service/app/models.py`
- Create: `book-service/app/serializers.py`
- Create: `book-service/app/views.py`
- Create: `book-service/app/urls.py`
- Create: `book-service/app/tests.py`

- [ ] **Step 1: Create Django project structure**

```
book-service/
├── Dockerfile
├── requirements.txt
├── manage.py
├── book_service/
│   ├── __init__.py
│   ├── settings.py
│   ├── urls.py
│   └── wsgi.py
└── app/
    ├── __init__.py
    ├── models.py
    ├── serializers.py
    ├── views.py
    ├── urls.py
    └── tests.py
```

`requirements.txt`:
```
django>=5.0,<6.0
djangorestframework>=3.15,<4.0
requests>=2.31,<3.0
```

`Dockerfile`:
```dockerfile
FROM python:3.11-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
RUN python manage.py migrate --run-syncdb
EXPOSE 8000
CMD ["python", "manage.py", "runserver", "0.0.0.0:8000"]
```

`settings.py` key config:
```python
INSTALLED_APPS = [
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
    'rest_framework',
    'app',
]
ALLOWED_HOSTS = ['*']
REST_FRAMEWORK = {
    'DEFAULT_RENDERER_CLASSES': [
        'rest_framework.renderers.JSONRenderer',
    ]
}
```

- [ ] **Step 2: Write Book model**

```python
# app/models.py
from django.db import models

class Book(models.Model):
    title = models.CharField(max_length=255)
    author = models.CharField(max_length=255)
    description = models.TextField(blank=True, default='')
    price = models.DecimalField(max_digits=10, decimal_places=2)
    stock = models.IntegerField(default=0)
    category = models.CharField(max_length=100, blank=True, default='')
    is_approved = models.BooleanField(default=False)
    created_by_staff_id = models.IntegerField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.title
```

- [ ] **Step 3: Write serializer**

```python
# app/serializers.py
from rest_framework import serializers
from .models import Book

class BookSerializer(serializers.ModelSerializer):
    class Meta:
        model = Book
        fields = '__all__'

class StockUpdateSerializer(serializers.Serializer):
    stock = serializers.IntegerField()
```

- [ ] **Step 4: Write views**

```python
# app/views.py
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from .models import Book
from .serializers import BookSerializer, StockUpdateSerializer

class BookListCreate(APIView):
    def get(self, request):
        books = Book.objects.all()
        category = request.query_params.get('category')
        author = request.query_params.get('author')
        if category:
            books = books.filter(category__icontains=category)
        if author:
            books = books.filter(author__icontains=author)
        serializer = BookSerializer(books, many=True)
        return Response(serializer.data)

    def post(self, request):
        serializer = BookSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

class BookDetail(APIView):
    def get(self, request, pk):
        try:
            book = Book.objects.get(pk=pk)
        except Book.DoesNotExist:
            return Response({'error': 'Book not found'}, status=status.HTTP_404_NOT_FOUND)
        serializer = BookSerializer(book)
        return Response(serializer.data)

    def put(self, request, pk):
        try:
            book = Book.objects.get(pk=pk)
        except Book.DoesNotExist:
            return Response({'error': 'Book not found'}, status=status.HTTP_404_NOT_FOUND)
        serializer = BookSerializer(book, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    def delete(self, request, pk):
        try:
            book = Book.objects.get(pk=pk)
        except Book.DoesNotExist:
            return Response({'error': 'Book not found'}, status=status.HTTP_404_NOT_FOUND)
        book.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)

class BookStockUpdate(APIView):
    def patch(self, request, pk):
        try:
            book = Book.objects.get(pk=pk)
        except Book.DoesNotExist:
            return Response({'error': 'Book not found'}, status=status.HTTP_404_NOT_FOUND)
        serializer = StockUpdateSerializer(data=request.data)
        if serializer.is_valid():
            book.stock = serializer.validated_data['stock']
            book.save()
            return Response(BookSerializer(book).data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

class BookApprove(APIView):
    def put(self, request, pk):
        try:
            book = Book.objects.get(pk=pk)
        except Book.DoesNotExist:
            return Response({'error': 'Book not found'}, status=status.HTTP_404_NOT_FOUND)
        book.is_approved = True
        book.save()
        return Response(BookSerializer(book).data)
```

- [ ] **Step 5: Write URLs**

```python
# app/urls.py
from django.urls import path
from . import views

urlpatterns = [
    path('books/', views.BookListCreate.as_view()),
    path('books/<int:pk>/', views.BookDetail.as_view()),
    path('books/<int:pk>/stock/', views.BookStockUpdate.as_view()),
    path('books/<int:pk>/approve/', views.BookApprove.as_view()),
]

# book_service/urls.py
from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include('app.urls')),
]
```

- [ ] **Step 6: Write tests**

```python
# app/tests.py
from django.test import TestCase
from rest_framework.test import APIClient
from .models import Book

class BookAPITest(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.book_data = {
            'title': 'Test Book',
            'author': 'Test Author',
            'price': '29.99',
            'stock': 10,
            'category': 'fiction'
        }

    def test_create_book(self):
        response = self.client.post('/books/', self.book_data, format='json')
        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.data['title'], 'Test Book')

    def test_list_books(self):
        Book.objects.create(**{**self.book_data, 'price': 29.99})
        response = self.client.get('/books/')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.data), 1)

    def test_get_book_detail(self):
        book = Book.objects.create(**{**self.book_data, 'price': 29.99})
        response = self.client.get(f'/books/{book.id}/')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data['title'], 'Test Book')

    def test_get_book_not_found(self):
        response = self.client.get('/books/999/')
        self.assertEqual(response.status_code, 404)

    def test_update_book(self):
        book = Book.objects.create(**{**self.book_data, 'price': 29.99})
        response = self.client.put(f'/books/{book.id}/', {'title': 'Updated'}, format='json')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data['title'], 'Updated')

    def test_delete_book(self):
        book = Book.objects.create(**{**self.book_data, 'price': 29.99})
        response = self.client.delete(f'/books/{book.id}/')
        self.assertEqual(response.status_code, 204)
        self.assertEqual(Book.objects.count(), 0)

    def test_update_stock(self):
        book = Book.objects.create(**{**self.book_data, 'price': 29.99})
        response = self.client.patch(f'/books/{book.id}/stock/', {'stock': 5}, format='json')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data['stock'], 5)

    def test_approve_book(self):
        book = Book.objects.create(**{**self.book_data, 'price': 29.99})
        response = self.client.put(f'/books/{book.id}/approve/')
        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.data['is_approved'])

    def test_filter_by_category(self):
        Book.objects.create(**{**self.book_data, 'price': 29.99})
        Book.objects.create(title='Sci-Fi Book', author='Author2', price=19.99, stock=5, category='sci-fi')
        response = self.client.get('/books/?category=fiction')
        self.assertEqual(len(response.data), 1)
        self.assertEqual(response.data[0]['category'], 'fiction')
```

- [ ] **Step 7: Run migrations and tests**

Run: `cd book-service && python manage.py makemigrations app && python manage.py migrate && python manage.py test`
Expected: All tests pass

- [ ] **Step 8: Commit**

```bash
git add book-service/
git commit -m "feat: add book-service with CRUD, stock update, approve, and filtering"
```

---

### Task 2: Create staff-service

**Files:**
- Create: `staff-service/requirements.txt`
- Create: `staff-service/Dockerfile`
- Create: `staff-service/manage.py`
- Create: `staff-service/staff_service/__init__.py`
- Create: `staff-service/staff_service/settings.py`
- Create: `staff-service/staff_service/urls.py`
- Create: `staff-service/staff_service/wsgi.py`
- Create: `staff-service/app/__init__.py`
- Create: `staff-service/app/models.py`
- Create: `staff-service/app/serializers.py`
- Create: `staff-service/app/views.py`
- Create: `staff-service/app/urls.py`
- Create: `staff-service/app/tests.py`

- [ ] **Step 1: Create Django project structure**

Same pattern as book-service. `requirements.txt` same. `Dockerfile` same. `settings.py` same pattern (project name: `staff_service`).

- [ ] **Step 2: Write Staff model**

```python
# app/models.py
from django.db import models

class Staff(models.Model):
    name = models.CharField(max_length=255)
    email = models.EmailField(unique=True)
    role = models.CharField(max_length=100, default='staff')
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name
```

- [ ] **Step 3: Write serializer**

```python
# app/serializers.py
from rest_framework import serializers
from .models import Staff

class StaffSerializer(serializers.ModelSerializer):
    class Meta:
        model = Staff
        fields = '__all__'
```

- [ ] **Step 4: Write views**

```python
# app/views.py
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from .models import Staff
from .serializers import StaffSerializer

class StaffListCreate(APIView):
    def get(self, request):
        staff = Staff.objects.all()
        serializer = StaffSerializer(staff, many=True)
        return Response(serializer.data)

    def post(self, request):
        serializer = StaffSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

class StaffDetail(APIView):
    def get(self, request, pk):
        try:
            staff = Staff.objects.get(pk=pk)
        except Staff.DoesNotExist:
            return Response({'error': 'Staff not found'}, status=status.HTTP_404_NOT_FOUND)
        serializer = StaffSerializer(staff)
        return Response(serializer.data)

    def put(self, request, pk):
        try:
            staff = Staff.objects.get(pk=pk)
        except Staff.DoesNotExist:
            return Response({'error': 'Staff not found'}, status=status.HTTP_404_NOT_FOUND)
        serializer = StaffSerializer(staff, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    def delete(self, request, pk):
        try:
            staff = Staff.objects.get(pk=pk)
        except Staff.DoesNotExist:
            return Response({'error': 'Staff not found'}, status=status.HTTP_404_NOT_FOUND)
        staff.is_active = False
        staff.save()
        return Response(status=status.HTTP_204_NO_CONTENT)
```

- [ ] **Step 5: Write URLs**

```python
# app/urls.py
from django.urls import path
from . import views

urlpatterns = [
    path('staff/', views.StaffListCreate.as_view()),
    path('staff/<int:pk>/', views.StaffDetail.as_view()),
]
```

- [ ] **Step 6: Write tests**

```python
# app/tests.py
from django.test import TestCase
from rest_framework.test import APIClient
from .models import Staff

class StaffAPITest(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.staff_data = {'name': 'John', 'email': 'john@test.com', 'role': 'staff'}

    def test_create_staff(self):
        response = self.client.post('/staff/', self.staff_data, format='json')
        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.data['name'], 'John')

    def test_list_staff(self):
        Staff.objects.create(**self.staff_data)
        response = self.client.get('/staff/')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.data), 1)

    def test_get_staff_detail(self):
        staff = Staff.objects.create(**self.staff_data)
        response = self.client.get(f'/staff/{staff.id}/')
        self.assertEqual(response.status_code, 200)

    def test_update_staff(self):
        staff = Staff.objects.create(**self.staff_data)
        response = self.client.put(f'/staff/{staff.id}/', {'name': 'Jane'}, format='json')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data['name'], 'Jane')

    def test_soft_delete_staff(self):
        staff = Staff.objects.create(**self.staff_data)
        response = self.client.delete(f'/staff/{staff.id}/')
        self.assertEqual(response.status_code, 204)
        staff.refresh_from_db()
        self.assertFalse(staff.is_active)

    def test_staff_not_found(self):
        response = self.client.get('/staff/999/')
        self.assertEqual(response.status_code, 404)
```

- [ ] **Step 7: Run migrations and tests**

Run: `cd staff-service && python manage.py makemigrations app && python manage.py migrate && python manage.py test`
Expected: All tests pass

- [ ] **Step 8: Commit**

```bash
git add staff-service/
git commit -m "feat: add staff-service with CRUD and soft delete"
```

---

### Task 3: Create customer-service (standalone, no cart call yet)

**Files:**
- Create: `customer-service/requirements.txt`
- Create: `customer-service/Dockerfile`
- Create: `customer-service/manage.py`
- Create: `customer-service/customer_service/__init__.py`
- Create: `customer-service/customer_service/settings.py`
- Create: `customer-service/customer_service/urls.py`
- Create: `customer-service/customer_service/wsgi.py`
- Create: `customer-service/app/__init__.py`
- Create: `customer-service/app/models.py`
- Create: `customer-service/app/serializers.py`
- Create: `customer-service/app/views.py`
- Create: `customer-service/app/urls.py`
- Create: `customer-service/app/tests.py`

- [ ] **Step 1: Create Django project structure**

Same pattern. `settings.py` includes:
```python
CART_SERVICE_URL = os.environ.get('CART_SERVICE_URL', 'http://localhost:8006')
```

- [ ] **Step 2: Write Customer model**

```python
# app/models.py
from django.db import models

class Customer(models.Model):
    name = models.CharField(max_length=255)
    email = models.EmailField(unique=True)
    phone = models.CharField(max_length=20, blank=True, default='')
    address = models.TextField(blank=True, default='')
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name
```

- [ ] **Step 3: Write serializer**

```python
# app/serializers.py
from rest_framework import serializers
from .models import Customer

class CustomerSerializer(serializers.ModelSerializer):
    class Meta:
        model = Customer
        fields = '__all__'
```

- [ ] **Step 4: Write views (with cart auto-creation)**

```python
# app/views.py
import requests
from django.conf import settings
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status as http_status
from .models import Customer
from .serializers import CustomerSerializer

class CustomerListCreate(APIView):
    def get(self, request):
        customers = Customer.objects.all()
        serializer = CustomerSerializer(customers, many=True)
        return Response(serializer.data)

    def post(self, request):
        serializer = CustomerSerializer(data=request.data)
        if serializer.is_valid():
            customer = serializer.save()
            # Auto-create cart
            try:
                requests.post(
                    f'{settings.CART_SERVICE_URL}/carts/',
                    json={'customer_id': customer.id},
                    timeout=5
                )
            except requests.RequestException:
                pass  # Cart creation failure should not block registration
            return Response(serializer.data, status=http_status.HTTP_201_CREATED)
        return Response(serializer.errors, status=http_status.HTTP_400_BAD_REQUEST)

class CustomerDetail(APIView):
    def get(self, request, pk):
        try:
            customer = Customer.objects.get(pk=pk)
        except Customer.DoesNotExist:
            return Response({'error': 'Customer not found'}, status=http_status.HTTP_404_NOT_FOUND)
        serializer = CustomerSerializer(customer)
        return Response(serializer.data)

    def put(self, request, pk):
        try:
            customer = Customer.objects.get(pk=pk)
        except Customer.DoesNotExist:
            return Response({'error': 'Customer not found'}, status=http_status.HTTP_404_NOT_FOUND)
        serializer = CustomerSerializer(customer, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=http_status.HTTP_400_BAD_REQUEST)
```

- [ ] **Step 5: Write URLs**

```python
# app/urls.py
from django.urls import path
from . import views

urlpatterns = [
    path('customers/', views.CustomerListCreate.as_view()),
    path('customers/<int:pk>/', views.CustomerDetail.as_view()),
]
```

- [ ] **Step 6: Write tests**

```python
# app/tests.py
from unittest.mock import patch, MagicMock
from django.test import TestCase
from rest_framework.test import APIClient
from .models import Customer

class CustomerAPITest(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.customer_data = {
            'name': 'Alice',
            'email': 'alice@test.com',
            'phone': '0123456789',
            'address': '123 Street'
        }

    @patch('app.views.requests.post')
    def test_create_customer_auto_creates_cart(self, mock_post):
        mock_post.return_value = MagicMock(status_code=201)
        response = self.client.post('/customers/', self.customer_data, format='json')
        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.data['name'], 'Alice')
        mock_post.assert_called_once()

    @patch('app.views.requests.post')
    def test_create_customer_cart_failure_still_succeeds(self, mock_post):
        mock_post.side_effect = Exception('Connection refused')
        response = self.client.post('/customers/', self.customer_data, format='json')
        self.assertEqual(response.status_code, 201)

    def test_list_customers(self):
        Customer.objects.create(**self.customer_data)
        response = self.client.get('/customers/')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.data), 1)

    def test_get_customer_detail(self):
        customer = Customer.objects.create(**self.customer_data)
        response = self.client.get(f'/customers/{customer.id}/')
        self.assertEqual(response.status_code, 200)

    def test_update_customer(self):
        customer = Customer.objects.create(**self.customer_data)
        response = self.client.put(f'/customers/{customer.id}/', {'name': 'Bob'}, format='json')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data['name'], 'Bob')

    def test_customer_not_found(self):
        response = self.client.get('/customers/999/')
        self.assertEqual(response.status_code, 404)

    def test_duplicate_email(self):
        Customer.objects.create(**self.customer_data)
        response = self.client.post('/customers/', self.customer_data, format='json')
        self.assertEqual(response.status_code, 400)
```

- [ ] **Step 7: Run migrations and tests**

Run: `cd customer-service && python manage.py makemigrations app && python manage.py migrate && python manage.py test`
Expected: All tests pass

- [ ] **Step 8: Commit**

```bash
git add customer-service/
git commit -m "feat: add customer-service with auto cart creation"
```

---

## Chunk 2: Cart, Pay, Ship Services

### Task 4: Create cart-service

**Files:**
- Create: `cart-service/` (same project structure pattern)
- Key: `app/models.py`, `app/views.py`, `app/serializers.py`, `app/urls.py`, `app/tests.py`

- [ ] **Step 1: Create Django project structure**

`settings.py` includes:
```python
BOOK_SERVICE_URL = os.environ.get('BOOK_SERVICE_URL', 'http://localhost:8005')
```

- [ ] **Step 2: Write models**

```python
# app/models.py
from django.db import models

class Cart(models.Model):
    customer_id = models.IntegerField(unique=True)
    created_at = models.DateTimeField(auto_now_add=True)

class CartItem(models.Model):
    cart = models.ForeignKey(Cart, on_delete=models.CASCADE, related_name='items')
    book_id = models.IntegerField()
    quantity = models.IntegerField(default=1)

    class Meta:
        unique_together = ('cart', 'book_id')
```

- [ ] **Step 3: Write serializers**

```python
# app/serializers.py
from rest_framework import serializers
from .models import Cart, CartItem

class CartItemSerializer(serializers.ModelSerializer):
    class Meta:
        model = CartItem
        fields = '__all__'

class CartSerializer(serializers.ModelSerializer):
    items = CartItemSerializer(many=True, read_only=True)

    class Meta:
        model = Cart
        fields = '__all__'

class AddCartItemSerializer(serializers.Serializer):
    book_id = serializers.IntegerField()
    quantity = serializers.IntegerField(default=1)
```

- [ ] **Step 4: Write views**

```python
# app/views.py
import requests as http_requests
from django.conf import settings
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from .models import Cart, CartItem
from .serializers import CartSerializer, CartItemSerializer, AddCartItemSerializer

class CartCreate(APIView):
    def post(self, request):
        customer_id = request.data.get('customer_id')
        if not customer_id:
            return Response({'error': 'customer_id required'}, status=status.HTTP_400_BAD_REQUEST)
        cart, created = Cart.objects.get_or_create(customer_id=customer_id)
        serializer = CartSerializer(cart)
        return Response(serializer.data, status=status.HTTP_201_CREATED if created else status.HTTP_200_OK)

class CartDetail(APIView):
    def get(self, request, customer_id):
        try:
            cart = Cart.objects.get(customer_id=customer_id)
        except Cart.DoesNotExist:
            return Response({'error': 'Cart not found'}, status=status.HTTP_404_NOT_FOUND)
        serializer = CartSerializer(cart)
        return Response(serializer.data)

class CartItemAdd(APIView):
    def post(self, request, customer_id):
        try:
            cart = Cart.objects.get(customer_id=customer_id)
        except Cart.DoesNotExist:
            return Response({'error': 'Cart not found'}, status=status.HTTP_404_NOT_FOUND)

        serializer = AddCartItemSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        book_id = serializer.validated_data['book_id']
        quantity = serializer.validated_data['quantity']

        # Validate book exists
        try:
            resp = http_requests.get(f'{settings.BOOK_SERVICE_URL}/books/{book_id}/', timeout=5)
            if resp.status_code != 200:
                return Response({'error': 'Book not found'}, status=status.HTTP_404_NOT_FOUND)
            book = resp.json()
            if book.get('stock', 0) < quantity:
                return Response({'error': 'Not enough stock'}, status=status.HTTP_400_BAD_REQUEST)
        except http_requests.RequestException:
            return Response({'error': 'Book service unavailable'}, status=status.HTTP_503_SERVICE_UNAVAILABLE)

        item, created = CartItem.objects.get_or_create(cart=cart, book_id=book_id, defaults={'quantity': quantity})
        if not created:
            item.quantity += quantity
            item.save()

        return Response(CartItemSerializer(item).data, status=status.HTTP_201_CREATED)

class CartItemUpdate(APIView):
    def put(self, request, customer_id, item_id):
        try:
            cart = Cart.objects.get(customer_id=customer_id)
            item = CartItem.objects.get(id=item_id, cart=cart)
        except (Cart.DoesNotExist, CartItem.DoesNotExist):
            return Response({'error': 'Not found'}, status=status.HTTP_404_NOT_FOUND)

        quantity = request.data.get('quantity')
        if quantity is None or int(quantity) < 1:
            return Response({'error': 'Invalid quantity'}, status=status.HTTP_400_BAD_REQUEST)
        item.quantity = int(quantity)
        item.save()
        return Response(CartItemSerializer(item).data)

    def delete(self, request, customer_id, item_id):
        try:
            cart = Cart.objects.get(customer_id=customer_id)
            item = CartItem.objects.get(id=item_id, cart=cart)
        except (Cart.DoesNotExist, CartItem.DoesNotExist):
            return Response({'error': 'Not found'}, status=status.HTTP_404_NOT_FOUND)
        item.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)

class CartItemsClear(APIView):
    def delete(self, request, customer_id):
        try:
            cart = Cart.objects.get(customer_id=customer_id)
        except Cart.DoesNotExist:
            return Response({'error': 'Cart not found'}, status=status.HTTP_404_NOT_FOUND)
        cart.items.all().delete()
        return Response(status=status.HTTP_204_NO_CONTENT)
```

- [ ] **Step 5: Write URLs**

```python
# app/urls.py
from django.urls import path
from . import views

urlpatterns = [
    path('carts/', views.CartCreate.as_view()),
    path('carts/<int:customer_id>/', views.CartDetail.as_view()),
    path('carts/<int:customer_id>/items/', views.CartItemAdd.as_view()),
    path('carts/<int:customer_id>/items/<int:item_id>/', views.CartItemUpdate.as_view()),
    path('carts/<int:customer_id>/clear/', views.CartItemsClear.as_view()),
]
```

- [ ] **Step 6: Write tests**

```python
# app/tests.py
from unittest.mock import patch, MagicMock
from django.test import TestCase
from rest_framework.test import APIClient
from .models import Cart, CartItem

class CartAPITest(TestCase):
    def setUp(self):
        self.client = APIClient()

    def test_create_cart(self):
        response = self.client.post('/carts/', {'customer_id': 1}, format='json')
        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.data['customer_id'], 1)

    def test_create_cart_duplicate_returns_existing(self):
        self.client.post('/carts/', {'customer_id': 1}, format='json')
        response = self.client.post('/carts/', {'customer_id': 1}, format='json')
        self.assertEqual(response.status_code, 200)

    def test_get_cart(self):
        Cart.objects.create(customer_id=1)
        response = self.client.get('/carts/1/')
        self.assertEqual(response.status_code, 200)

    def test_get_cart_not_found(self):
        response = self.client.get('/carts/999/')
        self.assertEqual(response.status_code, 404)

    @patch('app.views.http_requests.get')
    def test_add_item_to_cart(self, mock_get):
        Cart.objects.create(customer_id=1)
        mock_get.return_value = MagicMock(status_code=200, json=lambda: {'id': 1, 'stock': 10})
        response = self.client.post('/carts/1/items/', {'book_id': 1, 'quantity': 2}, format='json')
        self.assertEqual(response.status_code, 201)

    @patch('app.views.http_requests.get')
    def test_add_item_not_enough_stock(self, mock_get):
        Cart.objects.create(customer_id=1)
        mock_get.return_value = MagicMock(status_code=200, json=lambda: {'id': 1, 'stock': 1})
        response = self.client.post('/carts/1/items/', {'book_id': 1, 'quantity': 5}, format='json')
        self.assertEqual(response.status_code, 400)

    def test_update_cart_item(self):
        cart = Cart.objects.create(customer_id=1)
        item = CartItem.objects.create(cart=cart, book_id=1, quantity=1)
        response = self.client.put(f'/carts/1/items/{item.id}/', {'quantity': 3}, format='json')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data['quantity'], 3)

    def test_delete_cart_item(self):
        cart = Cart.objects.create(customer_id=1)
        item = CartItem.objects.create(cart=cart, book_id=1, quantity=1)
        response = self.client.delete(f'/carts/1/items/{item.id}/')
        self.assertEqual(response.status_code, 204)

    def test_clear_cart(self):
        cart = Cart.objects.create(customer_id=1)
        CartItem.objects.create(cart=cart, book_id=1, quantity=1)
        CartItem.objects.create(cart=cart, book_id=2, quantity=2)
        response = self.client.delete('/carts/1/clear/')
        self.assertEqual(response.status_code, 204)
        self.assertEqual(CartItem.objects.filter(cart=cart).count(), 0)
```

- [ ] **Step 7: Run migrations and tests**

Run: `cd cart-service && python manage.py makemigrations app && python manage.py migrate && python manage.py test`
Expected: All tests pass

- [ ] **Step 8: Commit**

```bash
git add cart-service/
git commit -m "feat: add cart-service with items management and book validation"
```

---

### Task 5: Create pay-service

**Files:**
- Create: `pay-service/` (same project structure pattern)

- [ ] **Step 1: Create Django project structure**

- [ ] **Step 2: Write Payment model**

```python
# app/models.py
from django.db import models

class Payment(models.Model):
    METHOD_CHOICES = [('cod', 'Cash on Delivery'), ('credit_card', 'Credit Card'), ('banking', 'Banking')]
    STATUS_CHOICES = [('pending', 'Pending'), ('completed', 'Completed'), ('failed', 'Failed')]

    order_id = models.IntegerField()
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    method = models.CharField(max_length=20, choices=METHOD_CHOICES)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    created_at = models.DateTimeField(auto_now_add=True)
```

- [ ] **Step 3: Write serializer**

```python
# app/serializers.py
from rest_framework import serializers
from .models import Payment

class PaymentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Payment
        fields = '__all__'
```

- [ ] **Step 4: Write views**

```python
# app/views.py
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from .models import Payment
from .serializers import PaymentSerializer

class PaymentCreate(APIView):
    def post(self, request):
        serializer = PaymentSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

class PaymentByOrder(APIView):
    def get(self, request, order_id):
        payments = Payment.objects.filter(order_id=order_id)
        serializer = PaymentSerializer(payments, many=True)
        return Response(serializer.data)

class PaymentConfirm(APIView):
    def patch(self, request, pk):
        try:
            payment = Payment.objects.get(pk=pk)
        except Payment.DoesNotExist:
            return Response({'error': 'Payment not found'}, status=status.HTTP_404_NOT_FOUND)
        payment.status = 'completed'
        payment.save()
        return Response(PaymentSerializer(payment).data)
```

- [ ] **Step 5: Write URLs**

```python
# app/urls.py
from django.urls import path
from . import views

urlpatterns = [
    path('payments/', views.PaymentCreate.as_view()),
    path('payments/order/<int:order_id>/', views.PaymentByOrder.as_view()),
    path('payments/<int:pk>/confirm/', views.PaymentConfirm.as_view()),
]
```

- [ ] **Step 6: Write tests**

```python
# app/tests.py
from django.test import TestCase
from rest_framework.test import APIClient
from .models import Payment

class PaymentAPITest(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.payment_data = {'order_id': 1, 'amount': '99.99', 'method': 'cod'}

    def test_create_payment(self):
        response = self.client.post('/payments/', self.payment_data, format='json')
        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.data['status'], 'pending')

    def test_get_payment_by_order(self):
        Payment.objects.create(order_id=1, amount=99.99, method='cod')
        response = self.client.get('/payments/order/1/')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.data), 1)

    def test_confirm_payment(self):
        payment = Payment.objects.create(order_id=1, amount=99.99, method='cod')
        response = self.client.patch(f'/payments/{payment.id}/confirm/')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data['status'], 'completed')

    def test_confirm_payment_not_found(self):
        response = self.client.patch('/payments/999/confirm/')
        self.assertEqual(response.status_code, 404)
```

- [ ] **Step 7: Run migrations and tests**
- [ ] **Step 8: Commit**

```bash
git add pay-service/
git commit -m "feat: add pay-service with payment creation and confirmation"
```

---

### Task 6: Create ship-service

**Files:**
- Create: `ship-service/` (same project structure pattern)

- [ ] **Step 1: Create Django project structure**

- [ ] **Step 2: Write Shipment model**

```python
# app/models.py
import uuid
from django.db import models

class Shipment(models.Model):
    METHOD_CHOICES = [('standard', 'Standard'), ('express', 'Express')]
    STATUS_CHOICES = [('pending', 'Pending'), ('shipped', 'Shipped'), ('delivered', 'Delivered')]

    order_id = models.IntegerField()
    address = models.TextField()
    method = models.CharField(max_length=20, choices=METHOD_CHOICES, default='standard')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    tracking_code = models.CharField(max_length=50, unique=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def save(self, *args, **kwargs):
        if not self.tracking_code:
            self.tracking_code = uuid.uuid4().hex[:12].upper()
        super().save(*args, **kwargs)
```

- [ ] **Step 3: Write serializer**

```python
# app/serializers.py
from rest_framework import serializers
from .models import Shipment

class ShipmentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Shipment
        fields = '__all__'
        read_only_fields = ['tracking_code']

class ShipmentStatusSerializer(serializers.Serializer):
    status = serializers.ChoiceField(choices=['pending', 'shipped', 'delivered'])
```

- [ ] **Step 4: Write views**

```python
# app/views.py
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from .models import Shipment
from .serializers import ShipmentSerializer, ShipmentStatusSerializer

class ShipmentCreate(APIView):
    def post(self, request):
        serializer = ShipmentSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

class ShipmentByOrder(APIView):
    def get(self, request, order_id):
        shipments = Shipment.objects.filter(order_id=order_id)
        serializer = ShipmentSerializer(shipments, many=True)
        return Response(serializer.data)

class ShipmentStatusUpdate(APIView):
    def patch(self, request, pk):
        try:
            shipment = Shipment.objects.get(pk=pk)
        except Shipment.DoesNotExist:
            return Response({'error': 'Shipment not found'}, status=status.HTTP_404_NOT_FOUND)
        serializer = ShipmentStatusSerializer(data=request.data)
        if serializer.is_valid():
            shipment.status = serializer.validated_data['status']
            shipment.save()
            return Response(ShipmentSerializer(shipment).data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
```

- [ ] **Step 5: Write URLs**

```python
# app/urls.py
from django.urls import path
from . import views

urlpatterns = [
    path('shipments/', views.ShipmentCreate.as_view()),
    path('shipments/order/<int:order_id>/', views.ShipmentByOrder.as_view()),
    path('shipments/<int:pk>/status/', views.ShipmentStatusUpdate.as_view()),
]
```

- [ ] **Step 6: Write tests**

```python
# app/tests.py
from django.test import TestCase
from rest_framework.test import APIClient
from .models import Shipment

class ShipmentAPITest(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.shipment_data = {'order_id': 1, 'address': '123 Street', 'method': 'express'}

    def test_create_shipment(self):
        response = self.client.post('/shipments/', self.shipment_data, format='json')
        self.assertEqual(response.status_code, 201)
        self.assertTrue(response.data['tracking_code'])

    def test_get_shipment_by_order(self):
        Shipment.objects.create(**self.shipment_data)
        response = self.client.get('/shipments/order/1/')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.data), 1)

    def test_update_shipment_status(self):
        shipment = Shipment.objects.create(**self.shipment_data)
        response = self.client.patch(f'/shipments/{shipment.id}/status/', {'status': 'shipped'}, format='json')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data['status'], 'shipped')

    def test_shipment_not_found(self):
        response = self.client.patch('/shipments/999/status/', {'status': 'shipped'}, format='json')
        self.assertEqual(response.status_code, 404)

    def test_auto_tracking_code(self):
        shipment = Shipment.objects.create(**self.shipment_data)
        self.assertEqual(len(shipment.tracking_code), 12)
```

- [ ] **Step 7: Run migrations and tests**
- [ ] **Step 8: Commit**

```bash
git add ship-service/
git commit -m "feat: add ship-service with shipment tracking"
```

---

## Chunk 3: Order, Comment-Rate, Manager, Catalog, Recommender Services

### Task 7: Create order-service

**Files:**
- Create: `order-service/` (same project structure pattern)

- [ ] **Step 1: Create Django project structure**

`settings.py` includes:
```python
CART_SERVICE_URL = os.environ.get('CART_SERVICE_URL', 'http://localhost:8006')
BOOK_SERVICE_URL = os.environ.get('BOOK_SERVICE_URL', 'http://localhost:8005')
PAY_SERVICE_URL = os.environ.get('PAY_SERVICE_URL', 'http://localhost:8008')
SHIP_SERVICE_URL = os.environ.get('SHIP_SERVICE_URL', 'http://localhost:8009')
CUSTOMER_SERVICE_URL = os.environ.get('CUSTOMER_SERVICE_URL', 'http://localhost:8001')
```

- [ ] **Step 2: Write models**

```python
# app/models.py
from django.db import models

class Order(models.Model):
    STATUS_CHOICES = [
        ('pending', 'Pending'), ('paid', 'Paid'),
        ('shipping', 'Shipping'), ('delivered', 'Delivered'), ('cancelled', 'Cancelled')
    ]

    customer_id = models.IntegerField()
    total_amount = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    payment_method = models.CharField(max_length=20)
    shipping_method = models.CharField(max_length=20, default='standard')
    created_at = models.DateTimeField(auto_now_add=True)

class OrderItem(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name='items')
    book_id = models.IntegerField()
    quantity = models.IntegerField()
    price = models.DecimalField(max_digits=10, decimal_places=2)
```

- [ ] **Step 3: Write serializers**

```python
# app/serializers.py
from rest_framework import serializers
from .models import Order, OrderItem

class OrderItemSerializer(serializers.ModelSerializer):
    class Meta:
        model = OrderItem
        fields = '__all__'

class OrderSerializer(serializers.ModelSerializer):
    items = OrderItemSerializer(many=True, read_only=True)

    class Meta:
        model = Order
        fields = '__all__'

class CreateOrderSerializer(serializers.Serializer):
    customer_id = serializers.IntegerField()
    payment_method = serializers.ChoiceField(choices=['cod', 'credit_card', 'banking'])
    shipping_method = serializers.ChoiceField(choices=['standard', 'express'], default='standard')
    address = serializers.CharField()

class OrderStatusSerializer(serializers.Serializer):
    status = serializers.ChoiceField(choices=['pending', 'paid', 'shipping', 'delivered', 'cancelled'])
```

- [ ] **Step 4: Write views**

```python
# app/views.py
from decimal import Decimal
import requests as http_requests
from django.conf import settings
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from .models import Order, OrderItem
from .serializers import OrderSerializer, CreateOrderSerializer, OrderStatusSerializer

class OrderCreate(APIView):
    def get(self, request):
        customer_id = request.query_params.get('customer_id')
        orders = Order.objects.all()
        if customer_id:
            orders = orders.filter(customer_id=customer_id)
        serializer = OrderSerializer(orders, many=True)
        return Response(serializer.data)

    def post(self, request):
        serializer = CreateOrderSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        data = serializer.validated_data
        customer_id = data['customer_id']

        # 1. Get cart items
        try:
            cart_resp = http_requests.get(
                f'{settings.CART_SERVICE_URL}/carts/{customer_id}/', timeout=5
            )
            if cart_resp.status_code != 200:
                return Response({'error': 'Cart not found'}, status=status.HTTP_404_NOT_FOUND)
            cart_data = cart_resp.json()
        except http_requests.RequestException:
            return Response({'error': 'Cart service unavailable'}, status=status.HTTP_503_SERVICE_UNAVAILABLE)

        cart_items = cart_data.get('items', [])
        if not cart_items:
            return Response({'error': 'Cart is empty'}, status=status.HTTP_400_BAD_REQUEST)

        # 2. Get book prices and validate stock
        order_items = []
        total = Decimal('0')
        for item in cart_items:
            try:
                book_resp = http_requests.get(
                    f'{settings.BOOK_SERVICE_URL}/books/{item["book_id"]}/', timeout=5
                )
                if book_resp.status_code != 200:
                    return Response({'error': f'Book {item["book_id"]} not found'}, status=status.HTTP_404_NOT_FOUND)
                book = book_resp.json()
            except http_requests.RequestException:
                return Response({'error': 'Book service unavailable'}, status=status.HTTP_503_SERVICE_UNAVAILABLE)

            if book['stock'] < item['quantity']:
                return Response(
                    {'error': f'Not enough stock for book {book["title"]}'},
                    status=status.HTTP_400_BAD_REQUEST
                )

            price = Decimal(str(book['price']))
            order_items.append({
                'book_id': item['book_id'],
                'quantity': item['quantity'],
                'price': price
            })
            total += price * item['quantity']

        # 3. Create order
        order = Order.objects.create(
            customer_id=customer_id,
            total_amount=total,
            payment_method=data['payment_method'],
            shipping_method=data['shipping_method']
        )

        for oi in order_items:
            OrderItem.objects.create(order=order, **oi)

        # 4. Deduct stock
        for oi in order_items:
            try:
                book_resp = http_requests.get(
                    f'{settings.BOOK_SERVICE_URL}/books/{oi["book_id"]}/', timeout=5
                )
                book = book_resp.json()
                new_stock = book['stock'] - oi['quantity']
                http_requests.patch(
                    f'{settings.BOOK_SERVICE_URL}/books/{oi["book_id"]}/stock/',
                    json={'stock': new_stock}, timeout=5
                )
            except http_requests.RequestException:
                pass

        # 5. Create payment
        try:
            http_requests.post(
                f'{settings.PAY_SERVICE_URL}/payments/',
                json={'order_id': order.id, 'amount': str(total), 'method': data['payment_method']},
                timeout=5
            )
        except http_requests.RequestException:
            pass

        # 6. Create shipment
        try:
            http_requests.post(
                f'{settings.SHIP_SERVICE_URL}/shipments/',
                json={
                    'order_id': order.id,
                    'address': data['address'],
                    'method': data['shipping_method']
                },
                timeout=5
            )
        except http_requests.RequestException:
            pass

        # 7. Clear cart
        try:
            http_requests.delete(
                f'{settings.CART_SERVICE_URL}/carts/{customer_id}/clear/', timeout=5
            )
        except http_requests.RequestException:
            pass

        return Response(OrderSerializer(order).data, status=status.HTTP_201_CREATED)

class OrderDetail(APIView):
    def get(self, request, pk):
        try:
            order = Order.objects.get(pk=pk)
        except Order.DoesNotExist:
            return Response({'error': 'Order not found'}, status=status.HTTP_404_NOT_FOUND)
        return Response(OrderSerializer(order).data)

class OrderStatusUpdate(APIView):
    def patch(self, request, pk):
        try:
            order = Order.objects.get(pk=pk)
        except Order.DoesNotExist:
            return Response({'error': 'Order not found'}, status=status.HTTP_404_NOT_FOUND)
        serializer = OrderStatusSerializer(data=request.data)
        if serializer.is_valid():
            order.status = serializer.validated_data['status']
            order.save()
            return Response(OrderSerializer(order).data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
```

- [ ] **Step 5: Write URLs**

```python
# app/urls.py
from django.urls import path
from . import views

urlpatterns = [
    path('orders/', views.OrderCreate.as_view()),
    path('orders/<int:pk>/', views.OrderDetail.as_view()),
    path('orders/<int:pk>/status/', views.OrderStatusUpdate.as_view()),
]
```

- [ ] **Step 6: Write tests**

```python
# app/tests.py
from unittest.mock import patch, MagicMock
from django.test import TestCase
from rest_framework.test import APIClient
from .models import Order, OrderItem

class OrderAPITest(TestCase):
    def setUp(self):
        self.client = APIClient()

    @patch('app.views.http_requests.delete')
    @patch('app.views.http_requests.post')
    @patch('app.views.http_requests.patch')
    @patch('app.views.http_requests.get')
    def test_create_order(self, mock_get, mock_patch, mock_post, mock_delete):
        cart_response = MagicMock(status_code=200, json=lambda: {
            'id': 1, 'customer_id': 1,
            'items': [{'book_id': 1, 'quantity': 2}]
        })
        book_response = MagicMock(status_code=200, json=lambda: {
            'id': 1, 'title': 'Test', 'price': '29.99', 'stock': 10
        })
        mock_get.side_effect = [cart_response, book_response, book_response]
        mock_post.return_value = MagicMock(status_code=201)
        mock_patch.return_value = MagicMock(status_code=200)
        mock_delete.return_value = MagicMock(status_code=204)

        response = self.client.post('/orders/', {
            'customer_id': 1, 'payment_method': 'cod',
            'shipping_method': 'standard', 'address': '123 Street'
        }, format='json')
        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.data['customer_id'], 1)

    @patch('app.views.http_requests.get')
    def test_create_order_empty_cart(self, mock_get):
        mock_get.return_value = MagicMock(status_code=200, json=lambda: {
            'id': 1, 'customer_id': 1, 'items': []
        })
        response = self.client.post('/orders/', {
            'customer_id': 1, 'payment_method': 'cod',
            'shipping_method': 'standard', 'address': '123 Street'
        }, format='json')
        self.assertEqual(response.status_code, 400)

    def test_get_order_detail(self):
        order = Order.objects.create(customer_id=1, total_amount=59.98, payment_method='cod')
        response = self.client.get(f'/orders/{order.id}/')
        self.assertEqual(response.status_code, 200)

    def test_update_order_status(self):
        order = Order.objects.create(customer_id=1, total_amount=59.98, payment_method='cod')
        response = self.client.patch(f'/orders/{order.id}/status/', {'status': 'paid'}, format='json')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data['status'], 'paid')

    def test_order_not_found(self):
        response = self.client.get('/orders/999/')
        self.assertEqual(response.status_code, 404)

    def test_list_orders_by_customer(self):
        Order.objects.create(customer_id=1, total_amount=30, payment_method='cod')
        Order.objects.create(customer_id=2, total_amount=50, payment_method='banking')
        response = self.client.get('/orders/?customer_id=1')
        self.assertEqual(len(response.data), 1)
```

- [ ] **Step 7: Run migrations and tests**
- [ ] **Step 8: Commit**

```bash
git add order-service/
git commit -m "feat: add order-service with cart checkout, payment, and shipping orchestration"
```

---

### Task 8: Create comment-rate-service

**Files:**
- Create: `comment-rate-service/` (same project structure pattern)

- [ ] **Step 1: Create Django project structure**

`settings.py` includes:
```python
BOOK_SERVICE_URL = os.environ.get('BOOK_SERVICE_URL', 'http://localhost:8005')
CUSTOMER_SERVICE_URL = os.environ.get('CUSTOMER_SERVICE_URL', 'http://localhost:8001')
```

- [ ] **Step 2: Write Review model**

```python
# app/models.py
from django.db import models
from django.core.validators import MinValueValidator, MaxValueValidator

class Review(models.Model):
    customer_id = models.IntegerField()
    book_id = models.IntegerField()
    rating = models.IntegerField(validators=[MinValueValidator(1), MaxValueValidator(5)])
    comment = models.TextField(blank=True, default='')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('customer_id', 'book_id')
```

- [ ] **Step 3: Write serializer**

```python
# app/serializers.py
from rest_framework import serializers
from .models import Review

class ReviewSerializer(serializers.ModelSerializer):
    class Meta:
        model = Review
        fields = '__all__'
```

- [ ] **Step 4: Write views**

```python
# app/views.py
import requests as http_requests
from django.conf import settings
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from .models import Review
from .serializers import ReviewSerializer

class ReviewCreate(APIView):
    def post(self, request):
        serializer = ReviewSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        book_id = serializer.validated_data['book_id']
        customer_id = serializer.validated_data['customer_id']

        # Validate book exists
        try:
            resp = http_requests.get(f'{settings.BOOK_SERVICE_URL}/books/{book_id}/', timeout=5)
            if resp.status_code != 200:
                return Response({'error': 'Book not found'}, status=status.HTTP_404_NOT_FOUND)
        except http_requests.RequestException:
            return Response({'error': 'Book service unavailable'}, status=status.HTTP_503_SERVICE_UNAVAILABLE)

        # Validate customer exists
        try:
            resp = http_requests.get(f'{settings.CUSTOMER_SERVICE_URL}/customers/{customer_id}/', timeout=5)
            if resp.status_code != 200:
                return Response({'error': 'Customer not found'}, status=status.HTTP_404_NOT_FOUND)
        except http_requests.RequestException:
            return Response({'error': 'Customer service unavailable'}, status=status.HTTP_503_SERVICE_UNAVAILABLE)

        serializer.save()
        return Response(serializer.data, status=status.HTTP_201_CREATED)

class ReviewsByBook(APIView):
    def get(self, request, book_id):
        reviews = Review.objects.filter(book_id=book_id)
        serializer = ReviewSerializer(reviews, many=True)
        return Response(serializer.data)

class ReviewsByCustomer(APIView):
    def get(self, request, customer_id):
        reviews = Review.objects.filter(customer_id=customer_id)
        serializer = ReviewSerializer(reviews, many=True)
        return Response(serializer.data)
```

- [ ] **Step 5: Write URLs**

```python
# app/urls.py
from django.urls import path
from . import views

urlpatterns = [
    path('reviews/', views.ReviewCreate.as_view()),
    path('reviews/book/<int:book_id>/', views.ReviewsByBook.as_view()),
    path('reviews/customer/<int:customer_id>/', views.ReviewsByCustomer.as_view()),
]
```

- [ ] **Step 6: Write tests**

```python
# app/tests.py
from unittest.mock import patch, MagicMock
from django.test import TestCase
from rest_framework.test import APIClient
from .models import Review

class ReviewAPITest(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.review_data = {'customer_id': 1, 'book_id': 1, 'rating': 5, 'comment': 'Great book!'}

    @patch('app.views.http_requests.get')
    def test_create_review(self, mock_get):
        mock_get.return_value = MagicMock(status_code=200)
        response = self.client.post('/reviews/', self.review_data, format='json')
        self.assertEqual(response.status_code, 201)

    @patch('app.views.http_requests.get')
    def test_duplicate_review(self, mock_get):
        mock_get.return_value = MagicMock(status_code=200)
        self.client.post('/reviews/', self.review_data, format='json')
        response = self.client.post('/reviews/', self.review_data, format='json')
        self.assertEqual(response.status_code, 400)

    def test_get_reviews_by_book(self):
        Review.objects.create(**self.review_data)
        response = self.client.get('/reviews/book/1/')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.data), 1)

    def test_get_reviews_by_customer(self):
        Review.objects.create(**self.review_data)
        response = self.client.get('/reviews/customer/1/')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.data), 1)

    @patch('app.views.http_requests.get')
    def test_review_book_not_found(self, mock_get):
        mock_get.return_value = MagicMock(status_code=404)
        response = self.client.post('/reviews/', self.review_data, format='json')
        self.assertEqual(response.status_code, 404)

    def test_invalid_rating(self):
        data = {**self.review_data, 'rating': 6}
        response = self.client.post('/reviews/', data, format='json')
        self.assertEqual(response.status_code, 400)
```

- [ ] **Step 7: Run migrations and tests**
- [ ] **Step 8: Commit**

```bash
git add comment-rate-service/
git commit -m "feat: add comment-rate-service with review validation"
```

---

### Task 9: Create manager-service

**Files:**
- Create: `manager-service/` (same project structure pattern)

- [ ] **Step 1: Create Django project structure**

`settings.py` includes:
```python
STAFF_SERVICE_URL = os.environ.get('STAFF_SERVICE_URL', 'http://localhost:8002')
BOOK_SERVICE_URL = os.environ.get('BOOK_SERVICE_URL', 'http://localhost:8005')
```

- [ ] **Step 2: Write Manager model**

```python
# app/models.py
from django.db import models

class Manager(models.Model):
    name = models.CharField(max_length=255)
    email = models.EmailField(unique=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name
```

- [ ] **Step 3: Write serializer**

```python
# app/serializers.py
from rest_framework import serializers
from .models import Manager

class ManagerSerializer(serializers.ModelSerializer):
    class Meta:
        model = Manager
        fields = '__all__'
```

- [ ] **Step 4: Write views**

```python
# app/views.py
import requests as http_requests
from django.conf import settings
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status

from .models import Manager
from .serializers import ManagerSerializer

class ManagerListCreate(APIView):
    def get(self, request):
        managers = Manager.objects.all()
        return Response(ManagerSerializer(managers, many=True).data)

    def post(self, request):
        serializer = ManagerSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

# --- Proxy to staff-service ---
class ManagerStaffList(APIView):
    def get(self, request):
        try:
            resp = http_requests.get(f'{settings.STAFF_SERVICE_URL}/staff/', timeout=5)
            return Response(resp.json(), status=resp.status_code)
        except http_requests.RequestException:
            return Response({'error': 'Staff service unavailable'}, status=status.HTTP_503_SERVICE_UNAVAILABLE)

    def post(self, request):
        try:
            resp = http_requests.post(
                f'{settings.STAFF_SERVICE_URL}/staff/', json=request.data, timeout=5
            )
            return Response(resp.json(), status=resp.status_code)
        except http_requests.RequestException:
            return Response({'error': 'Staff service unavailable'}, status=status.HTTP_503_SERVICE_UNAVAILABLE)

class ManagerStaffDelete(APIView):
    def delete(self, request, pk):
        try:
            resp = http_requests.delete(f'{settings.STAFF_SERVICE_URL}/staff/{pk}/', timeout=5)
            return Response(status=resp.status_code)
        except http_requests.RequestException:
            return Response({'error': 'Staff service unavailable'}, status=status.HTTP_503_SERVICE_UNAVAILABLE)

# --- Proxy to book-service ---
class ManagerBookList(APIView):
    def get(self, request):
        try:
            resp = http_requests.get(f'{settings.BOOK_SERVICE_URL}/books/', timeout=5)
            return Response(resp.json(), status=resp.status_code)
        except http_requests.RequestException:
            return Response({'error': 'Book service unavailable'}, status=status.HTTP_503_SERVICE_UNAVAILABLE)

class ManagerBookDelete(APIView):
    def delete(self, request, pk):
        try:
            resp = http_requests.delete(f'{settings.BOOK_SERVICE_URL}/books/{pk}/', timeout=5)
            return Response(status=resp.status_code)
        except http_requests.RequestException:
            return Response({'error': 'Book service unavailable'}, status=status.HTTP_503_SERVICE_UNAVAILABLE)

class ManagerBookApprove(APIView):
    def put(self, request, pk):
        try:
            resp = http_requests.put(f'{settings.BOOK_SERVICE_URL}/books/{pk}/approve/', timeout=5)
            return Response(resp.json(), status=resp.status_code)
        except http_requests.RequestException:
            return Response({'error': 'Book service unavailable'}, status=status.HTTP_503_SERVICE_UNAVAILABLE)
```

- [ ] **Step 5: Write URLs**

```python
# app/urls.py
from django.urls import path
from . import views

urlpatterns = [
    path('managers/', views.ManagerListCreate.as_view()),
    path('managers/staff/', views.ManagerStaffList.as_view()),
    path('managers/staff/<int:pk>/', views.ManagerStaffDelete.as_view()),
    path('managers/books/', views.ManagerBookList.as_view()),
    path('managers/books/<int:pk>/', views.ManagerBookDelete.as_view()),
    path('managers/books/<int:pk>/approve/', views.ManagerBookApprove.as_view()),
]
```

- [ ] **Step 6: Write tests**

```python
# app/tests.py
from unittest.mock import patch, MagicMock
from django.test import TestCase
from rest_framework.test import APIClient
from .models import Manager

class ManagerAPITest(TestCase):
    def setUp(self):
        self.client = APIClient()

    def test_create_manager(self):
        response = self.client.post('/managers/', {'name': 'Boss', 'email': 'boss@test.com'}, format='json')
        self.assertEqual(response.status_code, 201)

    def test_list_managers(self):
        Manager.objects.create(name='Boss', email='boss@test.com')
        response = self.client.get('/managers/')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.data), 1)

    @patch('app.views.http_requests.get')
    def test_proxy_list_staff(self, mock_get):
        mock_get.return_value = MagicMock(status_code=200, json=lambda: [{'id': 1, 'name': 'John'}])
        response = self.client.get('/managers/staff/')
        self.assertEqual(response.status_code, 200)

    @patch('app.views.http_requests.post')
    def test_proxy_create_staff(self, mock_post):
        mock_post.return_value = MagicMock(status_code=201, json=lambda: {'id': 1, 'name': 'John'})
        response = self.client.post('/managers/staff/', {'name': 'John', 'email': 'john@test.com'}, format='json')
        self.assertEqual(response.status_code, 201)

    @patch('app.views.http_requests.delete')
    def test_proxy_delete_staff(self, mock_delete):
        mock_delete.return_value = MagicMock(status_code=204)
        response = self.client.delete('/managers/staff/1/')
        self.assertEqual(response.status_code, 204)

    @patch('app.views.http_requests.put')
    def test_proxy_approve_book(self, mock_put):
        mock_put.return_value = MagicMock(status_code=200, json=lambda: {'id': 1, 'is_approved': True})
        response = self.client.put('/managers/books/1/approve/')
        self.assertEqual(response.status_code, 200)

    @patch('app.views.http_requests.delete')
    def test_proxy_delete_book(self, mock_delete):
        mock_delete.return_value = MagicMock(status_code=204)
        response = self.client.delete('/managers/books/1/')
        self.assertEqual(response.status_code, 204)
```

- [ ] **Step 7: Run migrations and tests**
- [ ] **Step 8: Commit**

```bash
git add manager-service/
git commit -m "feat: add manager-service with staff/book proxy management"
```

---

### Task 10: Create catalog-service

**Files:**
- Create: `catalog-service/` (same project structure pattern, no models)

- [ ] **Step 1: Create Django project structure**

`settings.py` includes:
```python
BOOK_SERVICE_URL = os.environ.get('BOOK_SERVICE_URL', 'http://localhost:8005')
```

No model needed (proxy service).

- [ ] **Step 2: Write views**

```python
# app/views.py
import requests as http_requests
from django.conf import settings
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status

class CatalogList(APIView):
    def get(self, request):
        try:
            params = {}
            for key in ['category', 'author']:
                if request.query_params.get(key):
                    params[key] = request.query_params[key]
            resp = http_requests.get(
                f'{settings.BOOK_SERVICE_URL}/books/',
                params=params, timeout=5
            )
            books = resp.json()
            # Only return approved books
            books = [b for b in books if b.get('is_approved', False)]
            return Response(books)
        except http_requests.RequestException:
            return Response({'error': 'Book service unavailable'}, status=status.HTTP_503_SERVICE_UNAVAILABLE)

class CatalogDetail(APIView):
    def get(self, request, pk):
        try:
            resp = http_requests.get(f'{settings.BOOK_SERVICE_URL}/books/{pk}/', timeout=5)
            if resp.status_code != 200:
                return Response({'error': 'Book not found'}, status=status.HTTP_404_NOT_FOUND)
            book = resp.json()
            if not book.get('is_approved', False):
                return Response({'error': 'Book not found'}, status=status.HTTP_404_NOT_FOUND)
            return Response(book)
        except http_requests.RequestException:
            return Response({'error': 'Book service unavailable'}, status=status.HTTP_503_SERVICE_UNAVAILABLE)

class CatalogSearch(APIView):
    def get(self, request):
        q = request.query_params.get('q', '')
        if not q:
            return Response({'error': 'Query parameter q is required'}, status=status.HTTP_400_BAD_REQUEST)
        try:
            resp = http_requests.get(f'{settings.BOOK_SERVICE_URL}/books/', timeout=5)
            books = resp.json()
            results = [
                b for b in books
                if b.get('is_approved', False) and (
                    q.lower() in b.get('title', '').lower() or
                    q.lower() in b.get('author', '').lower() or
                    q.lower() in b.get('category', '').lower()
                )
            ]
            return Response(results)
        except http_requests.RequestException:
            return Response({'error': 'Book service unavailable'}, status=status.HTTP_503_SERVICE_UNAVAILABLE)
```

- [ ] **Step 3: Write URLs**

```python
# app/urls.py
from django.urls import path
from . import views

urlpatterns = [
    path('catalog/', views.CatalogList.as_view()),
    path('catalog/search/', views.CatalogSearch.as_view()),
    path('catalog/<int:pk>/', views.CatalogDetail.as_view()),
]
```

- [ ] **Step 4: Write tests**

```python
# app/tests.py
from unittest.mock import patch, MagicMock
from django.test import TestCase
from rest_framework.test import APIClient

class CatalogAPITest(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.books = [
            {'id': 1, 'title': 'Django Book', 'author': 'Author1', 'category': 'tech', 'is_approved': True},
            {'id': 2, 'title': 'Hidden Book', 'author': 'Author2', 'category': 'tech', 'is_approved': False},
        ]

    @patch('app.views.http_requests.get')
    def test_catalog_list_only_approved(self, mock_get):
        mock_get.return_value = MagicMock(status_code=200, json=lambda: self.books)
        response = self.client.get('/catalog/')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.data), 1)
        self.assertEqual(response.data[0]['title'], 'Django Book')

    @patch('app.views.http_requests.get')
    def test_catalog_detail_approved(self, mock_get):
        mock_get.return_value = MagicMock(status_code=200, json=lambda: self.books[0])
        response = self.client.get('/catalog/1/')
        self.assertEqual(response.status_code, 200)

    @patch('app.views.http_requests.get')
    def test_catalog_detail_not_approved(self, mock_get):
        mock_get.return_value = MagicMock(status_code=200, json=lambda: self.books[1])
        response = self.client.get('/catalog/2/')
        self.assertEqual(response.status_code, 404)

    @patch('app.views.http_requests.get')
    def test_catalog_search(self, mock_get):
        mock_get.return_value = MagicMock(status_code=200, json=lambda: self.books)
        response = self.client.get('/catalog/search/?q=django')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.data), 1)

    def test_catalog_search_no_query(self):
        response = self.client.get('/catalog/search/')
        self.assertEqual(response.status_code, 400)
```

- [ ] **Step 5: Run tests**
- [ ] **Step 6: Commit**

```bash
git add catalog-service/
git commit -m "feat: add catalog-service as read-only proxy with search and filtering"
```

---

### Task 11: Create recommender-ai-service

**Files:**
- Create: `recommender-ai-service/` (same project structure pattern, no models)

- [ ] **Step 1: Create Django project structure**

`settings.py` includes:
```python
BOOK_SERVICE_URL = os.environ.get('BOOK_SERVICE_URL', 'http://localhost:8005')
COMMENT_RATE_SERVICE_URL = os.environ.get('COMMENT_RATE_SERVICE_URL', 'http://localhost:8010')
```

- [ ] **Step 2: Write views**

```python
# app/views.py
import requests as http_requests
from django.conf import settings
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status

class Recommendations(APIView):
    def get(self, request, customer_id):
        # 1. Get customer reviews
        try:
            resp = http_requests.get(
                f'{settings.COMMENT_RATE_SERVICE_URL}/reviews/customer/{customer_id}/',
                timeout=5
            )
            reviews = resp.json() if resp.status_code == 200 else []
        except http_requests.RequestException:
            reviews = []

        # 2. Get all books
        try:
            resp = http_requests.get(f'{settings.BOOK_SERVICE_URL}/books/', timeout=5)
            all_books = resp.json() if resp.status_code == 200 else []
        except http_requests.RequestException:
            return Response({'error': 'Book service unavailable'}, status=status.HTTP_503_SERVICE_UNAVAILABLE)

        # 3. Find highly rated books (>= 4 stars)
        high_rated = [r for r in reviews if r.get('rating', 0) >= 4]
        rated_book_ids = {r['book_id'] for r in reviews}

        # 4. Get categories and authors of highly rated books
        preferred_categories = set()
        preferred_authors = set()
        for review in high_rated:
            for book in all_books:
                if book['id'] == review['book_id']:
                    if book.get('category'):
                        preferred_categories.add(book['category'].lower())
                    if book.get('author'):
                        preferred_authors.add(book['author'].lower())

        # 5. Recommend books with same category/author, not already reviewed
        recommendations = []
        for book in all_books:
            if book['id'] in rated_book_ids:
                continue
            if not book.get('is_approved', False):
                continue
            cat = book.get('category', '').lower()
            author = book.get('author', '').lower()
            if cat in preferred_categories or author in preferred_authors:
                recommendations.append(book)

        # If no preferences, return popular approved books
        if not recommendations and not high_rated:
            recommendations = [b for b in all_books if b.get('is_approved', False)][:10]

        return Response(recommendations[:10])
```

- [ ] **Step 3: Write URLs**

```python
# app/urls.py
from django.urls import path
from . import views

urlpatterns = [
    path('recommendations/<int:customer_id>/', views.Recommendations.as_view()),
]
```

- [ ] **Step 4: Write tests**

```python
# app/tests.py
from unittest.mock import patch, MagicMock
from django.test import TestCase
from rest_framework.test import APIClient

class RecommenderAPITest(TestCase):
    def setUp(self):
        self.client = APIClient()

    @patch('app.views.http_requests.get')
    def test_recommendations_based_on_reviews(self, mock_get):
        reviews_resp = MagicMock(status_code=200, json=lambda: [
            {'customer_id': 1, 'book_id': 1, 'rating': 5}
        ])
        books_resp = MagicMock(status_code=200, json=lambda: [
            {'id': 1, 'title': 'Book A', 'author': 'Author1', 'category': 'fiction', 'is_approved': True},
            {'id': 2, 'title': 'Book B', 'author': 'Author1', 'category': 'fiction', 'is_approved': True},
            {'id': 3, 'title': 'Book C', 'author': 'Author2', 'category': 'tech', 'is_approved': True},
        ])
        mock_get.side_effect = [reviews_resp, books_resp]
        response = self.client.get('/recommendations/1/')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.data), 1)  # Only Book B (same author, not already rated)
        self.assertEqual(response.data[0]['title'], 'Book B')

    @patch('app.views.http_requests.get')
    def test_recommendations_no_reviews(self, mock_get):
        reviews_resp = MagicMock(status_code=200, json=lambda: [])
        books_resp = MagicMock(status_code=200, json=lambda: [
            {'id': 1, 'title': 'Book A', 'author': 'A', 'category': 'fiction', 'is_approved': True},
        ])
        mock_get.side_effect = [reviews_resp, books_resp]
        response = self.client.get('/recommendations/1/')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.data), 1)  # Returns all approved books

    @patch('app.views.http_requests.get')
    def test_recommendations_excludes_unapproved(self, mock_get):
        reviews_resp = MagicMock(status_code=200, json=lambda: [
            {'customer_id': 1, 'book_id': 1, 'rating': 5}
        ])
        books_resp = MagicMock(status_code=200, json=lambda: [
            {'id': 1, 'title': 'Book A', 'author': 'Author1', 'category': 'fiction', 'is_approved': True},
            {'id': 2, 'title': 'Book B', 'author': 'Author1', 'category': 'fiction', 'is_approved': False},
        ])
        mock_get.side_effect = [reviews_resp, books_resp]
        response = self.client.get('/recommendations/1/')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.data), 0)
```

- [ ] **Step 5: Run tests**
- [ ] **Step 6: Commit**

```bash
git add recommender-ai-service/
git commit -m "feat: add recommender-ai-service with rule-based recommendations"
```

---

## Chunk 4: API Gateway & Docker Compose

### Task 12: Create api-gateway

**Files:**
- Create: `api-gateway/` (Django project, no models, DRF-based routing)

- [ ] **Step 1: Create Django project structure**

`requirements.txt`:
```
django>=5.0,<6.0
djangorestframework>=3.15,<4.0
requests>=2.31,<3.0
```

`settings.py` includes all service URLs:
```python
CUSTOMER_SERVICE_URL = os.environ.get('CUSTOMER_SERVICE_URL', 'http://localhost:8001')
STAFF_SERVICE_URL = os.environ.get('STAFF_SERVICE_URL', 'http://localhost:8002')
MANAGER_SERVICE_URL = os.environ.get('MANAGER_SERVICE_URL', 'http://localhost:8003')
CATALOG_SERVICE_URL = os.environ.get('CATALOG_SERVICE_URL', 'http://localhost:8004')
BOOK_SERVICE_URL = os.environ.get('BOOK_SERVICE_URL', 'http://localhost:8005')
CART_SERVICE_URL = os.environ.get('CART_SERVICE_URL', 'http://localhost:8006')
ORDER_SERVICE_URL = os.environ.get('ORDER_SERVICE_URL', 'http://localhost:8007')
PAY_SERVICE_URL = os.environ.get('PAY_SERVICE_URL', 'http://localhost:8008')
SHIP_SERVICE_URL = os.environ.get('SHIP_SERVICE_URL', 'http://localhost:8009')
COMMENT_RATE_SERVICE_URL = os.environ.get('COMMENT_RATE_SERVICE_URL', 'http://localhost:8010')
RECOMMENDER_SERVICE_URL = os.environ.get('RECOMMENDER_SERVICE_URL', 'http://localhost:8011')
```

- [ ] **Step 2: Write gateway proxy view**

```python
# app/views.py
import requests as http_requests
from django.conf import settings
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status

SERVICE_MAP = {
    'customers': 'CUSTOMER_SERVICE_URL',
    'staff': 'STAFF_SERVICE_URL',
    'managers': 'MANAGER_SERVICE_URL',
    'catalog': 'CATALOG_SERVICE_URL',
    'books': 'BOOK_SERVICE_URL',
    'carts': 'CART_SERVICE_URL',
    'orders': 'ORDER_SERVICE_URL',
    'payments': 'PAY_SERVICE_URL',
    'shipments': 'SHIP_SERVICE_URL',
    'reviews': 'COMMENT_RATE_SERVICE_URL',
    'recommendations': 'RECOMMENDER_SERVICE_URL',
}

class GatewayProxy(APIView):
    def _proxy(self, request, path):
        # Determine service from first path segment
        segments = path.strip('/').split('/')
        service_key = segments[0] if segments else ''
        service_url_attr = SERVICE_MAP.get(service_key)

        if not service_url_attr:
            return Response({'error': f'Unknown service: {service_key}'}, status=status.HTTP_404_NOT_FOUND)

        base_url = getattr(settings, service_url_attr)
        url = f'{base_url}/{path}'
        if request.query_params:
            url += '?' + request.query_params.urlencode()

        try:
            method = request.method.lower()
            kwargs = {'timeout': 10}
            if method in ('post', 'put', 'patch'):
                kwargs['json'] = request.data

            resp = getattr(http_requests, method)(url, **kwargs)

            if resp.status_code == 204:
                return Response(status=204)
            try:
                return Response(resp.json(), status=resp.status_code)
            except ValueError:
                return Response(status=resp.status_code)
        except http_requests.RequestException as e:
            return Response({'error': f'Service unavailable: {str(e)}'}, status=status.HTTP_503_SERVICE_UNAVAILABLE)

    def get(self, request, path):
        return self._proxy(request, path)

    def post(self, request, path):
        return self._proxy(request, path)

    def put(self, request, path):
        return self._proxy(request, path)

    def patch(self, request, path):
        return self._proxy(request, path)

    def delete(self, request, path):
        return self._proxy(request, path)

class HealthCheck(APIView):
    def get(self, request):
        return Response({'status': 'ok'})
```

- [ ] **Step 3: Write URLs**

```python
# app/urls.py
from django.urls import path, re_path
from . import views

urlpatterns = [
    path('health/', views.HealthCheck.as_view()),
    re_path(r'^api/(?P<path>.+)$', views.GatewayProxy.as_view()),
]
```

- [ ] **Step 4: Write tests**

```python
# app/tests.py
from unittest.mock import patch, MagicMock
from django.test import TestCase
from rest_framework.test import APIClient

class GatewayAPITest(TestCase):
    def setUp(self):
        self.client = APIClient()

    def test_health_check(self):
        response = self.client.get('/health/')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data['status'], 'ok')

    @patch('app.views.http_requests.get')
    def test_proxy_get_books(self, mock_get):
        mock_get.return_value = MagicMock(status_code=200, json=lambda: [{'id': 1, 'title': 'Book'}])
        response = self.client.get('/api/books/')
        self.assertEqual(response.status_code, 200)

    @patch('app.views.http_requests.post')
    def test_proxy_post_customers(self, mock_post):
        mock_post.return_value = MagicMock(status_code=201, json=lambda: {'id': 1, 'name': 'Alice'})
        response = self.client.post('/api/customers/', {'name': 'Alice', 'email': 'a@b.com'}, format='json')
        self.assertEqual(response.status_code, 201)

    @patch('app.views.http_requests.delete')
    def test_proxy_delete(self, mock_delete):
        mock_delete.return_value = MagicMock(status_code=204)
        response = self.client.delete('/api/books/1/')
        self.assertEqual(response.status_code, 204)

    def test_unknown_service(self):
        response = self.client.get('/api/unknown/')
        self.assertEqual(response.status_code, 404)

    @patch('app.views.http_requests.get')
    def test_proxy_service_unavailable(self, mock_get):
        mock_get.side_effect = Exception('Connection refused')
        response = self.client.get('/api/books/')
        self.assertEqual(response.status_code, 503)
```

- [ ] **Step 5: Run tests**
- [ ] **Step 6: Commit**

```bash
git add api-gateway/
git commit -m "feat: add api-gateway with dynamic proxy routing"
```

---

### Task 13: Create docker-compose.yml

**Files:**
- Create: `docker-compose.yml`

- [ ] **Step 1: Write docker-compose.yml**

```yaml
services:
  book-service:
    build: ./book-service
    ports:
      - "8005:8000"

  staff-service:
    build: ./staff-service
    ports:
      - "8002:8000"

  customer-service:
    build: ./customer-service
    ports:
      - "8001:8000"
    environment:
      - CART_SERVICE_URL=http://cart-service:8000
    depends_on:
      - cart-service

  cart-service:
    build: ./cart-service
    ports:
      - "8006:8000"
    environment:
      - BOOK_SERVICE_URL=http://book-service:8000
    depends_on:
      - book-service

  pay-service:
    build: ./pay-service
    ports:
      - "8008:8000"

  ship-service:
    build: ./ship-service
    ports:
      - "8009:8000"

  order-service:
    build: ./order-service
    ports:
      - "8007:8000"
    environment:
      - CART_SERVICE_URL=http://cart-service:8000
      - BOOK_SERVICE_URL=http://book-service:8000
      - PAY_SERVICE_URL=http://pay-service:8000
      - SHIP_SERVICE_URL=http://ship-service:8000
      - CUSTOMER_SERVICE_URL=http://customer-service:8000
    depends_on:
      - cart-service
      - book-service
      - pay-service
      - ship-service

  manager-service:
    build: ./manager-service
    ports:
      - "8003:8000"
    environment:
      - STAFF_SERVICE_URL=http://staff-service:8000
      - BOOK_SERVICE_URL=http://book-service:8000
    depends_on:
      - staff-service
      - book-service

  catalog-service:
    build: ./catalog-service
    ports:
      - "8004:8000"
    environment:
      - BOOK_SERVICE_URL=http://book-service:8000
    depends_on:
      - book-service

  comment-rate-service:
    build: ./comment-rate-service
    ports:
      - "8010:8000"
    environment:
      - BOOK_SERVICE_URL=http://book-service:8000
      - CUSTOMER_SERVICE_URL=http://customer-service:8000
    depends_on:
      - book-service
      - customer-service

  recommender-ai-service:
    build: ./recommender-ai-service
    ports:
      - "8011:8000"
    environment:
      - BOOK_SERVICE_URL=http://book-service:8000
      - COMMENT_RATE_SERVICE_URL=http://comment-rate-service:8000
    depends_on:
      - book-service
      - comment-rate-service

  api-gateway:
    build: ./api-gateway
    ports:
      - "8000:8000"
    environment:
      - CUSTOMER_SERVICE_URL=http://customer-service:8000
      - STAFF_SERVICE_URL=http://staff-service:8000
      - MANAGER_SERVICE_URL=http://manager-service:8000
      - CATALOG_SERVICE_URL=http://catalog-service:8000
      - BOOK_SERVICE_URL=http://book-service:8000
      - CART_SERVICE_URL=http://cart-service:8000
      - ORDER_SERVICE_URL=http://order-service:8000
      - PAY_SERVICE_URL=http://pay-service:8000
      - SHIP_SERVICE_URL=http://ship-service:8000
      - COMMENT_RATE_SERVICE_URL=http://comment-rate-service:8000
      - RECOMMENDER_SERVICE_URL=http://recommender-ai-service:8000
    depends_on:
      - customer-service
      - staff-service
      - manager-service
      - catalog-service
      - book-service
      - cart-service
      - order-service
      - pay-service
      - ship-service
      - comment-rate-service
      - recommender-ai-service
```

- [ ] **Step 2: Commit**

```bash
git add docker-compose.yml
git commit -m "feat: add docker-compose.yml with all 12 services"
```

---

## Chunk 5: Integration Testing & Cleanup

### Task 14: Run all unit tests for every service

- [ ] **Step 1: Run tests for each service**

```bash
for service in book-service staff-service customer-service cart-service pay-service ship-service order-service comment-rate-service manager-service catalog-service recommender-ai-service api-gateway; do
    echo "=== Testing $service ==="
    cd $service && python manage.py test --verbosity=2 && cd ..
done
```

Expected: All tests pass for all 12 services

- [ ] **Step 2: Fix any test failures**

- [ ] **Step 3: Commit fixes if needed**

---

### Task 15: Start all services and run integration smoke test

- [ ] **Step 1: Start all services locally (or via Docker)**

```bash
docker-compose up --build -d
```

- [ ] **Step 2: Run integration smoke test**

Test the full business flows via the API gateway:

```bash
# Flow 1: Create customer (auto-creates cart)
curl -X POST http://localhost:8000/api/customers/ -H "Content-Type: application/json" -d '{"name":"Alice","email":"alice@test.com","phone":"0123","address":"123 St"}'

# Flow 2: Create staff + book
curl -X POST http://localhost:8000/api/staff/ -H "Content-Type: application/json" -d '{"name":"John","email":"john@test.com","role":"staff"}'
curl -X POST http://localhost:8000/api/books/ -H "Content-Type: application/json" -d '{"title":"Django Book","author":"Author1","price":"29.99","stock":10,"category":"tech","created_by_staff_id":1}'

# Flow 3: Manager approves book
curl -X POST http://localhost:8000/api/managers/ -H "Content-Type: application/json" -d '{"name":"Boss","email":"boss@test.com"}'
curl -X PUT http://localhost:8000/api/managers/books/1/approve/

# Flow 4: Browse catalog
curl http://localhost:8000/api/catalog/
curl http://localhost:8000/api/catalog/search/?q=django

# Flow 5: Add to cart
curl -X POST http://localhost:8000/api/carts/1/items/ -H "Content-Type: application/json" -d '{"book_id":1,"quantity":2}'
curl http://localhost:8000/api/carts/1/

# Flow 6: Place order
curl -X POST http://localhost:8000/api/orders/ -H "Content-Type: application/json" -d '{"customer_id":1,"payment_method":"cod","shipping_method":"express","address":"123 St"}'

# Flow 7: Review book
curl -X POST http://localhost:8000/api/reviews/ -H "Content-Type: application/json" -d '{"customer_id":1,"book_id":1,"rating":5,"comment":"Excellent!"}'

# Flow 8: Get recommendations
curl http://localhost:8000/api/recommendations/1/
```

- [ ] **Step 3: Fix any integration issues**
- [ ] **Step 4: Final commit**

```bash
git add .
git commit -m "fix: resolve integration issues across all services"
```

---

### Task 16: Clean up old files

- [ ] **Step 1: Remove old project files**

Remove: `customer_service/` (old underscore version), old `api-gateway/`, old `book-service/`, old `cart-service/`, `.venv/`

- [ ] **Step 2: Commit cleanup**

```bash
git add -A
git commit -m "chore: remove old monolithic service files"
```
