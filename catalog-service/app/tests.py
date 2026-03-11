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
