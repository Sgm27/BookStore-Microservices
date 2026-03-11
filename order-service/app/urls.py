from django.urls import path
from . import views

urlpatterns = [
    path('orders/', views.OrderCreate.as_view()),
    path('orders/<int:pk>/', views.OrderDetail.as_view()),
    path('orders/<int:pk>/status/', views.OrderStatusUpdate.as_view()),
]
