from django.urls import path
from . import views

urlpatterns = [
    path('payments/', views.PaymentCreate.as_view()),
    path('payments/order/<int:order_id>/', views.PaymentByOrder.as_view()),
    path('payments/<int:pk>/confirm/', views.PaymentConfirm.as_view()),
]
