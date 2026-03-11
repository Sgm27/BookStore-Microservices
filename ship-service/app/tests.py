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
