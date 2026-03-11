import os
import mimetypes
import requests as http_requests
from django.conf import settings
from django.http import FileResponse, Http404
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status

SERVICE_MAP = {
    'customers': 'CUSTOMER_SERVICE_URL',
    'staff': 'STAFF_SERVICE_URL',
    'managers': 'MANAGER_SERVICE_URL',
    'catalog': 'CATALOG_SERVICE_URL',
    'books': 'BOOK_SERVICE_URL',
    'carts': 'CART_SERVICE_URL',
    'orders': 'ORDER_SERVICE_URL',
    'payments': 'PAY_SERVICE_URL',
    'shipments': 'SHIP_SERVICE_URL',
    'reviews': 'COMMENT_RATE_SERVICE_URL',
    'recommendations': 'RECOMMENDER_SERVICE_URL',
}


class GatewayProxy(APIView):
    def _proxy(self, request, path):
        segments = path.strip('/').split('/')
        service_key = segments[0] if segments else ''
        service_url_attr = SERVICE_MAP.get(service_key)

        if not service_url_attr:
            return Response(
                {'error': f'Unknown service: {service_key}'},
                status=status.HTTP_404_NOT_FOUND
            )

        base_url = getattr(settings, service_url_attr)
        url = f'{base_url}/{path}'
        if not url.endswith('/'):
            url += '/'
        if request.query_params:
            url += '?' + request.query_params.urlencode()

        try:
            method = request.method.lower()
            kwargs = {'timeout': 30}
            if method in ('post', 'put', 'patch'):
                kwargs['json'] = request.data

            resp = getattr(http_requests, method)(url, **kwargs)

            if resp.status_code == 204:
                return Response(status=204)
            try:
                return Response(resp.json(), status=resp.status_code)
            except ValueError:
                return Response(status=resp.status_code)
        except Exception as e:
            return Response(
                {'error': f'Service unavailable: {str(e)}'},
                status=status.HTTP_503_SERVICE_UNAVAILABLE
            )

    def get(self, request, path):
        return self._proxy(request, path)

    def post(self, request, path):
        return self._proxy(request, path)

    def put(self, request, path):
        return self._proxy(request, path)

    def patch(self, request, path):
        return self._proxy(request, path)

    def delete(self, request, path):
        return self._proxy(request, path)


class HealthCheck(APIView):
    def get(self, request):
        return Response({'status': 'ok'})


def serve_static(request, path):
    static_root = os.path.join(settings.BASE_DIR, 'static')
    file_path = os.path.normpath(os.path.join(static_root, path))
    if not file_path.startswith(os.path.normpath(static_root)):
        raise Http404
    if not os.path.isfile(file_path):
        raise Http404
    content_type, _ = mimetypes.guess_type(file_path)
    return FileResponse(open(file_path, 'rb'), content_type=content_type or 'application/octet-stream')
