from unittest.mock import patch, MagicMock
from django.test import TestCase
from rest_framework.test import APIClient
from .models import Review


class ReviewAPITest(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.review_data = {'customer_id': 1, 'book_id': 1, 'rating': 5, 'comment': 'Great book!'}

    @patch('app.views.http_requests.get')
    def test_create_review(self, mock_get):
        mock_get.return_value = MagicMock(status_code=200)
        response = self.client.post('/reviews/', self.review_data, format='json')
        self.assertEqual(response.status_code, 201)

    @patch('app.views.http_requests.get')
    def test_duplicate_review(self, mock_get):
        mock_get.return_value = MagicMock(status_code=200)
        self.client.post('/reviews/', self.review_data, format='json')
        response = self.client.post('/reviews/', self.review_data, format='json')
        self.assertEqual(response.status_code, 400)

    def test_get_reviews_by_book(self):
        Review.objects.create(**self.review_data)
        response = self.client.get('/reviews/book/1/')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.data), 1)

    def test_get_reviews_by_customer(self):
        Review.objects.create(**self.review_data)
        response = self.client.get('/reviews/customer/1/')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.data), 1)

    @patch('app.views.http_requests.get')
    def test_review_book_not_found(self, mock_get):
        mock_get.return_value = MagicMock(status_code=404)
        response = self.client.post('/reviews/', self.review_data, format='json')
        self.assertEqual(response.status_code, 404)

    def test_invalid_rating(self):
        data = {**self.review_data, 'rating': 6}
        response = self.client.post('/reviews/', data, format='json')
        self.assertEqual(response.status_code, 400)
