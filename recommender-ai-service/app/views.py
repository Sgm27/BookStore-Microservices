import requests as http_requests
from django.conf import settings
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status

class Recommendations(APIView):
    def get(self, request, customer_id):
        # 1. Get customer reviews
        try:
            resp = http_requests.get(
                f'{settings.COMMENT_RATE_SERVICE_URL}/reviews/customer/{customer_id}/', timeout=5
            )
            reviews = resp.json() if resp.status_code == 200 else []
        except http_requests.RequestException:
            reviews = []

        # 2. Get all books
        try:
            resp = http_requests.get(f'{settings.BOOK_SERVICE_URL}/books/', timeout=5)
            all_books = resp.json() if resp.status_code == 200 else []
        except http_requests.RequestException:
            return Response({'error': 'Book service unavailable'}, status=status.HTTP_503_SERVICE_UNAVAILABLE)

        # 3. Find highly rated books (>= 4 stars)
        high_rated = [r for r in reviews if r.get('rating', 0) >= 4]
        rated_book_ids = {r['book_id'] for r in reviews}

        # 4. Get categories and authors of highly rated books
        preferred_categories = set()
        preferred_authors = set()
        for review in high_rated:
            for book in all_books:
                if book['id'] == review['book_id']:
                    if book.get('category'):
                        preferred_categories.add(book['category'].lower())
                    if book.get('author'):
                        preferred_authors.add(book['author'].lower())

        # 5. Recommend books with same category/author, not already reviewed
        recommendations = []
        for book in all_books:
            if book['id'] in rated_book_ids:
                continue
            if not book.get('is_approved', False):
                continue
            cat = book.get('category', '').lower()
            author = book.get('author', '').lower()
            if cat in preferred_categories or author in preferred_authors:
                recommendations.append(book)

        # If no preferences, return popular approved books
        if not recommendations and not high_rated:
            recommendations = [b for b in all_books if b.get('is_approved', False)][:10]

        return Response(recommendations[:10])
