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
