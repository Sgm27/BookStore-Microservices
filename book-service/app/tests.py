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
