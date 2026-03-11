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
        mock_get.return_value = MagicMock(
            status_code=200, json=lambda: [{'id': 1, 'title': 'Book'}]
        )
        response = self.client.get('/api/books/')
        self.assertEqual(response.status_code, 200)

    @patch('app.views.http_requests.post')
    def test_proxy_post_customers(self, mock_post):
        mock_post.return_value = MagicMock(
            status_code=201, json=lambda: {'id': 1, 'name': 'Alice'}
        )
        response = self.client.post(
            '/api/customers/', {'name': 'Alice', 'email': 'a@b.com'}, format='json'
        )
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
