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
