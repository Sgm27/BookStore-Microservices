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
