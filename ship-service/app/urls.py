from django.urls import path
from . import views

urlpatterns = [
    path('shipments/', views.ShipmentCreate.as_view()),
    path('shipments/order/<int:order_id>/', views.ShipmentByOrder.as_view()),
    path('shipments/<int:pk>/status/', views.ShipmentStatusUpdate.as_view()),
]
