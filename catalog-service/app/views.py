import requests as http_requests
from django.conf import settings
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status


class CatalogList(APIView):
    def get(self, request):
        try:
            params = {}
            for key in ['category', 'author']:
                if request.query_params.get(key):
                    params[key] = request.query_params[key]
            resp = http_requests.get(f'{settings.BOOK_SERVICE_URL}/books/', params=params, timeout=5)
            books = resp.json()
            books = [b for b in books if b.get('is_approved', False)]
            return Response(books)
        except http_requests.RequestException:
            return Response({'error': 'Book service unavailable'}, status=status.HTTP_503_SERVICE_UNAVAILABLE)


class CatalogDetail(APIView):
    def get(self, request, pk):
        try:
            resp = http_requests.get(f'{settings.BOOK_SERVICE_URL}/books/{pk}/', timeout=5)
            if resp.status_code != 200:
                return Response({'error': 'Book not found'}, status=status.HTTP_404_NOT_FOUND)
            book = resp.json()
            if not book.get('is_approved', False):
                return Response({'error': 'Book not found'}, status=status.HTTP_404_NOT_FOUND)
            return Response(book)
        except http_requests.RequestException:
            return Response({'error': 'Book service unavailable'}, status=status.HTTP_503_SERVICE_UNAVAILABLE)


class CatalogSearch(APIView):
    def get(self, request):
        q = request.query_params.get('q', '')
        if not q:
            return Response({'error': 'Query parameter q is required'}, status=status.HTTP_400_BAD_REQUEST)
        try:
            resp = http_requests.get(f'{settings.BOOK_SERVICE_URL}/books/', timeout=5)
            books = resp.json()
            results = [
                b for b in books
                if b.get('is_approved', False) and (
                    q.lower() in b.get('title', '').lower() or
                    q.lower() in b.get('author', '').lower() or
                    q.lower() in b.get('category', '').lower()
                )
            ]
            return Response(results)
        except http_requests.RequestException:
            return Response({'error': 'Book service unavailable'}, status=status.HTTP_503_SERVICE_UNAVAILABLE)
