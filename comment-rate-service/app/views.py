import requests as http_requests
from django.conf import settings
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from .models import Review
from .serializers import ReviewSerializer


class ReviewCreate(APIView):
    def post(self, request):
        serializer = ReviewSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        book_id = serializer.validated_data['book_id']
        customer_id = serializer.validated_data['customer_id']
        # Validate book exists
        try:
            resp = http_requests.get(f'{settings.BOOK_SERVICE_URL}/books/{book_id}/', timeout=5)
            if resp.status_code != 200:
                return Response({'error': 'Book not found'}, status=status.HTTP_404_NOT_FOUND)
        except http_requests.RequestException:
            return Response({'error': 'Book service unavailable'}, status=status.HTTP_503_SERVICE_UNAVAILABLE)
        # Validate customer exists
        try:
            resp = http_requests.get(f'{settings.CUSTOMER_SERVICE_URL}/customers/{customer_id}/', timeout=5)
            if resp.status_code != 200:
                return Response({'error': 'Customer not found'}, status=status.HTTP_404_NOT_FOUND)
        except http_requests.RequestException:
            return Response({'error': 'Customer service unavailable'}, status=status.HTTP_503_SERVICE_UNAVAILABLE)
        serializer.save()
        return Response(serializer.data, status=status.HTTP_201_CREATED)


class ReviewsByBook(APIView):
    def get(self, request, book_id):
        reviews = Review.objects.filter(book_id=book_id)
        serializer = ReviewSerializer(reviews, many=True)
        return Response(serializer.data)


class ReviewsByCustomer(APIView):
    def get(self, request, customer_id):
        reviews = Review.objects.filter(customer_id=customer_id)
        serializer = ReviewSerializer(reviews, many=True)
        return Response(serializer.data)
