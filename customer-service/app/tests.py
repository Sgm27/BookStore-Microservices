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

    @patch('app.views.requests.post')
    def test_duplicate_email(self, mock_post):
        Customer.objects.create(**self.customer_data)
        response = self.client.post('/customers/', self.customer_data, format='json')
        self.assertEqual(response.status_code, 400)
