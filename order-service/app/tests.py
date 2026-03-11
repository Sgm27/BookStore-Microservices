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
            'id': 1, 'customer_id': 1, 'items': [{'book_id': 1, 'quantity': 2}]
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
