from decimal import Decimal
import requests as http_requests
from django.conf import settings
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from .models import Order, OrderItem
from .serializers import OrderSerializer, CreateOrderSerializer, OrderStatusSerializer

class OrderCreate(APIView):
    def get(self, request):
        customer_id = request.query_params.get('customer_id')
        orders = Order.objects.all()
        if customer_id:
            orders = orders.filter(customer_id=customer_id)
        serializer = OrderSerializer(orders, many=True)
        return Response(serializer.data)

    def post(self, request):
        serializer = CreateOrderSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        data = serializer.validated_data
        customer_id = data['customer_id']

        # 1. Get cart items
        try:
            cart_resp = http_requests.get(f'{settings.CART_SERVICE_URL}/carts/{customer_id}/', timeout=5)
            if cart_resp.status_code != 200:
                return Response({'error': 'Cart not found'}, status=status.HTTP_404_NOT_FOUND)
            cart_data = cart_resp.json()
        except http_requests.RequestException:
            return Response({'error': 'Cart service unavailable'}, status=status.HTTP_503_SERVICE_UNAVAILABLE)

        cart_items = cart_data.get('items', [])
        if not cart_items:
            return Response({'error': 'Cart is empty'}, status=status.HTTP_400_BAD_REQUEST)

        # 2. Get book prices and validate stock
        order_items = []
        total = Decimal('0')
        for item in cart_items:
            try:
                book_resp = http_requests.get(f'{settings.BOOK_SERVICE_URL}/books/{item["book_id"]}/', timeout=5)
                if book_resp.status_code != 200:
                    return Response({'error': f'Book {item["book_id"]} not found'}, status=status.HTTP_404_NOT_FOUND)
                book = book_resp.json()
            except http_requests.RequestException:
                return Response({'error': 'Book service unavailable'}, status=status.HTTP_503_SERVICE_UNAVAILABLE)
            if book['stock'] < item['quantity']:
                return Response({'error': f'Not enough stock for book {book["title"]}'}, status=status.HTTP_400_BAD_REQUEST)
            price = Decimal(str(book['price']))
            order_items.append({'book_id': item['book_id'], 'quantity': item['quantity'], 'price': price})
            total += price * item['quantity']

        # 3. Create order
        order = Order.objects.create(
            customer_id=customer_id, total_amount=total,
            payment_method=data['payment_method'], shipping_method=data['shipping_method']
        )
        for oi in order_items:
            OrderItem.objects.create(order=order, **oi)

        # 4. Deduct stock
        for oi in order_items:
            try:
                book_resp = http_requests.get(f'{settings.BOOK_SERVICE_URL}/books/{oi["book_id"]}/', timeout=5)
                book = book_resp.json()
                new_stock = book['stock'] - oi['quantity']
                http_requests.patch(f'{settings.BOOK_SERVICE_URL}/books/{oi["book_id"]}/stock/', json={'stock': new_stock}, timeout=5)
            except http_requests.RequestException:
                pass

        # 5. Create payment
        try:
            http_requests.post(f'{settings.PAY_SERVICE_URL}/payments/', json={'order_id': order.id, 'amount': str(total), 'method': data['payment_method']}, timeout=5)
        except http_requests.RequestException:
            pass

        # 6. Create shipment
        try:
            http_requests.post(f'{settings.SHIP_SERVICE_URL}/shipments/', json={'order_id': order.id, 'address': data['address'], 'method': data['shipping_method']}, timeout=5)
        except http_requests.RequestException:
            pass

        # 7. Clear cart
        try:
            http_requests.delete(f'{settings.CART_SERVICE_URL}/carts/{customer_id}/clear/', timeout=5)
        except http_requests.RequestException:
            pass

        return Response(OrderSerializer(order).data, status=status.HTTP_201_CREATED)

class OrderDetail(APIView):
    def get(self, request, pk):
        try:
            order = Order.objects.get(pk=pk)
        except Order.DoesNotExist:
            return Response({'error': 'Order not found'}, status=status.HTTP_404_NOT_FOUND)
        return Response(OrderSerializer(order).data)

class OrderStatusUpdate(APIView):
    def patch(self, request, pk):
        try:
            order = Order.objects.get(pk=pk)
        except Order.DoesNotExist:
            return Response({'error': 'Order not found'}, status=status.HTTP_404_NOT_FOUND)
        serializer = OrderStatusSerializer(data=request.data)
        if serializer.is_valid():
            order.status = serializer.validated_data['status']
            order.save()
            return Response(OrderSerializer(order).data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
