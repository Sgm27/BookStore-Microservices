import requests as http_requests
from django.conf import settings
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from .models import Manager
from .serializers import ManagerSerializer

class ManagerListCreate(APIView):
    def get(self, request):
        managers = Manager.objects.all()
        return Response(ManagerSerializer(managers, many=True).data)

    def post(self, request):
        serializer = ManagerSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

class ManagerStaffList(APIView):
    def get(self, request):
        try:
            resp = http_requests.get(f'{settings.STAFF_SERVICE_URL}/staff/', timeout=5)
            return Response(resp.json(), status=resp.status_code)
        except http_requests.RequestException:
            return Response({'error': 'Staff service unavailable'}, status=status.HTTP_503_SERVICE_UNAVAILABLE)

    def post(self, request):
        try:
            resp = http_requests.post(f'{settings.STAFF_SERVICE_URL}/staff/', json=request.data, timeout=5)
            return Response(resp.json(), status=resp.status_code)
        except http_requests.RequestException:
            return Response({'error': 'Staff service unavailable'}, status=status.HTTP_503_SERVICE_UNAVAILABLE)

class ManagerStaffDelete(APIView):
    def delete(self, request, pk):
        try:
            resp = http_requests.delete(f'{settings.STAFF_SERVICE_URL}/staff/{pk}/', timeout=5)
            return Response(status=resp.status_code)
        except http_requests.RequestException:
            return Response({'error': 'Staff service unavailable'}, status=status.HTTP_503_SERVICE_UNAVAILABLE)

class ManagerBookList(APIView):
    def get(self, request):
        try:
            resp = http_requests.get(f'{settings.BOOK_SERVICE_URL}/books/', timeout=5)
            return Response(resp.json(), status=resp.status_code)
        except http_requests.RequestException:
            return Response({'error': 'Book service unavailable'}, status=status.HTTP_503_SERVICE_UNAVAILABLE)

class ManagerBookDelete(APIView):
    def delete(self, request, pk):
        try:
            resp = http_requests.delete(f'{settings.BOOK_SERVICE_URL}/books/{pk}/', timeout=5)
            return Response(status=resp.status_code)
        except http_requests.RequestException:
            return Response({'error': 'Book service unavailable'}, status=status.HTTP_503_SERVICE_UNAVAILABLE)

class ManagerBookApprove(APIView):
    def put(self, request, pk):
        try:
            resp = http_requests.put(f'{settings.BOOK_SERVICE_URL}/books/{pk}/approve/', timeout=5)
            return Response(resp.json(), status=resp.status_code)
        except http_requests.RequestException:
            return Response({'error': 'Book service unavailable'}, status=status.HTTP_503_SERVICE_UNAVAILABLE)
