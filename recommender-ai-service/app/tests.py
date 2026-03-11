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
        self.assertEqual(len(response.data), 1)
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
        self.assertEqual(len(response.data), 1)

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
